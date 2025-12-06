import React, { useState, useMemo, useEffect } from 'react';
import { Search, MapPin, Filter, Sparkles, Plus, Loader2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useNavigate, useSearchParams } from 'react-router-dom';
import CreateShootModal from '../components/CreateShootModal';
import BookingModal from '../components/BookingModal';
import TalentProfileModal from '../components/TalentProfileModal';

export default function Explore() {
    const { userProfile, loading } = useAuth();
    const navigate = useNavigate();
    const [searchParams] = useSearchParams();

    const [searchQuery, setSearchQuery] = useState('');
    const [selectedCategory, setSelectedCategory] = useState('All');
    const [isAiSearching, setIsAiSearching] = useState(false);
    const [isModalOpen, setIsModalOpen] = useState(false);
    const [isBookingModalOpen, setIsBookingModalOpen] = useState(false);
    const [selectedTalent, setSelectedTalent] = useState(null);
    const [selectedProfileTalent, setSelectedProfileTalent] = useState(null);

    // State for AI Results
    const [aiResults, setAiResults] = useState(null);
    const [isAiActive, setIsAiActive] = useState(false);

    useEffect(() => {
        console.log("Explore: userProfile", userProfile);
        // if (!loading && userProfile?.role === 'client' && !userProfile?.verified) {
        //     console.log("Redirecting to onboarding...");
        //     navigate('/client-onboarding');
        // }
    }, [userProfile, loading, navigate]);



    // Check for AI Search Params
    useEffect(() => {
        window.setIsBookingModalOpen = setIsBookingModalOpen;
        window.setSelectedTalent = setSelectedTalent;
    }, []);

    useEffect(() => {
        const aiSearch = searchParams.get('ai_search');
        if (aiSearch === 'true') {
            setIsAiActive(true);
            setIsAiSearching(true);

            // Fetch results from backend
            const fetchResults = async () => {
                try {
                    const query = new URLSearchParams(searchParams);
                    const response = await fetch(`/api/v1/search/talent?${query.toString()}`);
                    const data = await response.json();
                    console.log("AI Results received:", data.results);
                    setAiResults(data.results);
                } catch (error) {
                    console.error("Search failed", error);
                } finally {
                    setIsAiSearching(false);
                }
            };

            fetchResults();
        } else {
            setIsAiActive(false);
            setAiResults(null);
        }
    }, [searchParams]);

    if (loading) return <div className="min-h-screen flex items-center justify-center">Loading...</div>;

    // Rich Mock Data (Fallback)
    const talentData = [
        {
            id: 1,
            name: "Elena Rodriguez",
            role: "Model",
            location: "Los Angeles, CA",
            image: "https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?auto=format&fit=crop&w=800&q=80",
            tags: ["Commercial", "Lifestyle", "Fitness"],
            traits: ["Brunette", "Athletic", "Brown Eyes", "Latina"],
            rates: { daily: 1200 }
        },
        {
            id: 2,
            name: "Marcus Chen",
            role: "Photographer",
            location: "New York, NY",
            image: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&w=800&q=80",
            tags: ["Editorial", "Portrait", "Street"],
            traits: ["Creative", "Experienced", "Award Winning"],
            rates: { daily: 2000 }
        },
        {
            id: 3,
            name: "Sarah Johnson",
            role: "Model",
            location: "Chicago, IL",
            image: "https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&w=800&q=80",
            tags: ["Fashion", "Runway", "High Fashion"],
            traits: ["Blonde", "Tall", "Blue Eyes", "Edgy"],
            rates: { daily: 1800 }
        },
        {
            id: 4,
            name: "David Kim",
            role: "Stylist",
            location: "San Francisco, CA",
            image: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=800&q=80",
            tags: ["Wardrobe", "Prop", "Set Design"],
            traits: ["Modern", "Minimalist", "Detail Oriented"],
            rates: { daily: 1000 }
        },
        {
            id: 5,
            name: "Priya Patel",
            role: "Model",
            location: "London, UK",
            image: "https://images.unsplash.com/photo-1531123897727-8f129e1688ce?auto=format&fit=crop&w=800&q=80",
            tags: ["Commercial", "Beauty", "Hair"],
            traits: ["Dark Hair", "Elegant", "Expressive"],
            rates: { daily: 1500 }
        }
    ];

    // If AI results exist, use them. Otherwise use mock data.
    // Note: In a real app, we'd probably want to unify this. 
    // For now, let's map AI results to the display format if they exist.

    const displayData = aiResults || talentData;

    const categories = ['All', 'Model', 'Photographer', 'Stylist', 'Lifestyle', 'Petite', 'Plus Size', 'Mature', 'Editorial', 'Fashion'];

    const handleSearch = (e) => {
        e.preventDefault();
        // Standard text search logic
    };

    // Filter Logic (Only apply client-side filters if NOT using AI results, or apply on top?)
    // If AI results are active, they are already filtered by backend. 
    // We might still want to allow client-side text filtering on top.
    const filteredTalent = useMemo(() => {
        let data = displayData;
        console.log("Filtering data:", data.length, "Category:", selectedCategory, "Search:", searchQuery);

        if (!isAiActive) {
            data = data.filter(talent => {
                const matchesCategory = selectedCategory === 'All' ||
                    talent.role === selectedCategory ||
                    talent.traits?.includes(selectedCategory);

                if (!searchQuery) return matchesCategory;

                const searchTerms = searchQuery.toLowerCase().split(' ').filter(term => term.length > 0);

                const matchesSearch = searchTerms.every(term => {
                    return (
                        talent.name.toLowerCase().includes(term) ||
                        talent.role?.toLowerCase().includes(term) ||
                        talent.location?.city?.toLowerCase()?.includes(term) ||
                        talent.location?.toLowerCase?.()?.includes(term) ||
                        talent.tags?.some(tag => tag.toLowerCase().includes(term)) ||
                        talent.traits?.some(trait => trait.toLowerCase().includes(term))
                    );
                });

                if (!matchesCategory || !matchesSearch) {
                    console.log("Filtered out:", talent.name, matchesCategory, matchesSearch);
                }
                return matchesCategory && matchesSearch;
            });
        }
        console.log("Filtered result:", data.length);
        return data;
    }, [searchQuery, selectedCategory, displayData, isAiActive]);

    return (
        <div className="bg-background min-h-screen pb-24 p-6">
            <CreateShootModal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} />

            <div className="mb-8 flex justify-between items-end">
                <div>
                    <h1 className="text-3xl font-bold mb-2 tracking-tight">
                        {isAiActive ? 'AI Matched Talent' : 'Discover Talent'}
                    </h1>
                    <p className="text-gray-500 text-sm">
                        {isAiActive
                            ? `Showing results for ${searchParams.get('shoot_type')} in ${searchParams.get('location_city')}`
                            : 'Find the perfect match for your next project.'}
                    </p>
                </div>

                {!isAiActive && (
                    <button
                        onClick={() => setIsModalOpen(true)}
                        className="bg-black text-white px-4 py-2 rounded-full font-bold text-sm flex items-center hover:bg-gray-800 transition-all shadow-lg"
                    >
                        <Plus className="w-4 h-4 mr-1.5" />
                        Create Shoot
                    </button>
                )}

                {isAiActive && (
                    <button
                        onClick={() => {
                            navigate('/explore'); // Clear params
                            setIsModalOpen(true);
                        }}
                        className="bg-white text-black border border-gray-200 px-4 py-2 rounded-full font-bold text-sm flex items-center hover:bg-gray-50 transition-all"
                    >
                        <Sparkles className="w-4 h-4 mr-1.5" />
                        New Search
                    </button>
                )}
            </div>

            {/* AI Search Bar */}
            <form onSubmit={handleSearch} className="relative mb-8 group">
                <div className="absolute inset-y-0 left-4 flex items-center pointer-events-none">
                    {isAiSearching ? (
                        <Loader2 className="w-5 h-5 text-black animate-spin" />
                    ) : (
                        <Search className="w-5 h-5 text-gray-400 group-focus-within:text-black transition-colors" />
                    )}
                </div>
                <input
                    type="text"
                    placeholder="Search by name, tag, or trait..."
                    className="w-full bg-surface border-none rounded-2xl py-4 pl-12 pr-4 text-sm focus:ring-2 focus:ring-black transition-all shadow-sm group-hover:shadow-md"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                />
                <button type="button" className="absolute inset-y-0 right-4 flex items-center hover:text-black text-gray-400 transition-colors">
                    <Filter className="w-5 h-5" />
                </button>
            </form>

            {/* Categories (Hide if AI Active to reduce clutter? Or keep?) */}
            {!isAiActive && (
                <div className="flex space-x-3 overflow-x-auto pb-6 mb-2 scrollbar-hide">
                    {categories.map((cat) => (
                        <button
                            key={cat}
                            onClick={() => setSelectedCategory(cat)}
                            className={`px-6 py-2.5 rounded-full text-sm font-medium whitespace-nowrap transition-all ${selectedCategory === cat
                                ? 'bg-black text-white shadow-lg scale-105'
                                : 'bg-surface text-gray-600 hover:bg-gray-200'
                                }`}
                        >
                            {cat}
                        </button>
                    ))}
                </div>
            )}

            {/* Results Grid */}
            <div className="grid grid-cols-2 gap-4">
                {filteredTalent.map((talent) => (
                    <div
                        key={talent.user_id || talent.id}
                        className="group cursor-pointer"
                        onClick={() => setSelectedProfileTalent(talent)}
                    >
                        <div className="relative aspect-[3/4] mb-3 overflow-hidden rounded-xl bg-gray-100">
                            <img
                                src={talent.profile_image_url || talent.image}
                                alt={talent.name}
                                className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700"
                            />

                            {/* Match Score Badge */}
                            {talent.match_score && (
                                <div className="absolute top-2 left-2">
                                    <span className={`
                                        backdrop-blur-md text-white text-[10px] font-bold px-2 py-1 rounded-full uppercase tracking-wider flex items-center gap-1
                                        ${talent.match_score > 80 ? 'bg-green-500/80' : 'bg-black/50'}
                                    `}>
                                        <Sparkles className="w-3 h-3" />
                                        {talent.match_score}% Match
                                    </span>
                                </div>
                            )}

                            <div className="absolute top-2 right-2">
                                <span className="bg-black/50 backdrop-blur-md text-white text-[10px] font-bold px-2 py-1 rounded-full uppercase tracking-wider">
                                    {talent.role || (talent.categories && talent.categories[0])}
                                </span>
                            </div>

                            <div className="absolute bottom-0 left-0 right-0 p-3 bg-gradient-to-t from-black/60 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                                <div className="flex flex-wrap gap-1">
                                    {(talent.traits || talent.categories || []).slice(0, 3).map(trait => (
                                        <span key={trait} className="text-[10px] text-white bg-white/20 px-1.5 py-0.5 rounded">
                                            {trait}
                                        </span>
                                    ))}
                                </div>
                            </div>
                        </div>
                        <h3 className="font-bold text-sm truncate">{talent.name}</h3>
                        <div className="flex items-center text-xs text-gray-500 mt-1">
                            <MapPin className="w-3 h-3 mr-1" />
                            {talent.location?.city ? `${talent.location.city}, ${talent.location.state}` : talent.location}
                        </div>

                        {/* Rate Display */}
                        {isAiActive && talent.rates && (
                            <div className="mt-1 text-xs font-bold text-black">
                                ${talent.rates.daily || talent.rates.hourly}/day
                            </div>
                        )}

                        <button
                            onClick={(e) => {
                                e.stopPropagation();
                                setSelectedTalent(talent);
                                setIsBookingModalOpen(true);
                            }}
                            className="mt-2 w-full bg-black text-white py-2 rounded-lg text-xs font-bold hover:bg-gray-800 transition-colors opacity-0 group-hover:opacity-100"
                        >
                            Book Now
                        </button>
                    </div>
                ))}
            </div>

            <BookingModal
                isOpen={isBookingModalOpen}
                onClose={() => setIsBookingModalOpen(false)}
                talent={selectedTalent}
            />

            <TalentProfileModal
                isOpen={!!selectedProfileTalent}
                onClose={() => setSelectedProfileTalent(null)}
                talent={selectedProfileTalent}
                onBook={(talent) => {
                    setSelectedProfileTalent(null);
                    setSelectedTalent(talent);
                    setIsBookingModalOpen(true);
                }}
            />

            {filteredTalent.length === 0 && !isAiSearching && (
                <div className="text-center py-20">
                    <div className="bg-gray-50 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                        <Search className="w-6 h-6 text-gray-400" />
                    </div>
                    <h3 className="text-lg font-bold mb-2">No matches found</h3>
                    <p className="text-gray-500 text-sm">Try adjusting your search or filters.</p>
                </div>
            )}
        </div>
    );
}
