import React from 'react';
import { Bell, CheckCircle, Eye } from 'lucide-react';

export default function Alerts() {
    // Mock Data
    const alerts = [
        {
            id: 1,
            type: 'visit',
            title: 'Congratulations! You had 3 new visits to your profile.',
            image: 'https://images.unsplash.com/photo-1558591710-4b4a1ae0f04d?auto=format&fit=crop&w=64&h=64&q=80',
            timestamp: 'Nov 27, 2025 1:09AM',
            isNew: true
        },
        {
            id: 2,
            type: 'job',
            title: 'Congratulations! You completed your job.',
            timestamp: 'Feb 26, 2024 7:15AM',
            isNew: false
        },
        {
            id: 3,
            type: 'job',
            title: 'Congratulations! You completed your job.',
            timestamp: 'Feb 26, 2024 7:15AM',
            isNew: false
        },
        {
            id: 4,
            type: 'job',
            title: 'Congratulations! You completed your job.',
            timestamp: 'Feb 26, 2024 7:15AM',
            isNew: false
        },
        {
            id: 5,
            type: 'job',
            title: 'Congratulations! You completed your job.',
            timestamp: 'Feb 26, 2024 7:14AM',
            isNew: false
        },
        {
            id: 6,
            type: 'job',
            title: 'Congratulations! You completed your job.',
            timestamp: 'Feb 26, 2024 7:14AM',
            isNew: false
        }
    ];

    return (
        <div className="bg-background min-h-screen pb-20">
            <div className="p-6">
                <h1 className="text-2xl font-bold mb-8">ALERTS</h1>

                <div className="space-y-6">
                    {alerts.map(alert => (
                        <div key={alert.id} className={`flex items-start ${alert.isNew ? 'bg-gray-50 -mx-6 px-6 py-4' : 'py-2'}`}>
                            <div className="flex-1">
                                <p className="text-gray-600 text-sm mb-2 leading-relaxed">
                                    {alert.title}
                                </p>

                                {alert.image && (
                                    <div className="mb-2">
                                        <img
                                            src={alert.image}
                                            alt="Profile Visit"
                                            className="w-8 h-8 rounded object-cover"
                                        />
                                    </div>
                                )}

                                <div className="text-xs text-gray-400">
                                    {alert.timestamp}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
