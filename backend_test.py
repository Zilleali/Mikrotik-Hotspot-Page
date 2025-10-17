import requests
import sys
import json
from datetime import datetime

class HotspotAPITester:
    def __init__(self, base_url="https://hotspot-manager-9.preview.emergentagent.com"):
        self.base_url = base_url
        self.token = None
        self.admin_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details
        })

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if headers:
            test_headers.update(headers)
        
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers)

            success = response.status_code == expected_status
            details = f"Status: {response.status_code}"
            
            if success:
                try:
                    response_data = response.json()
                    details += f", Response: {json.dumps(response_data, indent=2)[:200]}..."
                except:
                    details += f", Response: {response.text[:100]}..."
            else:
                details += f", Expected: {expected_status}"
                try:
                    error_data = response.json()
                    details += f", Error: {error_data}"
                except:
                    details += f", Error: {response.text[:100]}"

            self.log_test(name, success, details)
            return success, response.json() if success and response.text else {}

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return False, {}

    def test_plans_endpoint(self):
        """Test plans endpoint"""
        success, response = self.run_test(
            "Get Plans",
            "GET",
            "plans",
            200
        )
        return success, response

    def test_admin_login(self):
        """Test admin login"""
        success, response = self.run_test(
            "Admin Login",
            "POST",
            "auth/login",
            200,
            data={"email": "admin@hotspot.com", "password": "admin123"}
        )
        if success and 'token' in response:
            self.admin_token = response['token']
            return True, response
        return False, {}

    def test_user_registration(self):
        """Test user registration"""
        test_user_email = f"test_user_{datetime.now().strftime('%H%M%S')}@test.com"
        success, response = self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data={
                "email": test_user_email,
                "password": "TestPass123!",
                "full_name": "Test User"
            }
        )
        if success and 'token' in response:
            self.token = response['token']
            return True, response
        return False, {}

    def test_user_login(self, email, password):
        """Test user login"""
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data={"email": email, "password": password}
        )
        if success and 'token' in response:
            self.token = response['token']
            return True, response
        return False, {}

    def test_auth_me(self, token_type="user"):
        """Test auth/me endpoint"""
        token = self.admin_token if token_type == "admin" else self.token
        if not token:
            self.log_test("Auth Me", False, "No token available")
            return False, {}
            
        success, response = self.run_test(
            f"Auth Me ({token_type})",
            "GET",
            "auth/me",
            200,
            headers={'Authorization': f'Bearer {token}'}
        )
        return success, response

    def test_admin_dashboard(self):
        """Test admin dashboard stats"""
        if not self.admin_token:
            self.log_test("Admin Dashboard", False, "No admin token")
            return False, {}
            
        success, response = self.run_test(
            "Admin Dashboard Stats",
            "GET",
            "admin/dashboard",
            200,
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )
        return success, response

    def test_create_vouchers(self, plan_id):
        """Test voucher creation"""
        if not self.admin_token:
            self.log_test("Create Vouchers", False, "No admin token")
            return False, {}
            
        success, response = self.run_test(
            "Create Vouchers",
            "POST",
            "admin/vouchers",
            200,
            data={
                "plan_id": plan_id,
                "quantity": 2,
                "validity_days": 30
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )
        return success, response

    def test_get_admin_vouchers(self):
        """Test get all vouchers (admin)"""
        if not self.admin_token:
            self.log_test("Get Admin Vouchers", False, "No admin token")
            return False, {}
            
        success, response = self.run_test(
            "Get Admin Vouchers",
            "GET",
            "admin/vouchers",
            200,
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )
        return success, response

    def test_get_admin_users(self):
        """Test get all users (admin)"""
        if not self.admin_token:
            self.log_test("Get Admin Users", False, "No admin token")
            return False, {}
            
        success, response = self.run_test(
            "Get Admin Users",
            "GET",
            "admin/users",
            200,
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )
        return success, response

    def test_activate_voucher(self, voucher_code):
        """Test voucher activation"""
        if not self.token:
            self.log_test("Activate Voucher", False, "No user token")
            return False, {}
            
        success, response = self.run_test(
            "Activate Voucher",
            "POST",
            "user/vouchers/activate",
            200,
            data={"code": voucher_code},
            headers={'Authorization': f'Bearer {self.token}'}
        )
        return success, response

    def test_get_user_vouchers(self):
        """Test get user vouchers"""
        if not self.token:
            self.log_test("Get User Vouchers", False, "No user token")
            return False, {}
            
        success, response = self.run_test(
            "Get User Vouchers",
            "GET",
            "user/vouchers",
            200,
            headers={'Authorization': f'Bearer {self.token}'}
        )
        return success, response

    def test_delete_voucher(self, voucher_id):
        """Test voucher deletion"""
        if not self.admin_token:
            self.log_test("Delete Voucher", False, "No admin token")
            return False, {}
            
        success, response = self.run_test(
            "Delete Voucher",
            "DELETE",
            f"admin/vouchers/{voucher_id}",
            200,
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )
        return success, response

def main():
    print("🚀 Starting Hotspot API Testing...")
    print("=" * 60)
    
    tester = HotspotAPITester()
    
    # Test 1: Get Plans (public endpoint)
    print("\n📋 Testing Public Endpoints...")
    plans_success, plans_data = tester.test_plans_endpoint()
    if not plans_success:
        print("❌ Critical: Plans endpoint failed")
        return 1
    
    # Test 2: Admin Login
    print("\n🔐 Testing Authentication...")
    admin_login_success, admin_data = tester.test_admin_login()
    if not admin_login_success:
        print("❌ Critical: Admin login failed")
        return 1
    
    # Test 3: User Registration
    user_reg_success, user_data = tester.test_user_registration()
    if not user_reg_success:
        print("❌ Critical: User registration failed")
        return 1
    
    # Test 4: Auth Me endpoints
    tester.test_auth_me("admin")
    tester.test_auth_me("user")
    
    # Test 5: Admin Dashboard
    print("\n📊 Testing Admin Endpoints...")
    tester.test_admin_dashboard()
    tester.test_get_admin_users()
    
    # Test 6: Voucher Management
    print("\n🎫 Testing Voucher Management...")
    if plans_data and len(plans_data) > 0:
        plan_id = plans_data[0]['id']
        voucher_success, voucher_data = tester.test_create_vouchers(plan_id)
        
        if voucher_success and len(voucher_data) > 0:
            voucher_code = voucher_data[0]['code']
            voucher_id = voucher_data[0]['id']
            
            # Test voucher activation
            tester.test_activate_voucher(voucher_code)
            tester.test_get_user_vouchers()
            
            # Test voucher deletion (create another one first)
            tester.test_create_vouchers(plan_id)
            admin_vouchers_success, admin_vouchers_data = tester.test_get_admin_vouchers()
            
            if admin_vouchers_success and len(admin_vouchers_data) > 1:
                # Delete the last unused voucher
                unused_voucher = next((v for v in admin_vouchers_data if v['status'] == 'unused'), None)
                if unused_voucher:
                    tester.test_delete_voucher(unused_voucher['id'])
    
    # Print final results
    print("\n" + "=" * 60)
    print(f"📊 FINAL RESULTS:")
    print(f"   Tests Run: {tester.tests_run}")
    print(f"   Tests Passed: {tester.tests_passed}")
    print(f"   Success Rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        print(f"⚠️  {tester.tests_run - tester.tests_passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())