import React, { useState } from 'react';
import { X, Calendar, MapPin, DollarSign, Camera, Loader2 } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export default function CreateShootModal({ isOpen, onClose }) {
    const navigate = useNavigate();
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [formData, setFormData] = useState({
        shootName: '',
        shootType: 'Commercial',
        location: '',
        date: '',
        budget: '',
        duration: 'Full Day'
    });

    if (!isOpen) return null;

    const handleSubmit = (e) => {
        e.preventDefault();
        setIsSubmitting(true);

        // Simulate "AI Processing"
        setTimeout(() => {
            // Build query params
            const params = new URLSearchParams({
                shoot_type: formData.shootType,
                location_city: formData.location,
                availability_date: formData.date,
                budget: formData.budget,
                duration: formData.duration,
                ai_search: 'true'
            });

            navigate(`/explore?${params.toString()}`);
            onClose();
            setIsSubmitting(false);
        }, 1500);
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50 backdrop-blur-sm animate-in fade-in duration-200">
            <div className="bg-white rounded-3xl w-full max-w-lg overflow-hidden shadow-2xl animate-in zoom-in-95 duration-200">
                {/* Header */}
                <div className="bg-black text-white p-6 flex justify-between items-center">
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 bg-white/20 rounded-full flex items-center justify-center backdrop-blur-md">
                            <Camera className="w-5 h-5" />
                        </div>
                        <div>
                            <h2 className="text-xl font-bold">Create a Shoot</h2>
                            <p className="text-white/60 text-xs">Let AI find your perfect team.</p>
                        </div>
                    </div>
                    <button onClick={onClose} className="text-white/60 hover:text-white transition-colors">
                        <X className="w-6 h-6" />
                    </button>
                </div>

                {/* Form */}
                <form onSubmit={handleSubmit} className="p-6 space-y-4">
                    <div>
                        <label className="block text-sm font-medium mb-1.5 text-gray-700">Shoot Name</label>
                        <input
                            type="text"
                            placeholder="e.g. Summer Campaign 2024"
                            required
                            className="w-full p-3 bg-gray-50 rounded-xl border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                            value={formData.shootName}
                            onChange={e => setFormData({ ...formData, shootName: e.target.value })}
                        />
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                        <div>
                            <label className="block text-sm font-medium mb-1.5 text-gray-700">Shoot Type</label>
                            <select
                                className="w-full p-3 bg-gray-50 rounded-xl border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all appearance-none"
                                value={formData.shootType}
                                onChange={e => setFormData({ ...formData, shootType: e.target.value })}
                            >
                                <option>Commercial</option>
                                <option>Editorial</option>
                                <option>Lifestyle</option>
                                <option>E-commerce</option>
                                <option>Event</option>
                            </select>
                        </div>
                        <div>
                            <label className="block text-sm font-medium mb-1.5 text-gray-700">Duration</label>
                            <select
                                className="w-full p-3 bg-gray-50 rounded-xl border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all appearance-none"
                                value={formData.duration}
                                onChange={e => setFormData({ ...formData, duration: e.target.value })}
                            >
                                <option>Full Day (8-10h)</option>
                                <option>Half Day (4-5h)</option>
                                <option>Hourly</option>
                            </select>
                        </div>
                    </div>

                    <div className="grid grid-cols-2 gap-4">
                        <div>
                            <label className="block text-sm font-medium mb-1.5 text-gray-700">Location (City)</label>
                            <div className="relative">
                                <MapPin className="absolute left-3 top-3.5 w-4 h-4 text-gray-400" />
                                <input
                                    type="text"
                                    placeholder="New York"
                                    required
                                    className="w-full p-3 pl-10 bg-gray-50 rounded-xl border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                                    value={formData.location}
                                    onChange={e => setFormData({ ...formData, location: e.target.value })}
                                />
                            </div>
                        </div>
                        <div>
                            <label className="block text-sm font-medium mb-1.5 text-gray-700">Date</label>
                            <div className="relative">
                                <Calendar className="absolute left-3 top-3.5 w-4 h-4 text-gray-400" />
                                <input
                                    type="date"
                                    required
                                    className="w-full p-3 pl-10 bg-gray-50 rounded-xl border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                                    value={formData.date}
                                    onChange={e => setFormData({ ...formData, date: e.target.value })}
                                />
                            </div>
                        </div>
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-1.5 text-gray-700">Daily Budget (Per Talent)</label>
                        <div className="relative">
                            <DollarSign className="absolute left-3 top-3.5 w-4 h-4 text-gray-400" />
                            <input
                                type="number"
                                placeholder="1500"
                                required
                                className="w-full p-3 pl-10 bg-gray-50 rounded-xl border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                                value={formData.budget}
                                onChange={e => setFormData({ ...formData, budget: e.target.value })}
                            />
                        </div>
                    </div>

                    <button
                        type="submit"
                        disabled={isSubmitting}
                        className="w-full bg-black text-white font-bold py-4 rounded-xl hover:bg-gray-900 transition-all transform hover:scale-[1.02] active:scale-[0.98] shadow-lg flex items-center justify-center mt-4"
                    >
                        {isSubmitting ? (
                            <>
                                <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                                AI Matching in progress...
                            </>
                        ) : (
                            <>
                                Find Talent
                            </>
                        )}
                    </button>
                </form>
            </div>
        </div>
    );
}
