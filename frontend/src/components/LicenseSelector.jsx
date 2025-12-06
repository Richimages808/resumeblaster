import React, { useState, useEffect } from 'react';
import { Shield, ChevronDown, Check } from 'lucide-react';
import api from '../services/api';

export default function LicenseSelector({ onChange }) {
    const [options, setOptions] = useState(null);
    const [selections, setSelections] = useState({
        duration: '',
        territory: '',
        media: []
    });
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchOptions = async () => {
            try {
                const response = await api.get('/bookings/license/options');
                setOptions(response.data);
                // Set defaults
                if (response.data) {
                    setSelections({
                        duration: response.data.duration[0],
                        territory: response.data.territory[0],
                        media: [response.data.media[0]]
                    });
                }
            } catch (error) {
                console.error("Failed to fetch license options", error);
            } finally {
                setLoading(false);
            }
        };

        fetchOptions();
    }, []);

    useEffect(() => {
        onChange(selections);
    }, [selections, onChange]);

    const toggleMedia = (mediaItem) => {
        setSelections(prev => {
            const newMedia = prev.media.includes(mediaItem)
                ? prev.media.filter(m => m !== mediaItem)
                : [...prev.media, mediaItem];
            return { ...prev, media: newMedia };
        });
    };

    if (loading) return <div className="p-4 text-center text-gray-500">Loading license options...</div>;
    if (!options) return null;

    return (
        <div className="bg-gray-50 p-6 rounded-2xl border border-gray-100 space-y-6">
            <div className="flex items-center gap-2 mb-4">
                <Shield className="w-5 h-5 text-blue-600" />
                <h3 className="font-bold text-lg">Usage Rights & Licensing</h3>
            </div>

            {/* Duration */}
            <div>
                <label className="block text-xs font-bold text-gray-500 uppercase mb-2">Duration</label>
                <div className="grid grid-cols-2 gap-2">
                    {options.duration.map(opt => (
                        <button
                            key={opt}
                            onClick={() => setSelections({ ...selections, duration: opt })}
                            className={`p-3 rounded-xl text-sm font-medium border transition-all ${selections.duration === opt
                                    ? 'bg-blue-600 text-white border-blue-600 shadow-md'
                                    : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300'
                                }`}
                        >
                            {opt}
                        </button>
                    ))}
                </div>
            </div>

            {/* Territory */}
            <div>
                <label className="block text-xs font-bold text-gray-500 uppercase mb-2">Territory</label>
                <select
                    value={selections.territory}
                    onChange={(e) => setSelections({ ...selections, territory: e.target.value })}
                    className="w-full p-3 bg-white border border-gray-200 rounded-xl font-medium focus:outline-none focus:border-blue-500"
                >
                    {options.territory.map(opt => (
                        <option key={opt} value={opt}>{opt}</option>
                    ))}
                </select>
            </div>

            {/* Media */}
            <div>
                <label className="block text-xs font-bold text-gray-500 uppercase mb-2">Media Channels</label>
                <div className="space-y-2">
                    {options.media.map(opt => (
                        <button
                            key={opt}
                            onClick={() => toggleMedia(opt)}
                            className={`w-full p-3 rounded-xl text-sm font-medium border flex items-center justify-between transition-all ${selections.media.includes(opt)
                                    ? 'bg-blue-50 text-blue-700 border-blue-200'
                                    : 'bg-white text-gray-700 border-gray-200 hover:border-gray-300'
                                }`}
                        >
                            <span>{opt}</span>
                            {selections.media.includes(opt) && <Check className="w-4 h-4" />}
                        </button>
                    ))}
                </div>
            </div>
        </div>
    );
}
