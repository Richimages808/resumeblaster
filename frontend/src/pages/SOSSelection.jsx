import React, { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { CheckCircle, MapPin, Star, Clock, Shield, ArrowRight, Phone } from 'lucide-react';

export default function SOSSelection() {
    const { sosId } = useParams();
    const navigate = useNavigate();
    const [bookedTalent, setBookedTalent] = useState(null);

    // Mock Available Talent Data (Filtered by "Accepted" the SMS)
    const availableTalent = [
        {
            id: 1,
            name: 'Sarah Jenkins',
            role: 'Model',
            distance: '1.2 miles away',
            rating: 4.9,
            jobs: 42,
            image: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=400&h=400&fit=crop',
            badges: ['Reliable', 'Top Rated']
        },
        {
            id: 2,
            name: 'David Chen',
            role: 'Model',
            distance: '3.5 miles away',
            rating: 5.0,
            jobs: 18,
            image: 'https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?w=400&h=400&fit=crop',
            badges: ['New Face']
        },
        {
            id: 3,
            name: 'Jessica Alva',
            role: 'Model',
            distance: '4.0 miles away',
            rating: 4.8,
            jobs: 156,
            image: 'https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?w=400&h=400&fit=crop',
            badges: ['Pro', 'Fast Responder']
        }
    ];

    const handleBook = (talent) => {
        setBookedTalent(talent);
        // In a real app, this would trigger a backend mutation to assign the job
    };

    if (bookedTalent) {
        return (
            <div className="min-h-screen bg-green-50 flex items-center justify-center p-6">
                <div className="bg-white max-w-md w-full rounded-3xl shadow-xl p-8 text-center animate-in zoom-in duration-300">
                    <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-6">
                        <CheckCircle className="w-10 h-10 text-green-600" />
                    </div>
                    <h1 className="text-2xl font-bold mb-2">Booking Confirmed!</h1>
                    <p className="text-gray-600 mb-8">
                        <span className="font-bold text-black">{bookedTalent.name}</span> has been assigned to your shoot.
                    </p>

                    <div className="bg-gray-50 rounded-xl p-4 mb-8 text-left border border-gray-100">
                        <h3 className="font-bold text-sm text-gray-400 uppercase mb-3">Next Steps</h3>
                        <ul className="space-y-3 text-sm">
                            <li className="flex items-start gap-3">
                                <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
                                <span>Call Sheet sent to {bookedTalent.name}</span>
                            </li>
                            <li className="flex items-start gap-3">
                                <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
                                <span>Arrival time updated to ASAP</span>
                            </li>
                            <li className="flex items-start gap-3">
                                <CheckCircle className="w-5 h-5 text-green-500 flex-shrink-0" />
                                <span>Emergency contact shared via SMS</span>
                            </li>
                        </ul>
                    </div>

                    <button className="w-full bg-black text-white py-4 rounded-xl font-bold hover:bg-gray-900 flex items-center justify-center gap-2">
                        <Phone className="w-4 h-4" /> Call Talent Now
                    </button>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50">
            {/* Header */}
            <div className="bg-red-600 text-white p-6 pb-12">
                <div className="max-w-md mx-auto">
                    <div className="flex items-center gap-2 mb-2 opacity-90">
                        <Shield className="w-4 h-4" />
                        <span className="text-xs font-bold uppercase tracking-wider">Antigravity SOS</span>
                    </div>
                    <h1 className="text-2xl font-bold mb-2">Urgent Replacement Needed</h1>
                    <p className="text-red-100 text-sm">
                        Job: Nike Commercial Shoot • <span className="font-bold bg-white/20 px-2 py-0.5 rounded">HAPPENING NOW</span>
                    </p>
                </div>
            </div>

            {/* Content */}
            <div className="max-w-md mx-auto px-6 -mt-8 pb-20">
                <div className="bg-white rounded-xl shadow-lg p-4 mb-6 flex items-center justify-between">
                    <div>
                        <p className="text-xs text-gray-500 font-bold uppercase">Live Status</p>
                        <p className="font-bold text-green-600 flex items-center gap-1">
                            <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                            3 Talent Available Nearby
                        </p>
                    </div>
                    <Clock className="w-5 h-5 text-gray-400" />
                </div>

                <div className="space-y-4">
                    {availableTalent.map(talent => (
                        <div key={talent.id} className="bg-white rounded-2xl p-4 shadow-sm border border-gray-100">
                            <div className="flex gap-4">
                                <img src={talent.image} alt={talent.name} className="w-20 h-24 object-cover rounded-xl bg-gray-200" />
                                <div className="flex-1">
                                    <div className="flex justify-between items-start">
                                        <div>
                                            <h3 className="font-bold text-lg">{talent.name}</h3>
                                            <p className="text-sm text-gray-500">{talent.role}</p>
                                        </div>
                                        <div className="flex items-center gap-1 bg-gray-50 px-2 py-1 rounded-lg">
                                            <Star className="w-3 h-3 text-yellow-500 fill-yellow-500" />
                                            <span className="text-xs font-bold">{talent.rating}</span>
                                        </div>
                                    </div>

                                    <div className="flex items-center gap-1 text-xs text-gray-500 mt-1 mb-3">
                                        <MapPin className="w-3 h-3" /> {talent.distance}
                                    </div>

                                    <div className="flex flex-wrap gap-1 mb-4">
                                        {talent.badges.map(badge => (
                                            <span key={badge} className="px-2 py-0.5 bg-gray-100 text-gray-600 text-[10px] font-bold uppercase rounded-full">
                                                {badge}
                                            </span>
                                        ))}
                                    </div>
                                </div>
                            </div>
                            <button
                                onClick={() => handleBook(talent)}
                                className="w-full bg-black text-white py-3 rounded-xl font-bold text-sm hover:bg-gray-800 transition-colors flex items-center justify-center gap-2"
                            >
                                Book Now <ArrowRight className="w-4 h-4" />
                            </button>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
