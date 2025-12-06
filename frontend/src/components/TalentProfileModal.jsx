import React from 'react';
import { X, MapPin, Star, Calendar, Share2, Heart } from 'lucide-react';

export default function TalentProfileModal({ isOpen, onClose, talent, onBook }) {
    if (!isOpen || !talent) return null;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-sm overflow-y-auto">
            <div className="bg-white rounded-2xl w-full max-w-4xl max-h-[90vh] overflow-hidden shadow-2xl flex flex-col md:flex-row relative">

                {/* Close Button */}
                <button
                    onClick={onClose}
                    className="absolute top-4 right-4 z-10 p-2 bg-white/50 hover:bg-white rounded-full transition-colors"
                >
                    <X className="w-6 h-6" />
                </button>

                {/* Left: Main Image & Info (Mobile/Tablet) or Sidebar (Desktop) */}
                <div className="w-full md:w-1/3 bg-gray-50 p-6 overflow-y-auto border-r border-gray-100">
                    <div className="aspect-[3/4] rounded-xl overflow-hidden mb-6 shadow-md">
                        <img
                            src={talent.profile_image_url || talent.image}
                            alt={talent.name}
                            className="w-full h-full object-cover"
                        />
                    </div>

                    <h2 className="text-2xl font-bold mb-1">{talent.name}</h2>
                    <div className="flex items-center text-gray-500 text-sm mb-4">
                        <MapPin className="w-4 h-4 mr-1" />
                        {talent.location?.city ? `${talent.location.city}, ${talent.location.state}` : talent.location}
                    </div>

                    <div className="flex flex-wrap gap-2 mb-6">
                        {(talent.traits || talent.categories || []).map(trait => (
                            <span key={trait} className="px-3 py-1 bg-white border border-gray-200 rounded-full text-xs font-medium">
                                {trait}
                            </span>
                        ))}
                    </div>

                    <div className="space-y-4 mb-8">
                        <div className="flex justify-between items-center py-2 border-b border-gray-200">
                            <span className="text-gray-500 text-sm">Role</span>
                            <span className="font-medium">{talent.role || talent.categories?.[0]}</span>
                        </div>
                        {talent.stats?.rating && (
                            <div className="flex justify-between items-center py-2 border-b border-gray-200">
                                <span className="text-gray-500 text-sm">Rating</span>
                                <span className="font-medium flex items-center">
                                    <Star className="w-4 h-4 text-yellow-400 mr-1 fill-current" />
                                    {talent.stats.rating} ({talent.stats.review_count})
                                </span>
                            </div>
                        )}
                        {talent.rates && (
                            <div className="flex justify-between items-center py-2 border-b border-gray-200">
                                <span className="text-gray-500 text-sm">Rate</span>
                                <span className="font-bold">${talent.rates.daily || talent.rates.hourly}/day</span>
                            </div>
                        )}
                    </div>

                    <div className="space-y-3">
                        <button
                            onClick={() => onBook(talent)}
                            className="w-full bg-black text-white py-3 rounded-xl font-bold hover:bg-gray-900 transition-colors"
                        >
                            Book Now
                        </button>
                        <button className="w-full bg-white border border-gray-200 text-black py-3 rounded-xl font-bold hover:bg-gray-50 transition-colors flex items-center justify-center">
                            <Share2 className="w-4 h-4 mr-2" /> Share Profile
                        </button>
                    </div>
                </div>

                {/* Right: Portfolio Grid */}
                <div className="w-full md:w-2/3 p-6 overflow-y-auto bg-white">
                    <h3 className="text-xl font-bold mb-6">Portfolio</h3>

                    {talent.portfolio && talent.portfolio.length > 0 ? (
                        <div className="columns-1 sm:columns-2 gap-4 space-y-4">
                            {talent.portfolio.map((img, index) => (
                                <div key={index} className="break-inside-avoid rounded-xl overflow-hidden group relative">
                                    <img
                                        src={img}
                                        alt={`Portfolio ${index}`}
                                        className="w-full h-auto object-cover transition-transform duration-500 group-hover:scale-105"
                                    />
                                    <div className="absolute inset-0 bg-black/0 group-hover:bg-black/10 transition-colors" />
                                </div>
                            ))}
                        </div>
                    ) : (
                        <div className="text-center py-20 bg-gray-50 rounded-xl">
                            <p className="text-gray-400">No portfolio images available.</p>
                        </div>
                    )}

                    {talent.bio && (
                        <div className="mt-8">
                            <h3 className="text-xl font-bold mb-4">About</h3>
                            <p className="text-gray-600 leading-relaxed">
                                {talent.bio}
                            </p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
