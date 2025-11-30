import React, { useState, useEffect } from 'react';
import { Share2, Settings, MapPin, CheckCircle, Copy, Instagram, Globe, DollarSign, Map, Plane, Hotel } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';

export default function Profile() {
    const { currentUser } = useAuth();
    const [profile, setProfile] = useState(null);
    const [loading, setLoading] = useState(true);
    const [activeTab, setActiveTab] = useState('portfolio');
    const [isEditing, setIsEditing] = useState(false);
    const [showRateModal, setShowRateModal] = useState(false);
    const [rates, setRates] = useState([
        { id: 1, location: 'New York, NY', amount: 1500, type: 'Local' },
        { id: 2, location: 'Los Angeles, CA', amount: 2500, type: 'Travel' }
    ]);
    const [travelEstimate, setTravelEstimate] = useState(null);
    const navigate = useNavigate();
    const fileInputRef = React.useRef(null);

    const handleUploadClick = () => {
        fileInputRef.current?.click();
    };

    const handleFileChange = (event) => {
        const file = event.target.files?.[0];
        if (file) {
            // Mock upload - in real app would upload to Firebase Storage
            const newImage = URL.createObjectURL(file);
            setProfile(prev => ({
                ...prev,
                portfolio: [newImage, ...prev.portfolio]
            }));
        }
    };

    useEffect(() => {
        const fetchProfile = async () => {
            try {
                // In a real app, we fetch from API. For now, mock data based on screenshot.
                // const response = await api.get('/talent/profile');
                // setProfile(response.data);

                // Mock Data
                setProfile({
                    name: "sarah_m",
                    title: "SARAH M. | NYC",
                    subtitle: "Fashion Model",
                    location: "New York, NY",
                    posts: 124,
                    followers: "12.5K",
                    following: 450,
                    profileImage: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=256&q=80",
                    stats: {
                        height: "5' 10\"",
                        hair: "Brown",
                        eyes: "Blue",
                        experience: "5",
                        bust: "34\"",
                        hips: "35\"",
                        waist: "24\"",
                        shoes: "8.0"
                    },
                    bookingLink: "virtualagency.com/sarah-m",
                    portfolio: [
                        "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?auto=format&fit=crop&w=800&q=80",
                        "https://images.unsplash.com/photo-1529139574466-a302c2d56dc8?auto=format&fit=crop&w=800&q=80",
                        "https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=800&q=80",
                        "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=800&q=80",
                        "https://images.unsplash.com/photo-1500917293891-ef795e70e1f6?auto=format&fit=crop&w=800&q=80",
                        "https://images.unsplash.com/photo-1485230405346-71acb9518d9c?auto=format&fit=crop&w=800&q=80",
                    ]
                });
            } catch (error) {
                console.error("Failed to fetch profile", error);
            } finally {
                setLoading(false);
            }
        };

        fetchProfile();
    }, []);

    if (loading) return <div className="p-6 text-center">Loading...</div>;

    return (
        <div className="bg-background min-h-screen pb-20">
            {/* Header */}
            <div className="flex justify-between items-center p-4 border-b border-gray-100">
                <Share2 className="w-6 h-6 text-gray-600" />
                <h1 className="text-lg font-bold">Profile</h1>
                <button
                    onClick={() => navigate('/settings')}
                    className="p-2 hover:bg-gray-100 rounded-full transition-colors"
                >
                    <Settings className="w-6 h-6 text-gray-600" />
                </button>
            </div>

            {/* Profile Card (Instagram Style) */}
            <div className="p-6">
                <div className="flex items-start justify-between mb-6">
                    <div className="relative">
                        <div className="w-24 h-24 rounded-full overflow-hidden border border-gray-200">
                            <img
                                src={profile.profileImage}
                                alt="Profile"
                                className="w-full h-full object-cover"
                            />
                        </div>
                    </div>

                    <div className="flex-1 flex justify-around text-center ml-4 mt-2">
                        <div>
                            <div className="font-bold text-lg">{profile.posts}</div>
                            <div className="text-xs text-gray-500">Posts</div>
                        </div>
                        <div>
                            <div className="font-bold text-lg">{profile.followers}</div>
                            <div className="text-xs text-gray-500">Followers</div>
                        </div>
                        <div>
                            <div className="font-bold text-lg">{profile.following}</div>
                            <div className="text-xs text-gray-500">Following</div>
                        </div>
                    </div>
                </div>

                <div className="mb-6">
                    {isEditing ? (
                        <div className="space-y-2">
                            <input
                                type="text"
                                value={profile.title}
                                onChange={(e) => setProfile({ ...profile, title: e.target.value })}
                                className="w-full border-b border-gray-300 py-1 font-bold text-sm focus:outline-none focus:border-black"
                            />
                            <input
                                type="text"
                                value={profile.subtitle}
                                onChange={(e) => setProfile({ ...profile, subtitle: e.target.value })}
                                className="w-full border-b border-gray-300 py-1 text-sm text-gray-500 focus:outline-none focus:border-black"
                            />
                        </div>
                    ) : (
                        <>
                            <h2 className="font-bold text-sm">{profile.title}</h2>
                            <p className="text-sm text-gray-500">{profile.subtitle}</p>
                        </>
                    )}
                    <a href="#" className="text-sm text-blue-600 flex items-center mt-1">
                        <Globe className="w-3 h-3 mr-1" />
                        {profile.bookingLink}
                    </a>
                </div>

                <div className="flex space-x-3 mb-8">
                    <button
                        onClick={() => setIsEditing(!isEditing)}
                        className={`flex-1 text-sm font-medium py-3 rounded-none transition-colors ${isEditing ? 'bg-green-600 text-white hover:bg-green-700' : 'bg-black text-white hover:bg-gray-900'}`}
                    >
                        {isEditing ? 'Save Profile' : 'Edit Profile'}
                    </button>
                    <button className="flex-1 bg-white border border-black text-black text-sm font-medium py-3 rounded-none hover:bg-gray-50 transition-colors">
                        Share
                    </button>
                </div>

                {/* Tabs */}
                <div className="flex border-b border-gray-100 mb-8">
                    <button
                        className={`flex-1 pb-4 text-xs font-bold tracking-widest uppercase transition-colors ${activeTab === 'portfolio' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                        onClick={() => setActiveTab('portfolio')}
                    >
                        Portfolio
                    </button>
                    <button
                        className={`flex-1 pb-4 text-xs font-bold tracking-widest uppercase transition-colors ${activeTab === 'digitals' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                        onClick={() => setActiveTab('digitals')}
                    >
                        Digitals
                    </button>
                    <button
                        className={`flex-1 pb-4 text-xs font-bold tracking-widest uppercase transition-colors ${activeTab === 'social' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                        onClick={() => setActiveTab('social')}
                    >
                        Social
                    </button>
                    <button
                        className={`flex-1 pb-4 text-xs font-bold tracking-widest uppercase transition-colors ${activeTab === 'rates' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                        onClick={() => setActiveTab('rates')}
                    >
                        Rates
                    </button>
                </div>

                {/* Content */}
                {activeTab === 'portfolio' && (
                    <div className="space-y-4">
                        <input
                            type="file"
                            ref={fileInputRef}
                            className="hidden"
                            accept="image/*"
                            onChange={handleFileChange}
                        />
                        <button
                            onClick={handleUploadClick}
                            className="w-full border-2 border-dashed border-gray-200 rounded-xl p-8 flex flex-col items-center justify-center text-gray-400 hover:border-black hover:text-black transition-colors"
                        >
                            <span className="text-2xl mb-2">+</span>
                            <span className="text-sm font-medium">Upload to Portfolio</span>
                        </button>
                        <div className="columns-2 gap-4 space-y-4">
                            {profile.portfolio.map((img, index) => (
                                <div key={index} className="break-inside-avoid">
                                    <img src={img} alt={`Portfolio ${index}`} className="w-full h-auto object-cover grayscale hover:grayscale-0 transition-all duration-500" />
                                </div>
                            ))}
                        </div>
                    </div>
                )}

                {activeTab === 'digitals' && (
                    <div className="grid grid-cols-4 gap-y-8 text-center">
                        <div>
                            <div className="font-medium text-sm">{profile.stats.height}</div>
                            <div className="text-[10px] text-gray-400 mt-1">Height</div>
                        </div>
                        <div>
                            <div className="font-medium text-sm">{profile.stats.hair}</div>
                            <div className="text-[10px] text-gray-400 mt-1">Hair</div>
                        </div>
                        <div>
                            <div className="font-medium text-sm">{profile.stats.eyes}</div>
                            <div className="text-[10px] text-gray-400 mt-1">Eyes</div>
                        </div>
                        <div>
                            <div className="font-medium text-sm">{profile.stats.experience}</div>
                            <div className="text-[10px] text-gray-400 mt-1">Yrs Exp</div>
                        </div>

                        <div>
                            <div className="font-medium text-sm">{profile.stats.bust}</div>
                            <div className="text-[10px] text-gray-400 mt-1">Bust</div>
                        </div>
                        <div>
                            <div className="font-medium text-sm">{profile.stats.hips}</div>
                            <div className="text-[10px] text-gray-400 mt-1">Hips</div>
                        </div>
                        <div>
                            <div className="font-medium text-sm">{profile.stats.waist}</div>
                            <div className="text-[10px] text-gray-400 mt-1">Waist</div>
                        </div>
                        <div>
                            <div className="font-medium text-sm">{profile.stats.shoes}</div>
                            <div className="text-[10px] text-gray-400 mt-1">Shoes</div>
                        </div>
                    </div>
                )}

                {activeTab === 'rates' && (
                    <div className="space-y-8 animate-in fade-in slide-in-from-bottom-4 duration-300">
                        {/* Home Location */}
                        <div className="bg-gray-50 p-6 rounded-2xl border border-gray-100">
                            <div className="flex items-start justify-between mb-4">
                                <div>
                                    <h3 className="font-bold text-lg flex items-center gap-2">
                                        <MapPin className="w-5 h-5" /> Home Base
                                    </h3>
                                    <p className="text-sm text-gray-500">Used to calculate travel costs.</p>
                                </div>
                                <span className="px-3 py-1 bg-gray-200 text-gray-600 text-xs font-bold rounded-full uppercase">Private</span>
                            </div>
                            <input
                                type="text"
                                defaultValue="New York, NY"
                                className="w-full p-3 bg-white border border-gray-200 rounded-xl font-medium"
                            />
                        </div>

                        {/* Rate Cards */}
                        <div>
                            <div className="flex justify-between items-center mb-4">
                                <h3 className="font-bold text-lg">Rate Cards</h3>
                                <button
                                    onClick={() => { setShowRateModal(true); calculateTravelCost('Los Angeles'); }}
                                    className="text-sm font-bold underline"
                                >
                                    + Add Rate
                                </button>
                            </div>
                            <div className="space-y-4">
                                {rates.map(rate => (
                                    <div key={rate.id} className="p-4 border border-gray-100 rounded-xl flex justify-between items-center">
                                        <div>
                                            <p className="font-bold">{rate.location}</p>
                                            <p className="text-xs text-gray-500 uppercase">{rate.type}</p>
                                        </div>
                                        <div className="text-right">
                                            <p className="font-bold text-lg">${rate.amount}</p>
                                            <p className="text-xs text-gray-400">per day</p>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* AI Travel Guide Modal (Mocked inline for demo) */}
                        {showRateModal && (
                            <div className="fixed inset-0 z-50 bg-black/50 flex items-center justify-center p-4">
                                <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6">
                                    <div className="flex justify-between items-center mb-6">
                                        <h3 className="text-xl font-bold flex items-center gap-2">
                                            <Globe className="w-5 h-5" /> AI Rate Guide
                                        </h3>
                                        <button onClick={() => setShowRateModal(false)}><Settings className="w-5 h-5 rotate-45" /></button>
                                    </div>

                                    <div className="space-y-6">
                                        <div>
                                            <label className="block text-xs font-bold text-gray-500 uppercase mb-1">Target Location</label>
                                            <select className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200 font-medium">
                                                <option>Los Angeles, CA</option>
                                                <option>London, UK</option>
                                                <option>Paris, FR</option>
                                            </select>
                                        </div>

                                        {travelEstimate && (
                                            <div className="bg-blue-50 p-4 rounded-xl border border-blue-100 space-y-3">
                                                <p className="text-xs font-bold text-blue-600 uppercase">Travel Cost Estimate (from NYC)</p>
                                                <div className="flex justify-between text-sm">
                                                    <span className="flex items-center gap-2 text-gray-600"><Plane className="w-4 h-4" /> Flight (Avg)</span>
                                                    <span className="font-bold">${travelEstimate.flight}</span>
                                                </div>
                                                <div className="flex justify-between text-sm">
                                                    <span className="flex items-center gap-2 text-gray-600"><Hotel className="w-4 h-4" /> Hotel (2 nights)</span>
                                                    <span className="font-bold">${travelEstimate.hotel}</span>
                                                </div>
                                                <div className="pt-3 border-t border-blue-200 flex justify-between items-center">
                                                    <span className="font-bold text-blue-900">Recommended Total</span>
                                                    <span className="text-xl font-bold text-blue-900">${travelEstimate.recommendedRate}</span>
                                                </div>
                                            </div>
                                        )}

                                        <button
                                            onClick={() => {
                                                setRates([...rates, { id: Date.now(), location: 'Los Angeles, CA', amount: travelEstimate.recommendedRate, type: 'Travel' }]);
                                                setShowRateModal(false);
                                            }}
                                            className="w-full bg-black text-white py-4 rounded-xl font-bold hover:bg-gray-900"
                                        >
                                            Add Rate Card
                                        </button>
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>
                )}
            </div>

            {/* Share Link Section */}
            <div className="mt-8 p-6 bg-gray-50 rounded-t-3xl">
                <h3 className="font-bold text-lg mb-2">Share your Booking Page link</h3>
                <p className="text-gray-500 text-sm mb-6">
                    Copy and share this link to send clients to your Booking Page.
                </p>

                <button className="w-full bg-white border border-gray-200 py-3 rounded-xl flex items-center justify-center font-medium shadow-sm active:scale-95 transition-transform">
                    <Copy className="w-5 h-5 mr-2 text-gray-600" />
                    Share Link
                </button>

                <div className="text-center mt-6">
                    <button className="text-primary text-sm font-medium flex items-center justify-center mx-auto">
                        <div className="w-4 h-4 rounded-full bg-primary text-white flex items-center justify-center text-[10px] mr-2">i</div>
                        How it works
                    </button>
                </div>
            </div>
        </div>
    );
}
