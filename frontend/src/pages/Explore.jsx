import React, { useState, useMemo } from 'react';
import { Search, MapPin, Filter, Sparkles } from 'lucide-react';

export default function Explore() {
    const [searchQuery, setSearchQuery] = useState('');
    const [selectedCategory, setSelectedCategory] = useState('All');
    const [isAiSearching, setIsAiSearching] = useState(false);

    // Rich Mock Data
    const talentData = [
        {
            id: 1,
            name: "Alia Brhel",
            role: "Model",
            location: "New York, NY",
            image: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=800&q=80",
            tags: ["Editorial", "Runway", "Commercial"],
            traits: ["Redhead", "Freckles", "Blue Eyes", "Tall", "Fashion"]
        },
        {
            id: 2,
            name: "David Chen",
            role: "Photographer",
            location: "Los Angeles, CA",
            image: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=800&q=80",
            tags: ["Portrait", "Fashion", "Film"],
            traits: ["Analog", "Studio Lighting", "Outdoor", "Lifestyle"]
        },
        {
            id: 3,
            name: "Elena Rodriguez",
            role: "Stylist",
            location: "Paris, France",
            image: "https://images.unsplash.com/photo-1531123897727-8f129e1688ce?auto=format&fit=crop&w=800&q=80",
            tags: ["High Fashion", "Streetwear"],
            traits: ["Vintage", "Avant-Garde", "Minimalist", "Editorial"]
        },
        {
            id: 4,
            name: "Marcus Johnson",
            role: "Model",
            location: "London, UK",
            image: "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&w=800&q=80",
            tags: ["Fitness", "Commercial"],
            traits: ["Athletic", "Tattoos", "Beard", "Lifestyle"]
        },
        {
            id: 5,
            name: "Sarah Kim",
            role: "HMUA",
            location: "Seoul, Korea",
            image: "https://images.unsplash.com/photo-1438761681033-6461ffad8d80?auto=format&fit=crop&w=800&q=80",
            tags: ["Editorial", "Bridal"],
            traits: ["Natural", "Special FX", "Airbrush", "Fashion"]
        },
        {
            id: 6,
            name: "James Wilson",
            role: "Photographer",
            location: "Berlin, Germany",
            image: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=800&q=80",
            tags: ["Street", "Documentary"],
            traits: ["Black & White", "Candid", "Urban", "Lifestyle"]
        },
        {
            id: 7,
            name: "Nina Patel",
            role: "Model",
            location: "Mumbai, India",
            image: "https://images.unsplash.com/photo-1531746020798-e6953c6e8e04?auto=format&fit=crop&w=800&q=80",
            tags: ["Traditional", "Commercial"],
            traits: ["Long Hair", "Expressive", "Petite", "Fashion"]
        },
        {
            id: 8,
            name: "Tom Ford (Not that one)",
            role: "Stylist",
            location: "Milan, Italy",
            image: "https://images.unsplash.com/photo-1492562080023-ab3db95bfbce?auto=format&fit=crop&w=800&q=80",
            tags: ["Menswear", "Tailoring"],
            traits: ["Suits", "Luxury", "Accessories", "Editorial", "Mature"]
        }
    ];

    const categories = ['All', 'Model', 'Photographer', 'Stylist', 'Lifestyle', 'Petite', 'Plus Size', 'Mature', 'Editorial', 'Fashion'];

    const handleSearch = (e) => {
        e.preventDefault();
        setIsAiSearching(true);
        // Simulate AI search delay
        setTimeout(() => setIsAiSearching(false), 1000);
    };

    // Filter Logic
    const filteredTalent = useMemo(() => {
        return talentData.filter(talent => {
            // Enhanced Category Logic: Check role OR traits for the category
            const matchesCategory = selectedCategory === 'All' ||
                talent.role === selectedCategory ||
                talent.traits.includes(selectedCategory); // Allow filtering by trait-based categories

            const searchTerm = searchQuery.toLowerCase();
            const matchesSearch = talent.name.toLowerCase().includes(searchTerm) ||
                talent.location.toLowerCase().includes(searchTerm) ||
                talent.tags.some(tag => tag.toLowerCase().includes(searchTerm)) ||
                talent.traits.some(trait => trait.toLowerCase().includes(searchTerm));
            return matchesCategory && matchesSearch;
        });
    }, [searchQuery, selectedCategory]);

    return (
        <div className="bg-background min-h-screen pb-24 p-6">
            <div className="mb-8">
                <h1 className="text-3xl font-bold mb-2 tracking-tight">Discover Talent</h1>
                <p className="text-gray-500 text-sm">Find the perfect match for your next project.</p>
            </div>

            {/* AI Search Bar */}
            <form onSubmit={handleSearch} className="relative mb-8 group">
                <div className="absolute inset-y-0 left-4 flex items-center pointer-events-none">
                    {isAiSearching ? (
                        <Sparkles className="w-5 h-5 text-accent animate-pulse" />
                    ) : (
                        <Search className="w-5 h-5 text-gray-400 group-focus-within:text-black transition-colors" />
                    )}
                </div>
                <input
                    type="text"
                    placeholder="Try 'Redhead', 'Tattoos', or 'Vintage'..."
                    className="w-full bg-surface border-none rounded-2xl py-4 pl-12 pr-4 text-sm focus:ring-2 focus:ring-black transition-all shadow-sm group-hover:shadow-md"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                />
                <button type="button" className="absolute inset-y-0 right-4 flex items-center hover:text-black text-gray-400 transition-colors">
                    <Filter className="w-5 h-5" />
                </button>
            </form>

            {/* Categories */}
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

            {/* Results Grid */}
            <div className="grid grid-cols-2 gap-4">
                {filteredTalent.map((talent) => (
                    <div key={talent.id} className="group cursor-pointer">
                        <div className="relative aspect-[3/4] mb-3 overflow-hidden rounded-xl bg-gray-100">
                            <img
                                src={talent.image}
                                alt={talent.name}
                                className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700"
                            />
                            <div className="absolute top-2 right-2">
                                <span className="bg-black/50 backdrop-blur-md text-white text-[10px] font-bold px-2 py-1 rounded-full uppercase tracking-wider">
                                    {talent.role}
                                </span>
                            </div>
                            <div className="absolute bottom-0 left-0 right-0 p-3 bg-gradient-to-t from-black/60 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                                <div className="flex flex-wrap gap-1">
                                    {talent.traits.slice(0, 3).map(trait => (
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
                            {talent.location}
                        </div>
                    </div>
                ))}
            </div>

            {filteredTalent.length === 0 && (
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
