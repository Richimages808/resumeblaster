import React, { useState } from 'react';
import { ChevronLeft, DollarSign, TrendingUp, Clock } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export default function Payments() {
    const navigate = useNavigate();
    const [activeTab, setActiveTab] = useState('earnings');

    // Mock Data
    const stats = {
        totalEarned: 12450.00,
        pending: 850.00,
        available: 2100.00
    };

    const transactions = [
        { id: 1, client: 'Porsche', date: 'Feb 28', amount: 1020.00, status: 'Paid' },
        { id: 2, client: 'Rodarte', date: 'Mar 1', amount: 637.50, status: 'Processing' },
        { id: 3, client: 'Vogue', date: 'Jan 15', amount: 2500.00, status: 'Paid' },
    ];

    return (
        <div className="bg-background min-h-screen pb-20">
            {/* Header */}
            <div className="p-4 flex items-center border-b border-gray-100 bg-white sticky top-0 z-10">
                <button onClick={() => navigate(-1)} className="p-2 -ml-2 mr-2">
                    <ChevronLeft className="w-6 h-6" />
                </button>
                <h1 className="text-lg font-bold">Payments & Payouts</h1>
            </div>

            <div className="p-6">
                {/* Stats Cards */}
                <div className="grid grid-cols-2 gap-4 mb-8">
                    <div className="bg-white p-4 rounded-2xl shadow-sm">
                        <div className="flex items-center text-gray-500 mb-2">
                            <DollarSign className="w-4 h-4 mr-1" />
                            <span className="text-xs font-medium uppercase">Available</span>
                        </div>
                        <div className="text-2xl font-bold">${stats.available.toFixed(2)}</div>
                    </div>
                    <div className="bg-white p-4 rounded-2xl shadow-sm">
                        <div className="flex items-center text-gray-500 mb-2">
                            <Clock className="w-4 h-4 mr-1" />
                            <span className="text-xs font-medium uppercase">Pending</span>
                        </div>
                        <div className="text-2xl font-bold">${stats.pending.toFixed(2)}</div>
                    </div>
                </div>

                {/* Total Earned */}
                <div className="bg-primary text-white p-6 rounded-2xl shadow-lg mb-8">
                    <div className="flex items-center mb-2 opacity-90">
                        <TrendingUp className="w-5 h-5 mr-2" />
                        <span className="text-sm font-medium uppercase">Total Earned</span>
                    </div>
                    <div className="text-4xl font-bold">${stats.totalEarned.toFixed(2)}</div>
                </div>

                {/* Transactions List */}
                <h2 className="text-sm font-bold text-gray-500 uppercase tracking-wider mb-4">Recent Transactions</h2>
                <div className="space-y-4">
                    {transactions.map(tx => (
                        <div key={tx.id} className="bg-white p-4 rounded-xl shadow-sm flex justify-between items-center">
                            <div>
                                <div className="font-bold text-sm">{tx.client}</div>
                                <div className="text-xs text-gray-500">{tx.date}</div>
                            </div>
                            <div className="text-right">
                                <div className="font-bold text-sm">${tx.amount.toFixed(2)}</div>
                                <div className={`text-xs font-medium ${tx.status === 'Paid' ? 'text-green-500' : 'text-orange-500'}`}>
                                    {tx.status}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
