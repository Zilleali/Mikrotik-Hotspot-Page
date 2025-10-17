import { useState, useEffect } from "react";
import axios from "axios";
import { API } from "../App";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription, DialogFooter } from "@/components/ui/dialog";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { toast } from "sonner";
import { Wifi, LogOut, Users, Ticket, TrendingUp, DollarSign, Trash2 } from "lucide-react";

export default function AdminDashboard({ user, logout }) {
  const [stats, setStats] = useState(null);
  const [vouchers, setVouchers] = useState([]);
  const [users, setUsers] = useState([]);
  const [plans, setPlans] = useState([]);
  const [showCreateVoucher, setShowCreateVoucher] = useState(false);
  const [voucherForm, setVoucherForm] = useState({ plan_id: "", quantity: 1, validity_days: 30 });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchStats();
    fetchVouchers();
    fetchUsers();
    fetchPlans();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/admin/dashboard`);
      setStats(response.data);
    } catch (e) {
      console.error("Error fetching stats:", e);
    }
  };

  const fetchVouchers = async () => {
    try {
      const response = await axios.get(`${API}/admin/vouchers`);
      setVouchers(response.data);
    } catch (e) {
      console.error("Error fetching vouchers:", e);
    }
  };

  const fetchUsers = async () => {
    try {
      const response = await axios.get(`${API}/admin/users`);
      setUsers(response.data);
    } catch (e) {
      console.error("Error fetching users:", e);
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

  const handleCreateVouchers = async () => {
    if (!voucherForm.plan_id) {
      toast.error("Please select a plan");
      return;
    }
    setLoading(true);
    try {
      await axios.post(`${API}/admin/vouchers`, voucherForm);
      toast.success(`${voucherForm.quantity} voucher(s) created successfully!`);
      setShowCreateVoucher(false);
      setVoucherForm({ plan_id: "", quantity: 1, validity_days: 30 });
      fetchVouchers();
      fetchStats();
    } catch (error) {
      toast.error(error.response?.data?.detail || "Failed to create vouchers");
    }
    setLoading(false);
  };

  const handleDeleteVoucher = async (voucherId) => {
    if (!window.confirm("Are you sure you want to delete this voucher?")) return;
    try {
      await axios.delete(`${API}/admin/vouchers/${voucherId}`);
      toast.success("Voucher deleted successfully");
      fetchVouchers();
      fetchStats();
    } catch (error) {
      toast.error(error.response?.data?.detail || "Failed to delete voucher");
    }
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
              <p className="text-xs text-gray-500">Admin Panel</p>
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
              data-testid="admin-logout-btn"
            >
              <LogOut className="w-4 h-4 mr-2" /> Logout
            </Button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900 mb-2">Admin Dashboard</h2>
          <p className="text-gray-600">Manage vouchers, users, and monitor system activity.</p>
        </div>

        {/* Stats Cards */}
        {stats && (
          <div className="grid md:grid-cols-4 gap-6 mb-8">
            <Card className="stat-card">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600 mb-1">Total Users</p>
                    <p className="text-3xl font-bold" data-testid="stat-total-users">{stats.total_users}</p>
                  </div>
                  <div className="w-12 h-12 rounded-full bg-blue-100 flex items-center justify-center">
                    <Users className="w-6 h-6 text-blue-600" />
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card className="stat-card">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600 mb-1">Total Vouchers</p>
                    <p className="text-3xl font-bold" data-testid="stat-total-vouchers">{stats.total_vouchers}</p>
                  </div>
                  <div className="w-12 h-12 rounded-full bg-cyan-100 flex items-center justify-center">
                    <Ticket className="w-6 h-6 text-cyan-600" />
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card className="stat-card">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600 mb-1">Active Vouchers</p>
                    <p className="text-3xl font-bold" data-testid="stat-active-vouchers">{stats.active_vouchers}</p>
                  </div>
                  <div className="w-12 h-12 rounded-full bg-green-100 flex items-center justify-center">
                    <TrendingUp className="w-6 h-6 text-green-600" />
                  </div>
                </div>
              </CardContent>
            </Card>
            <Card className="stat-card">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm text-gray-600 mb-1">Total Revenue</p>
                    <p className="text-3xl font-bold" data-testid="stat-total-revenue">${stats.total_revenue.toFixed(2)}</p>
                  </div>
                  <div className="w-12 h-12 rounded-full bg-purple-100 flex items-center justify-center">
                    <DollarSign className="w-6 h-6 text-purple-600" />
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Action Button */}
        <div className="mb-8">
          <Button 
            onClick={() => setShowCreateVoucher(true)}
            className="bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white px-8 py-6 text-lg rounded-full"
            data-testid="create-voucher-btn"
          >
            <Ticket className="w-5 h-5 mr-2" /> Create Vouchers
          </Button>
        </div>

        {/* Tabs */}
        <Tabs defaultValue="vouchers" className="w-full">
          <TabsList className="grid w-full grid-cols-2 mb-6">
            <TabsTrigger value="vouchers" data-testid="vouchers-tab">Vouchers</TabsTrigger>
            <TabsTrigger value="users" data-testid="users-tab">Users</TabsTrigger>
          </TabsList>

          <TabsContent value="vouchers">
            <Card className="border-0 shadow-lg">
              <CardHeader>
                <CardTitle>All Vouchers</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b">
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Code</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Plan</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Status</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Created</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Expires</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {vouchers.map((voucher) => (
                        <tr key={voucher.id} className="border-b hover:bg-gray-50">
                          <td className="py-3 px-4 voucher-code text-sm" data-testid={`admin-voucher-${voucher.code}`}>{voucher.code}</td>
                          <td className="py-3 px-4 text-sm">{voucher.plan_name}</td>
                          <td className="py-3 px-4 text-sm">
                            <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                              voucher.status === 'unused' ? 'bg-green-100 text-green-700' :
                              voucher.status === 'used' ? 'bg-blue-100 text-blue-700' :
                              'bg-red-100 text-red-700'
                            }`}>
                              {voucher.status}
                            </span>
                          </td>
                          <td className="py-3 px-4 text-sm text-gray-600">{new Date(voucher.created_at).toLocaleDateString()}</td>
                          <td className="py-3 px-4 text-sm text-gray-600">{new Date(voucher.expires_at).toLocaleDateString()}</td>
                          <td className="py-3 px-4">
                            <Button 
                              onClick={() => handleDeleteVoucher(voucher.id)}
                              variant="ghost" 
                              size="sm"
                              className="text-red-600 hover:text-red-700 hover:bg-red-50"
                              data-testid={`delete-voucher-${voucher.code}-btn`}
                            >
                              <Trash2 className="w-4 h-4" />
                            </Button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  {vouchers.length === 0 && (
                    <div className="text-center py-12 text-gray-500">
                      No vouchers created yet
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="users">
            <Card className="border-0 shadow-lg">
              <CardHeader>
                <CardTitle>All Users</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b">
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Name</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Email</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Role</th>
                        <th className="text-left py-3 px-4 text-sm font-semibold text-gray-700">Joined</th>
                      </tr>
                    </thead>
                    <tbody>
                      {users.map((u) => (
                        <tr key={u.id} className="border-b hover:bg-gray-50">
                          <td className="py-3 px-4 text-sm" data-testid={`user-name-${u.email}`}>{u.full_name}</td>
                          <td className="py-3 px-4 text-sm">{u.email}</td>
                          <td className="py-3 px-4 text-sm">
                            <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                              u.role === 'admin' ? 'bg-purple-100 text-purple-700' : 'bg-gray-100 text-gray-700'
                            }`}>
                              {u.role}
                            </span>
                          </td>
                          <td className="py-3 px-4 text-sm text-gray-600">{new Date(u.created_at).toLocaleDateString()}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>

      {/* Create Voucher Dialog */}
      <Dialog open={showCreateVoucher} onOpenChange={setShowCreateVoucher}>
        <DialogContent data-testid="create-voucher-dialog">
          <DialogHeader>
            <DialogTitle className="text-2xl font-bold">Create Vouchers</DialogTitle>
            <DialogDescription>Generate vouchers for customers to purchase internet access</DialogDescription>
          </DialogHeader>
          <div className="space-y-4 py-4">
            <div>
              <label className="text-sm font-medium mb-2 block">Select Plan</label>
              <Select 
                value={voucherForm.plan_id} 
                onValueChange={(value) => setVoucherForm({...voucherForm, plan_id: value})}
              >
                <SelectTrigger data-testid="plan-select">
                  <SelectValue placeholder="Choose a plan" />
                </SelectTrigger>
                <SelectContent>
                  {plans.map((plan) => (
                    <SelectItem key={plan.id} value={plan.id} data-testid={`plan-option-${plan.name.toLowerCase()}`}>
                      {plan.name} - ${plan.price}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Quantity</label>
              <Input
                type="number"
                min="1"
                value={voucherForm.quantity}
                onChange={(e) => setVoucherForm({...voucherForm, quantity: parseInt(e.target.value) || 1})}
                data-testid="quantity-input"
              />
            </div>
            <div>
              <label className="text-sm font-medium mb-2 block">Validity (Days)</label>
              <Input
                type="number"
                min="1"
                value={voucherForm.validity_days}
                onChange={(e) => setVoucherForm({...voucherForm, validity_days: parseInt(e.target.value) || 30})}
                data-testid="validity-input"
              />
            </div>
          </div>
          <DialogFooter>
            <Button 
              variant="outline" 
              onClick={() => setShowCreateVoucher(false)}
              data-testid="create-cancel-btn"
            >
              Cancel
            </Button>
            <Button 
              onClick={handleCreateVouchers}
              className="bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white"
              disabled={loading}
              data-testid="create-submit-btn"
            >
              {loading ? "Creating..." : "Create"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}