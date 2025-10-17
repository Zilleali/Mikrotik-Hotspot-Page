from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import bcrypt
import jwt
import random
import string

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
SECRET_KEY = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

security = HTTPBearer()

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# ==================== MODELS ====================

class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    full_name: str
    role: str = "user"  # user or admin
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Plan(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    duration_hours: int
    data_limit_mb: Optional[int] = None  # None means unlimited
    price: float
    description: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PlanCreate(BaseModel):
    name: str
    duration_hours: int
    data_limit_mb: Optional[int] = None
    price: float
    description: str

class Voucher(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    code: str
    plan_id: str
    plan_name: str
    status: str = "unused"  # unused, used, expired
    created_by: str  # admin user id
    used_by: Optional[str] = None  # user id
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    used_at: Optional[datetime] = None
    expires_at: datetime

class VoucherCreate(BaseModel):
    plan_id: str
    quantity: int = 1
    validity_days: int = 30

class Transaction(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    voucher_id: str
    amount: float
    payment_method: str = "voucher"
    status: str = "completed"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class DashboardStats(BaseModel):
    total_users: int
    total_vouchers: int
    active_vouchers: int
    total_revenue: float

# ==================== HELPER FUNCTIONS ====================

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def generate_voucher_code() -> str:
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return User(**user)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

async def get_admin_user(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register")
async def register(user_data: UserCreate):
    # Check if user exists
    existing = await db.users.find_one({"email": user_data.email})
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        role="user"
    )
    
    user_dict = user.model_dump()
    user_dict['password'] = hash_password(user_data.password)
    user_dict['created_at'] = user_dict['created_at'].isoformat()
    
    await db.users.insert_one(user_dict)
    
    token = create_access_token({"sub": user.id, "role": user.role})
    return {"token": token, "user": user}

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user or not verify_password(credentials.password, user['password']):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({"sub": user['id'], "role": user['role']})
    user_obj = User(**user)
    return {"token": token, "user": user_obj}

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

# ==================== PLAN ROUTES ====================

@api_router.get("/plans", response_model=List[Plan])
async def get_plans():
    plans = await db.plans.find({}, {"_id": 0}).to_list(1000)
    for plan in plans:
        if isinstance(plan['created_at'], str):
            plan['created_at'] = datetime.fromisoformat(plan['created_at'])
    return plans

@api_router.post("/admin/plans", response_model=Plan)
async def create_plan(plan_data: PlanCreate, admin: User = Depends(get_admin_user)):
    plan = Plan(**plan_data.model_dump())
    plan_dict = plan.model_dump()
    plan_dict['created_at'] = plan_dict['created_at'].isoformat()
    await db.plans.insert_one(plan_dict)
    return plan

# ==================== VOUCHER ROUTES ====================

@api_router.post("/admin/vouchers", response_model=List[Voucher])
async def create_vouchers(voucher_data: VoucherCreate, admin: User = Depends(get_admin_user)):
    # Get plan
    plan = await db.plans.find_one({"id": voucher_data.plan_id}, {"_id": 0})
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")
    
    vouchers = []
    expires_at = datetime.now(timezone.utc) + timedelta(days=voucher_data.validity_days)
    
    for _ in range(voucher_data.quantity):
        voucher = Voucher(
            code=generate_voucher_code(),
            plan_id=plan['id'],
            plan_name=plan['name'],
            created_by=admin.id,
            expires_at=expires_at
        )
        voucher_dict = voucher.model_dump()
        voucher_dict['created_at'] = voucher_dict['created_at'].isoformat()
        voucher_dict['expires_at'] = voucher_dict['expires_at'].isoformat()
        await db.vouchers.insert_one(voucher_dict)
        vouchers.append(voucher)
    
    return vouchers

@api_router.get("/admin/vouchers", response_model=List[Voucher])
async def get_all_vouchers(admin: User = Depends(get_admin_user)):
    vouchers = await db.vouchers.find({}, {"_id": 0}).to_list(10000)
    for v in vouchers:
        if isinstance(v['created_at'], str):
            v['created_at'] = datetime.fromisoformat(v['created_at'])
        if isinstance(v['expires_at'], str):
            v['expires_at'] = datetime.fromisoformat(v['expires_at'])
        if v.get('used_at') and isinstance(v['used_at'], str):
            v['used_at'] = datetime.fromisoformat(v['used_at'])
    return vouchers

@api_router.post("/user/vouchers/activate")
async def activate_voucher(voucher_code: dict, current_user: User = Depends(get_current_user)):
    code = voucher_code.get('code', '').upper()
    voucher = await db.vouchers.find_one({"code": code}, {"_id": 0})
    
    if not voucher:
        raise HTTPException(status_code=404, detail="Voucher not found")
    
    if voucher['status'] != "unused":
        raise HTTPException(status_code=400, detail="Voucher already used")
    
    expires_at = datetime.fromisoformat(voucher['expires_at'])
    if datetime.now(timezone.utc) > expires_at:
        raise HTTPException(status_code=400, detail="Voucher expired")
    
    # Update voucher
    await db.vouchers.update_one(
        {"code": code},
        {"$set": {
            "status": "used",
            "used_by": current_user.id,
            "used_at": datetime.now(timezone.utc).isoformat()
        }}
    )
    
    # Get plan for transaction
    plan = await db.plans.find_one({"id": voucher['plan_id']}, {"_id": 0})
    
    # Create transaction
    transaction = Transaction(
        user_id=current_user.id,
        voucher_id=voucher['id'],
        amount=plan['price'] if plan else 0
    )
    trans_dict = transaction.model_dump()
    trans_dict['created_at'] = trans_dict['created_at'].isoformat()
    await db.transactions.insert_one(trans_dict)
    
    return {"message": "Voucher activated successfully", "plan": plan}

@api_router.get("/user/vouchers")
async def get_user_vouchers(current_user: User = Depends(get_current_user)):
    vouchers = await db.vouchers.find({"used_by": current_user.id}, {"_id": 0}).to_list(1000)
    return vouchers

# ==================== ADMIN ROUTES ====================

@api_router.get("/admin/users")
async def get_all_users(admin: User = Depends(get_admin_user)):
    users = await db.users.find({}, {"_id": 0, "password": 0}).to_list(10000)
    return users

@api_router.get("/admin/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(admin: User = Depends(get_admin_user)):
    total_users = await db.users.count_documents({"role": "user"})
    total_vouchers = await db.vouchers.count_documents({})
    active_vouchers = await db.vouchers.count_documents({"status": "unused"})
    
    transactions = await db.transactions.find({}, {"_id": 0}).to_list(10000)
    total_revenue = sum(t.get('amount', 0) for t in transactions)
    
    return DashboardStats(
        total_users=total_users,
        total_vouchers=total_vouchers,
        active_vouchers=active_vouchers,
        total_revenue=total_revenue
    )

@api_router.delete("/admin/vouchers/{voucher_id}")
async def delete_voucher(voucher_id: str, admin: User = Depends(get_admin_user)):
    result = await db.vouchers.delete_one({"id": voucher_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Voucher not found")
    return {"message": "Voucher deleted successfully"}

# ==================== INITIALIZE DEFAULT DATA ====================

@app.on_event("startup")
async def startup_event():
    # Create default admin if not exists
    admin_exists = await db.users.find_one({"role": "admin"})
    if not admin_exists:
        admin = User(
            email="admin@hotspot.com",
            full_name="Administrator",
            role="admin"
        )
        admin_dict = admin.model_dump()
        admin_dict['password'] = hash_password("admin123")
        admin_dict['created_at'] = admin_dict['created_at'].isoformat()
        await db.users.insert_one(admin_dict)
        logger.info("Default admin created: admin@hotspot.com / admin123")
    
    # Create default plans if none exist
    plans_count = await db.plans.count_documents({})
    if plans_count == 0:
        default_plans = [
            PlanCreate(
                name="Hourly",
                duration_hours=1,
                data_limit_mb=500,
                price=2.0,
                description="Perfect for quick browsing"
            ),
            PlanCreate(
                name="Daily",
                duration_hours=24,
                data_limit_mb=2000,
                price=5.0,
                description="All-day unlimited access"
            ),
            PlanCreate(
                name="Weekly",
                duration_hours=168,
                data_limit_mb=10000,
                price=20.0,
                description="Full week of connectivity"
            ),
            PlanCreate(
                name="Monthly",
                duration_hours=720,
                data_limit_mb=None,
                price=50.0,
                description="Unlimited monthly access"
            )
        ]
        for plan_data in default_plans:
            plan = Plan(**plan_data.model_dump())
            plan_dict = plan.model_dump()
            plan_dict['created_at'] = plan_dict['created_at'].isoformat()
            await db.plans.insert_one(plan_dict)
        logger.info("Default plans created")

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()