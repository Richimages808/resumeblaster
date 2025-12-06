import React, { useState, useEffect } from 'react';
import {
    Users, DollarSign, AlertTriangle, CheckCircle, BarChart2,
    MoreHorizontal, X, ExternalLink, Mail, Database, FileText, Briefcase, TrendingUp, Plus, ChevronRight, Download, Siren
} from 'lucide-react';
import { db, auth } from '../services/firebase';
import {
    collection, getDocs, doc, updateDoc, addDoc,
    serverTimestamp, query, orderBy, where, limit
} from 'firebase/firestore';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

export default function AdminDashboard() {
    const [stats, setStats] = useState({
        totalUsers: 0,
        totalRevenue: 24500.00, // Mock revenue
        pendingApprovals: 0,
        activeDisputes: 2 // Mock disputes
    });
    const [activeTab, setActiveTab] = useState('overview'); // overview, requests, disputes, financials
    const [requests, setRequests] = useState([]);
    const [loading, setLoading] = useState(true);
    const [selectedRequest, setSelectedRequest] = useState(null);
    const [selectedDispute, setSelectedDispute] = useState(null);
    const [activeModal, setActiveModal] = useState(null); // 'addUser', 'broadcast', 'sos', 'jobs'
    const [jobModalTab, setJobModalTab] = useState('overview'); // overview, financials, callsheet
    const [selectedJob, setSelectedJob] = useState(null);
    const [isSeeding, setIsSeeding] = useState(false);
    const [filterRole, setFilterRole] = useState('All');
    const [sortOrder, setSortOrder] = useState('newest');

    // Mock Data for Graphs
    const data = [
        { name: 'Mon', applications: 4, signups: 2, jobs: 1 },
        { name: 'Tue', applications: 3, signups: 5, jobs: 2 },
        { name: 'Wed', applications: 7, signups: 8, jobs: 3 },
        { name: 'Thu', applications: 5, signups: 4, jobs: 2 },
        { name: 'Fri', applications: 9, signups: 7, jobs: 5 },
        { name: 'Sat', applications: 12, signups: 10, jobs: 8 },
        { name: 'Sun', applications: 8, signups: 6, jobs: 4 },
    ];

    // Mock Data for Disputes
    const mockDisputes = [
        { id: 1, orderId: '#29381', type: 'No-show', urgency: 'High', client: 'Client A', talent: 'Model 1', description: 'Client claims talent did not arrive. Talent says they were there but client didn\'t answer.', amount: 450.00, status: 'open' },
        { id: 2, orderId: '#29382', type: 'Quality', urgency: 'Medium', client: 'Client B', talent: 'Photographer 2', description: 'Photos delivered were not edited as agreed in the contract.', amount: 800.00, status: 'open' },
        { id: 3, orderId: '#29383', type: 'Cancellation', urgency: 'Low', client: 'Client C', talent: 'HMUA 3', description: 'Client cancelled less than 24 hours before shoot.', amount: 200.00, status: 'open' }
    ];

    // Mock Data for Financials
    const mockTransactions = [
        { id: 1, date: '2025-11-28', client: 'Client A', talent: 'Model 1', amount: 1200.00, status: 'Paid', state: 'CA', taxStatus: '1099-NEC' },
        { id: 2, date: '2025-11-27', client: 'Client B', talent: 'Photographer 2', amount: 850.00, status: 'Paid', state: 'NY', taxStatus: '1099-NEC' },
        { id: 3, date: '2025-11-26', client: 'Client C', talent: 'HMUA 3', amount: 300.00, status: 'Pending', state: 'TX', taxStatus: 'N/A' },
        { id: 4, date: '2025-11-25', client: 'Client D', talent: 'Stylist 4', amount: 1500.00, status: 'Paid', state: 'CA', taxStatus: '1099-NEC' },
        { id: 5, date: '2025-11-24', client: 'Client E', talent: 'Model 5', amount: 2000.00, status: 'Paid', state: 'FL', taxStatus: '1099-NEC' },
    ];

    // Enhanced Mock Data for Jobs
    const mockJobs = [
        {
            id: '88392',
            title: 'Nike Commercial Shoot',
            client: { name: 'Nike Inc.', email: 'marketing@nike.com', phone: '+1 (503) 555-0199' },
            talent: { name: 'Sarah Jenkins', email: 'sarah.j@model.com', phone: '+1 (212) 555-0123', role: 'Model' },
            status: 'In Progress',
            date: 'Nov 28, 2025',
            time: '09:00 AM - 05:00 PM',
            location: 'Milk Studios, NYC',
            financials: {
                rate: 1500.00,
                escrow: 1650.00, // Rate + 10% Fee
                amountDue: 0.00, // Paid upfront
                platformFee: 150.00
            }
        },
        {
            id: '88393',
            title: 'Vogue Editorial',
            client: { name: 'Vogue Magazine', email: 'editors@vogue.com', phone: '+1 (212) 555-0188' },
            talent: { name: 'David Chen', email: 'david.c@photo.com', phone: '+1 (310) 555-0144', role: 'Photographer' },
            status: 'Upcoming',
            date: 'Nov 29, 2025',
            time: '10:00 AM - 04:00 PM',
            location: 'Central Park, NYC',
            financials: {
                rate: 2500.00,
                escrow: 2750.00,
                amountDue: 0.00,
                platformFee: 250.00
            }
        },
        {
            id: '88394',
            title: 'Adidas Social Campaign',
            client: { name: 'Adidas', email: 'social@adidas.com', phone: '+1 (971) 555-0166' },
            talent: { name: 'Jessica Lee', email: 'jess.lee@stylist.com', phone: '+1 (415) 555-0177', role: 'Stylist' },
            status: 'Upcoming',
            date: 'Dec 01, 2025',
            time: '08:00 AM - 06:00 PM',
            location: 'Brooklyn Navy Yard',
            financials: {
                rate: 1200.00,
                escrow: 1320.00,
                amountDue: 0.00,
                platformFee: 120.00
            }
        },
        {
            id: '88390',
            title: 'Zara Fall Lookbook',
            client: { name: 'Zara', email: 'production@zara.com', phone: '+1 (646) 555-0155' },
            talent: { name: 'Michael Ross', email: 'mike.r@model.com', phone: '+1 (323) 555-0199', role: 'Model' },
            status: 'Completed',
            date: 'Nov 25, 2025',
            time: '09:00 AM - 05:00 PM',
            location: 'Pier 59 Studios',
            financials: {
                rate: 1800.00,
                escrow: 0.00, // Released
                amountDue: 0.00,
                platformFee: 180.00
            }
        }
    ];

    const handleMessage = (recipient, type) => {
        const subject = type === 'email' ? `Regarding Job #${selectedJob?.id}` : '';
        const body = `Hi ${recipient.name},\n\nThis is a message from ShootCast Customer Service regarding your upcoming job: ${selectedJob?.title}.\n\n`;

        if (type === 'email') {
            window.open(`mailto:${recipient.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`);
        } else {
            // Simulate SMS
            alert(`📱 SMS Sent to ${recipient.phone}\n\n"${body}"\n\nFrom: Custsvc@shootcast.ai`);
        }
    };

    const fetchRequests = async () => {
        setLoading(true);
        try {
            // Fetch recent requests (limit 100 for now to ensure we get recent approved/denied ones too)
            const q = query(collection(db, 'account_requests'), orderBy('createdAt', 'desc'), limit(100));
            const querySnapshot = await getDocs(q);
            const reqs = querySnapshot.docs.map(doc => ({
                id: doc.id,
                ...doc.data()
            }));
            setRequests(reqs);

            // Update stats
            const pending = reqs.filter(r => r.status === 'pending').length;
            const approved = reqs.filter(r => r.status === 'approved').length;
            setStats(prev => ({
                ...prev,
                totalUsers: approved + 154, // + existing mock users
                pendingApprovals: pending
            }));
        } catch (error) {
            console.error("Error fetching requests:", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchRequests();
    }, []);

    const handleStatusUpdate = async (requestId, newStatus, email) => {
        try {
            if (newStatus === 'approved') {
                const token = await auth.currentUser.getIdToken();
                const response = await fetch(`/api/v1/admin/requests/${requestId}/approve`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': `Bearer ${token}`
                    }
                });

                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.error || 'Failed to approve request');
                }
            } else {
                // For rejection or other status updates, update Firestore directly
                const requestRef = doc(db, 'account_requests', requestId);
                await updateDoc(requestRef, {
                    status: newStatus,
                    updatedAt: serverTimestamp()
                });
            }

            // Update local state
            setRequests(prev => prev.map(req =>
                req.id === requestId ? { ...req, status: newStatus } : req
            ));

            // Update stats
            if (newStatus !== 'pending') {
                setStats(prev => ({ ...prev, pendingApprovals: prev.pendingApprovals - 1 }));
            }

            if (newStatus === 'approved') {
                alert(`Approved! Email sent to ${email} with onboarding instructions.`);
            }
        } catch (error) {
            console.error("Error updating status:", error);
            alert(`Failed to update status: ${error.message}`);
        }
    };

    const seedDatabase = async () => {
        if (!confirm("Generate 20 sample requests? This will populate the database.")) return;
        setIsSeeding(true);
        try {
            const rolesList = ['Model', 'Photographer', 'Makeup Artist', 'Hair Stylist', 'Clothing Stylist'];
            const names = ['Alice', 'Bob', 'Charlie', 'Diana', 'Evan', 'Fiona', 'George', 'Hannah', 'Ian', 'Julia'];

            const promises = Array.from({ length: 20 }).map((_, i) => {
                const isModel = Math.random() > 0.5;
                const role = isModel ? 'Model' : rolesList[Math.floor(Math.random() * rolesList.length)];

                return addDoc(collection(db, 'account_requests'), {
                    name: `${names[i % names.length]} ${String.fromCharCode(65 + i)}`,
                    email: `user${i + 1}@example.com`,
                    roles: [role],
                    instagram: `@user${i + 1}`,
                    website: `https://portfolio${i}.com`,
                    about: "Passionate creative looking to join the platform.",
                    status: 'pending',
                    createdAt: serverTimestamp(),
                    portfolio: {
                        // Use placeholder images
                        sample1: `https://picsum.photos/seed/${i}1/300/400`,
                        sample2: `https://picsum.photos/seed/${i}2/300/400`,
                        sample3: `https://picsum.photos/seed/${i}3/300/400`,
                        sample4: `https://picsum.photos/seed/${i}4/300/400`,
                        ...(isModel ? { video: 'https://www.w3schools.com/html/mov_bbb.mp4' } : {})
                    }
                });
            });

            await Promise.all(promises);
            await fetchRequests();
            alert("Successfully seeded 20 requests!");
        } catch (error) {
            console.error("Seeding error:", error);
            alert("Failed to seed database.");
        } finally {
            setIsSeeding(false);
        }
    };

    const downloadCSV = () => {
        const headers = ['Date', 'Client', 'Talent', 'Amount', 'Status', 'State', 'Tax Form'];
        const rows = mockTransactions.map(t => [t.date, t.client, t.talent, t.amount, t.status, t.state, t.taxStatus]);

        const csvContent = "data:text/csv;charset=utf-8,"
            + headers.join(",") + "\n"
            + rows.map(e => e.join(",")).join("\n");

        const encodedUri = encodeURI(csvContent);
        const link = document.createElement("a");
        link.setAttribute("href", encodedUri);
        link.setAttribute("download", "transactions_report.csv");
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    };

    const handleSOSBlast = () => {
        // Simulate SMS Blast
        const confirmBlast = confirm("⚠️ EMERGENCY SOS TRIGGER ⚠️\n\nAre you sure you want to blast an availability request to all nearby talent for 'Nike Commercial Shoot'?");
        if (confirmBlast) {
            alert("🚀 SOS SENT!\n\n- SMS sent to 12 nearby models.\n- Email notifications dispatched.\n- Client link generated.");
            // In a real app, this would generate a unique ID. For demo, we use '123'.
            window.open('/sos/123', '_blank');
            setActiveModal(null);
        }
    };

    if (loading) return <div className="p-6 text-center flex items-center justify-center h-screen"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div></div>;

    return (
        <div className="bg-gray-50 min-h-screen p-6 pb-20">
            <div className="flex justify-between items-center mb-8">
                <h1 className="text-2xl font-bold">Admin Dashboard</h1>
                <button
                    onClick={seedDatabase}
                    disabled={isSeeding}
                    className="flex items-center px-4 py-2 bg-gray-200 hover:bg-gray-300 rounded-lg text-sm font-medium transition-colors"
                >
                    <Database className="w-4 h-4 mr-2" />
                    {isSeeding ? 'Seeding...' : 'Seed Data'}
                </button>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
                <div className="bg-white p-4 rounded-2xl shadow-sm border border-gray-100">
                    <div className="flex items-center text-gray-500 mb-2">
                        <Users className="w-4 h-4 mr-1" />
                        <span className="text-xs font-medium uppercase">Total Users</span>
                    </div>
                    <div className="text-2xl font-bold">{stats.totalUsers}</div>
                </div>

                <div className="bg-white p-4 rounded-2xl shadow-sm border border-gray-100">
                    <div className="flex items-center text-gray-500 mb-2">
                        <DollarSign className="w-4 h-4 mr-1" />
                        <span className="text-xs font-medium uppercase">Revenue</span>
                    </div>
                    <div className="text-2xl font-bold">${stats.totalRevenue.toLocaleString()}</div>
                </div>

                <div className="bg-white p-4 rounded-2xl shadow-sm border border-gray-100">
                    <div className="flex items-center text-orange-500 mb-2">
                        <CheckCircle className="w-4 h-4 mr-1" />
                        <span className="text-xs font-medium uppercase">Pending</span>
                    </div>
                    <div className="text-2xl font-bold">{stats.pendingApprovals}</div>
                </div>

                <div className="bg-white p-4 rounded-2xl shadow-sm border border-gray-100">
                    <div className="flex items-center text-red-500 mb-2">
                        <AlertTriangle className="w-4 h-4 mr-1" />
                        <span className="text-xs font-medium uppercase">Disputes</span>
                    </div>
                    <div className="text-2xl font-bold">{stats.activeDisputes}</div>
                </div>
            </div>

            {/* Tabs */}
            <div className="flex mb-6 border-b border-gray-200 overflow-x-auto">
                <button
                    onClick={() => setActiveTab('overview')}
                    className={`pb-3 px-4 text-sm font-bold transition-colors whitespace-nowrap ${activeTab === 'overview' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                >
                    Overview
                </button>
                <button
                    onClick={() => setActiveTab('requests')}
                    className={`pb-3 px-4 text-sm font-bold transition-colors whitespace-nowrap ${activeTab === 'requests' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                >
                    Requests ({requests.filter(r => r.status === 'pending').length})
                </button>
                <button
                    onClick={() => setActiveTab('disputes')}
                    className={`pb-3 px-4 text-sm font-bold transition-colors whitespace-nowrap ${activeTab === 'disputes' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                >
                    Disputes
                </button>
                <button
                    onClick={() => setActiveTab('financials')}
                    className={`pb-3 px-4 text-sm font-bold transition-colors whitespace-nowrap ${activeTab === 'financials' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                >
                    Financials
                </button>
            </div>

            {activeTab === 'overview' && (
                <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                        <h3 className="font-bold text-lg mb-4">Recent Activity</h3>
                        <div className="space-y-4">
                            {requests.slice(0, 3).map(request => (
                                <div key={request.id} className="flex items-center justify-between">
                                    <div>
                                        <p className="font-medium">{request.name} applied as {request.roles.join(', ')}</p>
                                        <p className="text-sm text-gray-500">{new Date(request.createdAt?.toDate()).toLocaleDateString()}</p>
                                    </div>
                                    <span className="px-3 py-1 bg-blue-100 text-blue-700 text-xs font-bold rounded-full">New</span>
                                </div>
                            ))}
                        </div>
                    </div>

                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                        <h3 className="font-bold text-lg mb-4">Quick Actions</h3>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <button
                                onClick={() => setActiveModal('addUser')}
                                className="flex items-center justify-center px-4 py-3 bg-gray-100 hover:bg-gray-200 rounded-xl font-medium transition-colors"
                            >
                                <Plus className="w-4 h-4 mr-2" /> Add New User
                            </button>
                            <button
                                onClick={() => setActiveModal('broadcast')}
                                className="flex items-center justify-center px-4 py-3 bg-gray-100 hover:bg-gray-200 rounded-xl font-medium transition-colors"
                            >
                                <Mail className="w-4 h-4 mr-2" /> Send Broadcast Email
                            </button>
                            <button
                                onClick={() => setActiveModal('jobs')}
                                className="flex items-center justify-center px-4 py-3 bg-gray-100 hover:bg-gray-200 rounded-xl font-medium transition-colors"
                            >
                                <Briefcase className="w-4 h-4 mr-2" /> Open Jobs
                            </button>
                            <button
                                onClick={() => setActiveModal('sos')}
                                className="flex items-center justify-center px-4 py-3 bg-red-50 text-red-600 border border-red-100 hover:bg-red-100 rounded-xl font-bold transition-colors animate-pulse"
                            >
                                <Siren className="w-4 h-4 mr-2" /> EMERGENCY SOS
                            </button>
                        </div>
                    </div>

                    {/* Trend Graph */}
                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                        <div className="flex items-center justify-between mb-6">
                            <h3 className="font-bold text-lg flex items-center gap-2">
                                <TrendingUp className="w-5 h-5" /> Platform Trends
                            </h3>
                            <select className="bg-gray-50 border border-gray-200 rounded-lg px-3 py-1 text-sm">
                                <option>Last 7 Days</option>
                                <option>Last 30 Days</option>
                            </select>
                        </div>
                        <div className="h-[300px] w-full">
                            <ResponsiveContainer width="100%" height="100%">
                                <LineChart data={data}>
                                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f0f0f0" />
                                    <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#9ca3af', fontSize: 12 }} dy={10} />
                                    <YAxis axisLine={false} tickLine={false} tick={{ fill: '#9ca3af', fontSize: 12 }} />
                                    <Tooltip
                                        contentStyle={{ borderRadius: '12px', border: 'none', boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)' }}
                                        cursor={{ stroke: '#f3f4f6', strokeWidth: 2 }}
                                    />
                                    <Line type="monotone" dataKey="applications" stroke="#000000" strokeWidth={3} dot={{ r: 4, fill: '#000000', strokeWidth: 2, stroke: '#fff' }} activeDot={{ r: 6 }} name="Applications" />
                                    <Line type="monotone" dataKey="signups" stroke="#3b82f6" strokeWidth={3} dot={{ r: 4, fill: '#3b82f6', strokeWidth: 2, stroke: '#fff' }} name="Sign Ups" />
                                    <Line type="monotone" dataKey="jobs" stroke="#10b981" strokeWidth={3} dot={{ r: 4, fill: '#10b981', strokeWidth: 2, stroke: '#fff' }} name="Jobs Posted" />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>
            )}

            {activeTab === 'requests' && (
                <div className="space-y-4 animate-in fade-in slide-in-from-bottom-4 duration-500">
                    {/* Filters & Sorting */}
                    <div className="flex flex-col md:flex-row gap-4 mb-6 justify-between">
                        <div className="flex gap-2 overflow-x-auto pb-2 md:pb-0">
                            {['All', 'Model', 'Photographer', 'Makeup Artist', 'Hair Stylist', 'Clothing Stylist'].map(role => (
                                <button
                                    key={role}
                                    onClick={() => setFilterRole(role)}
                                    className={`px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-colors ${filterRole === role ? 'bg-black text-white' : 'bg-white border border-gray-200 text-gray-600 hover:bg-gray-50'}`}
                                >
                                    {role}
                                </button>
                            ))}
                        </div>
                        <select
                            value={sortOrder}
                            onChange={(e) => setSortOrder(e.target.value)}
                            className="bg-white border border-gray-200 text-gray-700 text-sm rounded-lg focus:ring-black focus:border-black block p-2.5"
                        >
                            <option value="newest">Newest First</option>
                            <option value="oldest">Oldest First</option>
                        </select>
                    </div>

                    {requests
                        .filter(r => {
                            // Filter by Role
                            if (filterRole !== 'All' && !r.roles.includes(filterRole)) return false;

                            // Filter by Visibility Rule:
                            // Show if Pending OR (Approved/Rejected AND updated within last 7 days)
                            if (r.status === 'pending') return true;

                            const sevenDaysAgo = new Date();
                            sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);

                            // Use updatedAt if available, else createdAt
                            const dateToCheck = r.updatedAt ? r.updatedAt.toDate() : r.createdAt?.toDate();
                            return dateToCheck > sevenDaysAgo;
                        })
                        .sort((a, b) => {
                            const dateA = a.createdAt?.toDate() || new Date(0);
                            const dateB = b.createdAt?.toDate() || new Date(0);
                            return sortOrder === 'newest' ? dateB - dateA : dateA - dateB;
                        })
                        .length === 0 ? (
                        <div className="bg-white p-12 rounded-2xl shadow-sm border border-gray-100 text-center text-gray-500">
                            <FileText className="w-12 h-12 mx-auto text-gray-300 mb-4" />
                            <p className="text-lg font-medium text-gray-900">No requests found</p>
                            <p className="text-sm">Try adjusting your filters.</p>
                        </div>
                    ) : (
                        requests
                            .filter(r => {
                                if (filterRole !== 'All' && !r.roles.includes(filterRole)) return false;
                                if (r.status === 'pending') return true;
                                const sevenDaysAgo = new Date();
                                sevenDaysAgo.setDate(sevenDaysAgo.getDate() - 7);
                                const dateToCheck = r.updatedAt ? r.updatedAt.toDate() : r.createdAt?.toDate();
                                return dateToCheck > sevenDaysAgo;
                            })
                            .sort((a, b) => {
                                const dateA = a.createdAt?.toDate() || new Date(0);
                                const dateB = b.createdAt?.toDate() || new Date(0);
                                return sortOrder === 'newest' ? dateB - dateA : dateA - dateB;
                            })
                            .map(request => (
                                <div
                                    key={request.id}
                                    className={`bg-white p-4 rounded-2xl shadow-sm border flex items-center justify-between cursor-pointer hover:border-gray-300 transition-colors ${request.status === 'pending' ? 'border-gray-100' : 'border-gray-200 bg-gray-50'}`}
                                    onClick={() => setSelectedRequest(request)}
                                >
                                    <div className="flex items-center">
                                        <img src={request.portfolio?.sample1 || 'https://via.placeholder.com/150'} alt={request.name} className="w-12 h-12 rounded-full object-cover mr-4" />
                                        <div>
                                            <p className={`font-bold ${request.status !== 'pending' ? 'text-gray-600' : ''}`}>{request.name}</p>
                                            <p className="text-sm text-gray-500">{request.roles.join(', ')} • {new Date(request.createdAt?.toDate()).toLocaleDateString()}</p>
                                        </div>
                                    </div>
                                    <div className="flex items-center space-x-2">
                                        {request.status === 'pending' && <span className="px-3 py-1 bg-orange-100 text-orange-700 text-xs font-bold rounded-full">Pending</span>}
                                        {request.status === 'approved' && <span className="px-3 py-1 bg-green-100 text-green-700 text-xs font-bold rounded-full">Approved</span>}
                                        {request.status === 'rejected' && <span className="px-3 py-1 bg-red-100 text-red-700 text-xs font-bold rounded-full">Denied</span>}
                                        <ChevronRight className="w-4 h-4 text-gray-400" />
                                    </div>
                                </div>
                            ))
                    )}
                </div>
            )}

            {activeTab === 'disputes' && (
                <div className="space-y-4 animate-in fade-in slide-in-from-bottom-4 duration-500">
                    <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                        <h3 className="font-bold text-lg mb-4">Active Disputes</h3>
                        <div className="space-y-4">
                            {mockDisputes.map((dispute) => (
                                <div key={dispute.id} className="border border-gray-100 rounded-xl p-4 flex flex-col md:flex-row gap-4 justify-between items-start">
                                    <div>
                                        <div className="flex items-center gap-2 mb-2">
                                            <span className={`px-2 py-0.5 rounded-full text-xs font-bold uppercase ${dispute.urgency === 'High' ? 'bg-red-100 text-red-700' : 'bg-yellow-100 text-yellow-700'}`}>
                                                {dispute.urgency}
                                            </span>
                                            <span className="text-gray-500 text-sm">Order {dispute.orderId}</span>
                                            <span className="text-gray-400 text-sm">• {dispute.type}</span>
                                        </div>
                                        <h4 className="font-bold">{dispute.client} vs {dispute.talent}</h4>
                                        <p className="text-sm text-gray-500 max-w-lg mt-1">
                                            {dispute.description}
                                        </p>
                                        <p className="text-sm font-bold mt-2">Disputed Amount: ${dispute.amount.toFixed(2)}</p>
                                    </div>
                                    <div className="flex gap-2">
                                        <button className="px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg text-sm font-bold transition-colors">Request Info</button>
                                        <button
                                            onClick={() => setSelectedDispute(dispute)}
                                            className="px-4 py-2 bg-black text-white hover:bg-gray-800 rounded-lg text-sm font-bold transition-colors"
                                        >
                                            Resolve
                                        </button>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            )}

            {activeTab === 'financials' && (
                <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                            <h3 className="text-gray-500 text-sm font-bold uppercase mb-2">Total Revenue</h3>
                            <div className="text-3xl font-bold">$24,500.00</div>
                            <div className="text-green-500 text-sm font-medium mt-1 flex items-center gap-1">
                                <TrendingUp className="w-3 h-3" /> +12% from last month
                            </div>
                        </div>
                        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                            <h3 className="text-gray-500 text-sm font-bold uppercase mb-2">Pending Payouts</h3>
                            <div className="text-3xl font-bold">$4,200.00</div>
                            <div className="text-gray-400 text-sm font-medium mt-1">
                                15 payouts scheduled
                            </div>
                        </div>
                        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                            <h3 className="text-gray-500 text-sm font-bold uppercase mb-2">Platform Fees</h3>
                            <div className="text-3xl font-bold">$2,450.00</div>
                            <div className="text-gray-400 text-sm font-medium mt-1">
                                10% take rate
                            </div>
                        </div>
                    </div>

                    {/* Financial Reports */}
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                            <h3 className="font-bold text-lg mb-4 flex items-center gap-2">
                                <FileText className="w-5 h-5" /> Tax Filings Estimator (1099-NEC)
                            </h3>
                            <div className="overflow-x-auto">
                                <table className="w-full text-sm text-left">
                                    <thead className="text-gray-500 border-b border-gray-100">
                                        <tr>
                                            <th className="pb-2">State</th>
                                            <th className="pb-2">Filings Needed</th>
                                            <th className="pb-2">Est. Liability</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-gray-50">
                                        <tr><td className="py-2">California</td><td className="py-2 font-bold">12</td><td className="py-2 text-gray-500">$0 (Info Only)</td></tr>
                                        <tr><td className="py-2">New York</td><td className="py-2 font-bold">8</td><td className="py-2 text-gray-500">$0 (Info Only)</td></tr>
                                        <tr><td className="py-2">Texas</td><td className="py-2 font-bold">5</td><td className="py-2 text-gray-500">N/A</td></tr>
                                    </tbody>
                                </table>
                            </div>
                            <p className="text-xs text-gray-400 mt-4">*Estimates based on &gt;$600 payouts per talent.</p>
                        </div>

                        <div className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100">
                            <h3 className="font-bold text-lg mb-4 flex items-center gap-2">
                                <BarChart2 className="w-5 h-5" /> Performance Metrics
                            </h3>
                            <div className="space-y-4">
                                <div className="flex justify-between items-center">
                                    <span className="text-gray-600">Gross Profit Margin</span>
                                    <span className="font-bold text-green-600">22%</span>
                                </div>
                                <div className="w-full bg-gray-100 rounded-full h-2">
                                    <div className="bg-green-500 h-2 rounded-full" style={{ width: '22%' }}></div>
                                </div>

                                <div className="flex justify-between items-center mt-4">
                                    <span className="text-gray-600">Avg. Order Value</span>
                                    <span className="font-bold">$1,250.00</span>
                                </div>
                                <div className="w-full bg-gray-100 rounded-full h-2">
                                    <div className="bg-blue-500 h-2 rounded-full" style={{ width: '65%' }}></div>
                                </div>

                                <div className="flex justify-between items-center mt-4">
                                    <span className="text-gray-600">Client Retention</span>
                                    <span className="font-bold">85%</span>
                                </div>
                                <div className="w-full bg-gray-100 rounded-full h-2">
                                    <div className="bg-purple-500 h-2 rounded-full" style={{ width: '85%' }}></div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
                        <div className="p-6 border-b border-gray-100 flex justify-between items-center">
                            <h3 className="font-bold text-lg">Recent Transactions</h3>
                            <button
                                onClick={downloadCSV}
                                className="flex items-center text-sm font-bold text-gray-500 hover:text-black transition-colors"
                            >
                                <Download className="w-4 h-4 mr-1" /> Export CSV
                            </button>
                        </div>
                        <div className="overflow-x-auto">
                            <table className="w-full text-left text-sm">
                                <thead className="bg-gray-50 text-gray-500">
                                    <tr>
                                        <th className="px-6 py-3 font-bold">Date</th>
                                        <th className="px-6 py-3 font-bold">Client</th>
                                        <th className="px-6 py-3 font-bold">Talent</th>
                                        <th className="px-6 py-3 font-bold">Amount</th>
                                        <th className="px-6 py-3 font-bold">State</th>
                                        <th className="px-6 py-3 font-bold">Status</th>
                                    </tr>
                                </thead>
                                <tbody className="divide-y divide-gray-100">
                                    {mockTransactions.map((t) => (
                                        <tr key={t.id} className="hover:bg-gray-50 transition-colors">
                                            <td className="px-6 py-4 text-gray-500">{t.date}</td>
                                            <td className="px-6 py-4 font-medium">{t.client}</td>
                                            <td className="px-6 py-4">{t.talent}</td>
                                            <td className="px-6 py-4 font-bold">${t.amount.toFixed(2)}</td>
                                            <td className="px-6 py-4">{t.state}</td>
                                            <td className="px-6 py-4">
                                                <span className={`px-2 py-1 rounded-full text-xs font-bold ${t.status === 'Paid' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'}`}>
                                                    {t.status}
                                                </span>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            )}

            {/* Dispute Resolution Modal */}
            {selectedDispute && (
                <div className="fixed inset-0 z-30 bg-black/50 flex items-center justify-center p-4 animate-in fade-in duration-200">
                    <div className="bg-white rounded-2xl shadow-xl max-w-lg w-full p-6 space-y-6">
                        <div className="flex justify-between items-center">
                            <h3 className="text-xl font-bold">Resolve Dispute {selectedDispute.orderId}</h3>
                            <button onClick={() => setSelectedDispute(null)} className="p-2 hover:bg-gray-100 rounded-full">
                                <X className="w-5 h-5" />
                            </button>
                        </div>

                        <div className="bg-gray-50 p-4 rounded-xl space-y-2">
                            <div className="flex justify-between text-sm">
                                <span className="text-gray-500">Disputed Amount</span>
                                <span className="font-bold">${selectedDispute.amount.toFixed(2)}</span>
                            </div>
                            <div className="flex justify-between text-sm">
                                <span className="text-gray-500">Issue Type</span>
                                <span className="font-medium">{selectedDispute.type}</span>
                            </div>
                        </div>

                        <div className="space-y-3">
                            <p className="text-sm font-bold text-gray-500 uppercase">Resolution Actions</p>
                            <button className="w-full flex items-center justify-between p-4 border border-gray-200 rounded-xl hover:border-black hover:bg-gray-50 transition-all group">
                                <div className="text-left">
                                    <span className="block font-bold">Refund Client</span>
                                    <span className="text-xs text-gray-500">Return funds to client's payment method</span>
                                </div>
                                <ChevronRight className="w-4 h-4 text-gray-300 group-hover:text-black" />
                            </button>
                            <button className="w-full flex items-center justify-between p-4 border border-gray-200 rounded-xl hover:border-black hover:bg-gray-50 transition-all group">
                                <div className="text-left">
                                    <span className="block font-bold">Release Payout to Talent</span>
                                    <span className="text-xs text-gray-500">Override dispute and pay talent</span>
                                </div>
                                <ChevronRight className="w-4 h-4 text-gray-300 group-hover:text-black" />
                            </button>
                            <button className="w-full flex items-center justify-between p-4 border border-gray-200 rounded-xl hover:border-black hover:bg-gray-50 transition-all group">
                                <div className="text-left">
                                    <span className="block font-bold">Issue Platform Credit</span>
                                    <span className="text-xs text-gray-500">Give credit to client for future bookings</span>
                                </div>
                                <ChevronRight className="w-4 h-4 text-gray-300 group-hover:text-black" />
                            </button>
                        </div>

                        <div className="pt-4 border-t border-gray-100">
                            <button className="w-full py-3 text-red-600 font-bold hover:bg-red-50 rounded-xl transition-colors">
                                Ban User (Extreme Case)
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Quick Action Modals */}
            {activeModal === 'addUser' && (
                <div className="fixed inset-0 z-40 bg-black/50 flex items-center justify-center p-4 animate-in fade-in duration-200">
                    <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6">
                        <div className="flex justify-between items-center mb-4">
                            <h3 className="text-xl font-bold">Add New User</h3>
                            <button onClick={() => setActiveModal(null)}><X className="w-5 h-5" /></button>
                        </div>
                        <div className="space-y-4">
                            <input type="text" placeholder="Full Name" className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200" />
                            <input type="email" placeholder="Email Address" className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200" />
                            <select className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200">
                                <option>Select Role...</option>
                                <option>Model</option>
                                <option>Photographer</option>
                                <option>Client</option>
                            </select>
                            <button className="w-full bg-black text-white py-3 rounded-xl font-bold hover:bg-gray-900" onClick={() => setActiveModal(null)}>Create User</button>
                        </div>
                    </div>
                </div>
            )}

            {activeModal === 'broadcast' && (
                <div className="fixed inset-0 z-40 bg-black/50 flex items-center justify-center p-4 animate-in fade-in duration-200">
                    <div className="bg-white rounded-2xl shadow-xl max-w-lg w-full p-6">
                        <div className="flex justify-between items-center mb-4">
                            <h3 className="text-xl font-bold">Broadcast Email</h3>
                            <button onClick={() => setActiveModal(null)}><X className="w-5 h-5" /></button>
                        </div>
                        <div className="space-y-4">
                            <input type="text" placeholder="Subject Line" className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200" />
                            <textarea rows={4} placeholder="Message to all users..." className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200"></textarea>
                            <div className="flex justify-end">
                                <button className="bg-black text-white px-6 py-3 rounded-xl font-bold hover:bg-gray-900" onClick={() => setActiveModal(null)}>Send Broadcast</button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {activeModal === 'sos' && (
                <div className="fixed inset-0 z-40 bg-black/50 flex items-center justify-center p-4 animate-in fade-in duration-200">
                    <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6 border-2 border-red-100">
                        <div className="flex justify-between items-center mb-6">
                            <h3 className="text-xl font-bold text-red-600 flex items-center gap-2">
                                <Siren className="w-6 h-6" /> EMERGENCY SOS
                            </h3>
                            <button onClick={() => setActiveModal(null)}><X className="w-5 h-5" /></button>
                        </div>
                        <p className="text-gray-600 mb-6 text-sm">
                            This will instantly notify all available talent matching the job criteria via SMS and Push Notification.
                        </p>
                        <div className="space-y-4">
                            <div>
                                <label className="block text-xs font-bold text-gray-500 uppercase mb-1">Select Active Job</label>
                                <select className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200 font-medium">
                                    <option>Nike Commercial Shoot (Today, 2pm)</option>
                                    <option>Vogue Editorial (Tomorrow, 9am)</option>
                                </select>
                            </div>
                            <button
                                onClick={handleSOSBlast}
                                className="w-full bg-red-600 text-white py-4 rounded-xl font-bold hover:bg-red-700 shadow-lg shadow-red-200 transition-all transform hover:scale-[1.02]"
                            >
                                BLAST AVAILABILITY REQUEST
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {activeModal === 'jobs' && (
                <div className="fixed inset-0 z-40 bg-black/50 flex items-center justify-center p-4 animate-in fade-in duration-200">
                    <div className="bg-white rounded-2xl shadow-xl max-w-4xl w-full h-[80vh] flex flex-col overflow-hidden">
                        {!selectedJob ? (
                            // JOB LIST VIEW
                            <>
                                <div className="p-6 border-b border-gray-100 flex justify-between items-center bg-gray-50">
                                    <h3 className="text-2xl font-bold">Job Management</h3>
                                    <button onClick={() => setActiveModal(null)} className="p-2 hover:bg-gray-200 rounded-full transition-colors"><X className="w-6 h-6" /></button>
                                </div>
                                <div className="flex-1 overflow-y-auto p-6">
                                    <div className="space-y-4">
                                        {mockJobs.map(job => (
                                            <div
                                                key={job.id}
                                                onClick={() => setSelectedJob(job)}
                                                className="p-4 border border-gray-100 rounded-xl flex justify-between items-center hover:bg-gray-50 cursor-pointer transition-colors group"
                                            >
                                                <div className="flex items-center gap-4">
                                                    <div className={`w-12 h-12 rounded-full flex items-center justify-center font-bold text-white ${job.status === 'In Progress' ? 'bg-green-500 animate-pulse' :
                                                        job.status === 'Upcoming' ? 'bg-blue-500' : 'bg-gray-400'
                                                        }`}>
                                                        {job.client.name[0]}
                                                    </div>
                                                    <div>
                                                        <h4 className="font-bold text-lg group-hover:text-blue-600 transition-colors">{job.title}</h4>
                                                        <p className="text-sm text-gray-500">{job.client.name} • {job.date}</p>
                                                    </div>
                                                </div>
                                                <div className="text-right">
                                                    <span className={`px-3 py-1 text-xs font-bold rounded-full uppercase tracking-wider ${job.status === 'In Progress' ? 'bg-green-100 text-green-700' :
                                                        job.status === 'Upcoming' ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-600'
                                                        }`}>
                                                        {job.status}
                                                    </span>
                                                    <p className="text-xs text-gray-400 mt-2">ID: #{job.id}</p>
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            </>
                        ) : (
                            // JOB DETAIL VIEW
                            <>
                                {/* Modal Header */}
                                <div className="p-6 border-b border-gray-100 flex justify-between items-center bg-gray-50">
                                    <div>
                                        <button onClick={() => setSelectedJob(null)} className="text-sm text-gray-500 hover:text-black mb-1 flex items-center gap-1">
                                            <ChevronRight className="w-4 h-4 rotate-180" /> Back to List
                                        </button>
                                        <h3 className="text-2xl font-bold flex items-center gap-3">
                                            {selectedJob.title}
                                            <span className={`px-3 py-1 text-xs font-bold rounded-full uppercase tracking-wider ${selectedJob.status === 'In Progress' ? 'bg-green-100 text-green-700' :
                                                selectedJob.status === 'Upcoming' ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-600'
                                                }`}>{selectedJob.status}</span>
                                        </h3>
                                        <p className="text-gray-500 text-sm mt-1">Job ID: #{selectedJob.id} • Created Nov 24, 2025</p>
                                    </div>
                                    <button onClick={() => setActiveModal(null)} className="p-2 hover:bg-gray-200 rounded-full transition-colors"><X className="w-6 h-6" /></button>
                                </div>

                                {/* Modal Tabs */}
                                <div className="flex border-b border-gray-100 px-6">
                                    {['overview', 'financials', 'callsheet'].map(tab => (
                                        <button
                                            key={tab}
                                            onClick={() => setJobModalTab(tab)}
                                            className={`py-4 px-6 text-sm font-bold border-b-2 transition-colors capitalize ${jobModalTab === tab ? 'border-black text-black' : 'border-transparent text-gray-400 hover:text-gray-600'
                                                }`}
                                        >
                                            {tab === 'callsheet' ? 'Call Sheet' : tab}
                                        </button>
                                    ))}
                                </div>

                                {/* Modal Content */}
                                <div className="flex-1 overflow-y-auto p-8 bg-white">
                                    {jobModalTab === 'overview' && (
                                        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                                            <div className="space-y-6">
                                                <section>
                                                    <h4 className="text-xs font-bold text-gray-400 uppercase mb-3">Client Details</h4>
                                                    <div className="p-4 border border-gray-100 rounded-xl space-y-3">
                                                        <div className="flex items-center gap-4">
                                                            <div className="w-12 h-12 bg-black text-white rounded-full flex items-center justify-center font-bold text-lg">{selectedJob.client.name[0]}</div>
                                                            <div>
                                                                <p className="font-bold">{selectedJob.client.name}</p>
                                                                <p className="text-sm text-gray-500">Client</p>
                                                            </div>
                                                        </div>
                                                        <div className="pt-3 border-t border-gray-50 grid grid-cols-2 gap-2">
                                                            <button onClick={() => handleMessage(selectedJob.client, 'email')} className="flex items-center justify-center gap-2 py-2 bg-gray-50 hover:bg-gray-100 rounded-lg text-xs font-bold transition-colors">
                                                                <Mail className="w-3 h-3" /> Email
                                                            </button>
                                                            <button onClick={() => handleMessage(selectedJob.client, 'sms')} className="flex items-center justify-center gap-2 py-2 bg-gray-50 hover:bg-gray-100 rounded-lg text-xs font-bold transition-colors">
                                                                <MoreHorizontal className="w-3 h-3" /> SMS
                                                            </button>
                                                        </div>
                                                    </div>
                                                </section>
                                                <section>
                                                    <h4 className="text-xs font-bold text-gray-400 uppercase mb-3">Talent Roster</h4>
                                                    <div className="p-4 border border-gray-100 rounded-xl space-y-3">
                                                        <div className="flex items-center gap-4">
                                                            <div className="w-10 h-10 bg-gray-200 rounded-full overflow-hidden">
                                                                <img src="https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop" alt="Talent" />
                                                            </div>
                                                            <div>
                                                                <p className="font-bold text-sm">{selectedJob.talent.name}</p>
                                                                <p className="text-xs text-gray-500">{selectedJob.talent.role} • Confirmed</p>
                                                            </div>
                                                        </div>
                                                        <div className="pt-3 border-t border-gray-50 grid grid-cols-2 gap-2">
                                                            <button onClick={() => handleMessage(selectedJob.talent, 'email')} className="flex items-center justify-center gap-2 py-2 bg-gray-50 hover:bg-gray-100 rounded-lg text-xs font-bold transition-colors">
                                                                <Mail className="w-3 h-3" /> Email
                                                            </button>
                                                            <button onClick={() => handleMessage(selectedJob.talent, 'sms')} className="flex items-center justify-center gap-2 py-2 bg-gray-50 hover:bg-gray-100 rounded-lg text-xs font-bold transition-colors">
                                                                <MoreHorizontal className="w-3 h-3" /> SMS
                                                            </button>
                                                        </div>
                                                    </div>
                                                </section>
                                            </div>
                                            <div className="space-y-6">
                                                <section>
                                                    <h4 className="text-xs font-bold text-gray-400 uppercase mb-3">Shoot Details</h4>
                                                    <div className="space-y-4 text-sm">
                                                        <div className="flex justify-between py-2 border-b border-gray-50">
                                                            <span className="text-gray-500">Date</span>
                                                            <span className="font-medium">{selectedJob.date}</span>
                                                        </div>
                                                        <div className="flex justify-between py-2 border-b border-gray-50">
                                                            <span className="text-gray-500">Time</span>
                                                            <span className="font-medium">{selectedJob.time}</span>
                                                        </div>
                                                        <div className="flex justify-between py-2 border-b border-gray-50">
                                                            <span className="text-gray-500">Location</span>
                                                            <span className="font-medium text-right">{selectedJob.location}</span>
                                                        </div>
                                                    </div>
                                                </section>
                                            </div>
                                        </div>
                                    )}

                                    {jobModalTab === 'financials' && (
                                        <div className="space-y-8">
                                            <div className="grid grid-cols-3 gap-4">
                                                <div className="p-4 bg-green-50 rounded-xl border border-green-100">
                                                    <p className="text-xs text-green-600 font-bold uppercase mb-1">Escrowed Amount</p>
                                                    <p className="text-2xl font-bold text-green-900">${selectedJob.financials.escrow.toFixed(2)}</p>
                                                </div>
                                                <div className="p-4 bg-blue-50 rounded-xl border border-blue-100">
                                                    <p className="text-xs text-blue-600 font-bold uppercase mb-1">Platform Fee</p>
                                                    <p className="text-2xl font-bold text-blue-900">${selectedJob.financials.platformFee.toFixed(2)}</p>
                                                </div>
                                                <div className="p-4 bg-gray-50 rounded-xl border border-gray-100">
                                                    <p className="text-xs text-gray-500 font-bold uppercase mb-1">Due Post-Shoot</p>
                                                    <p className="text-2xl font-bold text-gray-900">${selectedJob.financials.amountDue.toFixed(2)}</p>
                                                </div>
                                            </div>

                                            <table className="w-full text-sm text-left">
                                                <thead className="text-xs text-gray-500 uppercase bg-gray-50">
                                                    <tr>
                                                        <th className="px-4 py-3 rounded-l-lg">Item</th>
                                                        <th className="px-4 py-3">Recipient</th>
                                                        <th className="px-4 py-3">Status</th>
                                                        <th className="px-4 py-3 text-right rounded-r-lg">Amount</th>
                                                    </tr>
                                                </thead>
                                                <tbody className="divide-y divide-gray-100">
                                                    <tr>
                                                        <td className="px-4 py-3 font-medium">Day Rate</td>
                                                        <td className="px-4 py-3">{selectedJob.talent.name}</td>
                                                        <td className="px-4 py-3">
                                                            <span className={`px-2 py-0.5 rounded text-xs font-bold ${selectedJob.status === 'Completed' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'}`}>
                                                                {selectedJob.status === 'Completed' ? 'Paid' : 'Escrowed'}
                                                            </span>
                                                        </td>
                                                        <td className="px-4 py-3 text-right">${selectedJob.financials.rate.toFixed(2)}</td>
                                                    </tr>
                                                </tbody>
                                            </table>
                                        </div>
                                    )}

                                    {jobModalTab === 'callsheet' && (
                                        <div className="flex flex-col items-center justify-center h-full text-center space-y-4">
                                            <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center">
                                                <FileText className="w-8 h-8 text-gray-400" />
                                            </div>
                                            <h3 className="text-xl font-bold">Call Sheet Generated</h3>
                                            <p className="text-gray-500 max-w-md">
                                                The call sheet was automatically sent to {selectedJob.talent.name} on {selectedJob.date} at 8:00 AM.
                                            </p>
                                            <button className="px-6 py-3 bg-black text-white rounded-xl font-bold hover:bg-gray-800 transition-colors flex items-center">
                                                <Download className="w-4 h-4 mr-2" /> Download PDF
                                            </button>
                                        </div>
                                    )}
                                </div>
                            </>
                        )}
                    </div>
                </div>
            )}

            {selectedRequest && (
                <div className="fixed inset-0 z-20 bg-white shadow-lg overflow-y-auto animate-in slide-in-from-right-16 duration-300">
                    <div className="sticky top-0 bg-white border-b border-gray-100 p-6 flex items-center justify-between z-10">
                        <div>
                            <h2 className="text-2xl font-bold">{selectedRequest.name}</h2>
                            <p className="text-gray-500">{selectedRequest.roles.join(', ')}</p>
                        </div>
                        <button onClick={() => setSelectedRequest(null)} className="p-2 hover:bg-gray-100 rounded-full">
                            <X className="w-6 h-6" />
                        </button>
                    </div>

                    <div className="p-8">
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                            <div className="md:col-span-1 space-y-6">
                                <div>
                                    <h3 className="font-bold text-sm text-gray-400 uppercase tracking-wider mb-2">Contact</h3>
                                    <div className="space-y-2">
                                        <div className="flex items-center text-sm"><Mail className="w-4 h-4 mr-2" /> {selectedRequest.email}</div>
                                        <div className="flex items-center text-sm"><ExternalLink className="w-4 h-4 mr-2" /> {selectedRequest.website || 'No website'}</div>
                                        <div className="flex items-center text-sm">@ {selectedRequest.instagram || 'No instagram'}</div>
                                    </div>
                                </div>

                                <div>
                                    <h3 className="font-bold text-sm text-gray-400 uppercase tracking-wider mb-2">About</h3>
                                    <p className="text-gray-700 leading-relaxed">{selectedRequest.about}</p>
                                </div>

                                {selectedRequest.status === 'pending' && (
                                    <div className="pt-6 border-t border-gray-100 space-y-3">
                                        <button
                                            onClick={() => { handleStatusUpdate(selectedRequest.id, 'approved', selectedRequest.email); setSelectedRequest(null); }}
                                            className="w-full bg-black text-white py-3 rounded-xl font-bold hover:bg-gray-900"
                                        >
                                            Approve Application
                                        </button>
                                        <button
                                            onClick={() => { handleStatusUpdate(selectedRequest.id, 'rejected', selectedRequest.email); setSelectedRequest(null); }}
                                            className="w-full bg-white border border-gray-200 text-red-600 py-3 rounded-xl font-bold hover:bg-red-50"
                                        >
                                            Deny Application
                                        </button>
                                    </div>
                                )}
                            </div>

                            <div className="md:col-span-2 space-y-6">
                                <h3 className="font-bold text-sm text-gray-400 uppercase tracking-wider">Portfolio</h3>
                                <div className="grid grid-cols-2 gap-4">
                                    {selectedRequest.portfolio && Object.entries(selectedRequest.portfolio).map(([key, url]) => {
                                        if (key === 'video') return null;
                                        return (
                                            <div key={key} className="aspect-[4/5] bg-gray-100 rounded-xl overflow-hidden">
                                                <img src={url} alt={key} className="w-full h-full object-cover" />
                                            </div>
                                        );
                                    })}
                                </div>

                                {selectedRequest.portfolio?.video && (
                                    <div>
                                        <h3 className="font-bold text-sm text-gray-400 uppercase tracking-wider mb-2">Video Reel</h3>
                                        <video controls className="w-full rounded-xl bg-black aspect-video">
                                            <source src={selectedRequest.portfolio.video} type="video/mp4" />
                                            Your browser does not support the video tag.
                                        </video>
                                    </div>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div >
    );
}
