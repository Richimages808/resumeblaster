import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ChevronRight, CreditCard, HelpCircle, FileText, Lock, LogOut, User, ChevronLeft } from 'lucide-react';
import { auth } from '../services/firebase';

export default function Settings() {
    const navigate = useNavigate();

    const handleLogout = async () => {
        try {
            await auth.signOut();
            navigate('/login');
        } catch (error) {
            console.error("Failed to log out", error);
        }
    };

    const menuItems = [
        { icon: User, label: 'Account', path: '/profile/edit' },
        { icon: CreditCard, label: 'Payment and Payouts', path: '/payments' },
        { icon: User, label: 'Refer a Friend', path: '/refer' },
        // Help Center and Terms of Use are now explicitly rendered below
        { icon: Lock, label: 'Privacy Policy', path: '/privacy' },
    ];

    return (
        <div className="bg-background min-h-screen pb-20">
            {/* Header */}
            <div className="p-4 flex items-center border-b border-gray-100 bg-white sticky top-0 z-10">
                <button onClick={() => navigate(-1)} className="p-2 -ml-2 mr-2">
                    <ChevronLeft className="w-6 h-6" />
                </button>
                <h1 className="text-lg font-bold">Settings</h1>
            </div>

            <div className="divide-y divide-gray-100">
                {menuItems.map((item, index) => (
                    <button
                        key={index}
                        onClick={() => item.path && navigate(item.path)}
                        className="w-full flex items-center justify-between p-4 bg-white active:bg-gray-50 transition-colors"
                    >
                        <div className="flex items-center">
                            <item.icon className="w-5 h-5 text-gray-500 mr-3" />
                            <span className="text-sm font-medium text-gray-700">{item.label}</span>
                        </div>
                        <ChevronRight className="w-5 h-5 text-gray-300" />
                    </button>
                ))}

                <div className="bg-white rounded-2xl shadow-sm overflow-hidden mb-6">
                    <button
                        onClick={() => navigate('/help')} // Added onClick for Help Center
                        className="w-full p-4 flex items-center justify-between hover:bg-gray-50 transition-colors border-b border-gray-100"
                    >
                        <div className="flex items-center">
                            <HelpCircle className="w-5 h-5 text-gray-400 mr-3" />
                            <span className="text-sm font-medium">Help Center</span>
                        </div>
                        <ChevronRight className="w-4 h-4 text-gray-300" />
                    </button>
                    <button
                        onClick={() => navigate('/terms')}
                        className="w-full p-4 flex items-center justify-between hover:bg-gray-50 transition-colors border-b border-gray-100"
                    >
                        <div className="flex items-center">
                            <FileText className="w-5 h-5 text-gray-400 mr-3" />
                            <span className="text-sm font-medium">Terms of Use</span>
                        </div>
                        <ChevronRight className="w-4 h-4 text-gray-300" />
                    </button>
                </div>

                <button
                    onClick={handleLogout}
                    className="w-full flex items-center justify-between p-4 bg-white active:bg-gray-50 transition-colors mt-4 text-red-500"
                >
                    <div className="flex items-center">
                        <LogOut className="w-5 h-5 mr-3" />
                        <span className="text-sm font-medium">Logout</span>
                    </div>
                    <ChevronRight className="w-5 h-5 text-gray-300" />
                </button>
            </div>
        </div>
    );
}
