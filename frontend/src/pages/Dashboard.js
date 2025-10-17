import { useState, useEffect } from "react";
import axios from "axios";
import { API } from "../App";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from "@/components/ui/dialog";
import { toast } from "sonner";
import { Wifi, LogOut, Ticket, Clock, Database } from "lucide-react";

export default function Dashboard({ user, logout }) {
  const [vouchers, setVouchers] = useState([]);
  const [plans, setPlans] = useState([]);
  const [showActivate, setShowActivate] = useState(false);
  const [voucherCode, setVoucherCode] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchVouchers();
    fetchPlans();
  }, []);

  const fetchVouchers = async () => {
    try {
      const response = await axios.get(`${API}/user/vouchers`);
      setVouchers(response.data);
    } catch (e) {
      console.error("Error fetching vouchers:", e);
    }
  };

  const fetchPlans = async () => {
    try {
      const response = await axios.get(`${API}/plans`);
      setPlans(response.data);
    } catch (e) {
      console.error("Error fetching plans:", e);
    }
  };

  const handleActivateVoucher = async () => {
    if (!voucherCode.trim()) {
      toast.error("Please enter a voucher code");
      return;
    }
    setLoading(true);
    try {
      const response = await axios.post(`${API}/user/vouchers/activate`, { code: voucherCode.toUpperCase() });
      toast.success("Voucher activated successfully!");
      setShowActivate(false);
      setVoucherCode("");
      fetchVouchers();
    } catch (error) {
      toast.error(error.response?.data?.detail || "Failed to activate voucher");
    }
    setLoading(false);
  };

  const getPlanById = (planId) => {
    return plans.find(p => p.id === planId);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-cyan-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-6 py-4 flex justify-between items-center">
          <div className="flex items-center gap-2">
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500 to-cyan-500 flex items-center justify-center">
              <Wifi className="w-6 h-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold gradient-text">HotSpot Pro</h1>
              <p className="text-xs text-gray-500">User Portal</p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-sm font-medium">{user.full_name}</p>
              <p className="text-xs text-gray-500">{user.email}</p>
            </div>
            <Button 
              onClick={logout} 
              variant="outline" 
              size="sm"
              className="rounded-full"
              data-testid="logout-btn"
            >
              <LogOut className="w-4 h-4 mr-2" /> Logout
            </Button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900 mb-2">Welcome, {user.full_name.split(' ')[0]}!</h2>
          <p className="text-gray-600">Manage your vouchers and stay connected.</p>
        </div>

        {/* Action Button */}
        <div className="mb-8">
          <Button 
            onClick={() => setShowActivate(true)}
            className="bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white px-8 py-6 text-lg rounded-full"
            data-testid="activate-voucher-btn"
          >
            <Ticket className="w-5 h-5 mr-2" /> Activate Voucher
          </Button>
        </div>

        {/* Available Plans */}
        <div className="mb-8">
          <h3 className="text-2xl font-bold text-gray-900 mb-4">Available Plans</h3>
          <div className="grid md:grid-cols-4 gap-4">
            {plans.map((plan) => (
              <Card key={plan.id} className="card-hover border-0 shadow-lg">
                <CardContent className="p-6">
                  <h4 className="text-xl font-bold mb-2">{plan.name}</h4>
                  <p className="text-3xl font-bold text-blue-600 mb-4">${plan.price}</p>
                  <div className="space-y-2 text-sm text-gray-600">
                    <div className="flex items-center gap-2">
                      <Clock className="w-4 h-4" />
                      <span>{plan.duration_hours}h access</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Database className="w-4 h-4" />
                      <span>{plan.data_limit_mb ? `${plan.data_limit_mb}MB` : 'Unlimited'}</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>

        {/* My Vouchers */}
        <div>
          <h3 className="text-2xl font-bold text-gray-900 mb-4">My Active Vouchers</h3>
          {vouchers.length === 0 ? (
            <Card className="border-0 shadow-lg">
              <CardContent className="p-12 text-center">
                <Ticket className="w-16 h-16 mx-auto mb-4 text-gray-300" />
                <p className="text-gray-500 text-lg">No active vouchers yet</p>
                <p className="text-gray-400 text-sm mt-2">Activate a voucher to get started</p>
              </CardContent>
            </Card>
          ) : (
            <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
              {vouchers.map((voucher) => {
                const plan = getPlanById(voucher.plan_id);
                return (
                  <Card key={voucher.id} className="border-l-4 border-l-blue-500 shadow-lg">
                    <CardHeader>
                      <CardTitle className="text-lg">{voucher.plan_name}</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-2">
                        <div className="bg-gray-100 p-3 rounded-lg">
                          <p className="text-xs text-gray-500 mb-1">Voucher Code</p>
                          <p className="voucher-code text-lg" data-testid={`voucher-code-${voucher.code}`}>{voucher.code}</p>
                        </div>
                        {plan && (
                          <div className="text-sm text-gray-600 space-y-1">
                            <p><span className="font-medium">Duration:</span> {plan.duration_hours} hours</p>
                            <p><span className="font-medium">Data:</span> {plan.data_limit_mb ? `${plan.data_limit_mb}MB` : 'Unlimited'}</p>
                          </div>
                        )}
                        <div className="pt-2 border-t">
                          <p className="text-xs text-gray-500">Activated: {new Date(voucher.used_at).toLocaleDateString()}</p>
                        </div>
                      </div>
                    </CardContent>
                  </Card>
                );
              })}
            </div>
          )}
        </div>
      </div>

      {/* Activate Voucher Dialog */}
      <Dialog open={showActivate} onOpenChange={setShowActivate}>
        <DialogContent data-testid="activate-voucher-dialog">
          <DialogHeader>
            <DialogTitle className="text-2xl font-bold">Activate Voucher</DialogTitle>
            <DialogDescription>Enter your voucher code to activate your internet access.</DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <Input
              placeholder="Enter voucher code"
              value={voucherCode}
              onChange={(e) => setVoucherCode(e.target.value.toUpperCase())}
              className="text-lg voucher-code"
              data-testid="voucher-code-input"
            />
          </div>
          <DialogFooter>
            <Button 
              variant="outline" 
              onClick={() => setShowActivate(false)}
              data-testid="activate-cancel-btn"
            >
              Cancel
            </Button>
            <Button 
              onClick={handleActivateVoucher}
              className="bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white"
              disabled={loading}
              data-testid="activate-submit-btn"
            >
              {loading ? "Activating..." : "Activate"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}