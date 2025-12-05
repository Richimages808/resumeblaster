import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Star, TrendingUp, Users, Shield, Zap, Globe, CheckCircle2, Sparkles } from 'lucide-react';

export default function Splash() {
    return (
        <div className="min-h-screen bg-white text-black font-sans selection:bg-black selection:text-white overflow-x-hidden w-full flex flex-col items-center">
            {/* Navigation */}
            <nav className="fixed top-0 left-0 w-full z-50 bg-white/90 backdrop-blur-xl border-b border-gray-100 transition-all duration-300 flex justify-center">
                <div className="w-full max-w-[1600px] px-6 h-20 flex justify-between items-center">
                    <div className="text-2xl font-bold tracking-tighter flex items-center gap-2">
                        <div className="w-9 h-9 bg-black rounded-full flex items-center justify-center">
                            <span className="text-white text-xs font-bold">SC</span>
                        </div>
                        shootcast.ai
                    </div>
                    <div className="flex items-center gap-8">
                        <div className="hidden md:flex items-center gap-8 text-lg font-medium text-gray-600">
                            <a href="#features" className="hover:text-black transition-colors">Features</a>
                            <a href="#talent" className="hover:text-black transition-colors">Talent</a>
                            <a href="#stories" className="hover:text-black transition-colors">Stories</a>
                        </div>
                        <div className="flex items-center gap-2 md:gap-4">
                            <Link to="/login" className="text-base md:text-lg font-medium text-black px-4 py-2 md:px-5 md:py-2.5 rounded-full border border-gray-200 hover:border-black hover:bg-gray-50 transition-all">
                                Log In
                            </Link>
                            <Link to="/request-account" className="bg-black text-white px-4 py-2 md:px-8 md:py-3 text-base md:text-lg font-medium rounded-full hover:bg-gray-800 transition-all transform hover:scale-105 shadow-lg flex items-center gap-2">
                                <span className="hidden md:inline">Apply Now</span>
                                <span className="md:hidden">Apply</span>
                                <ArrowRight className="w-4 h-4 md:w-5 md:h-5" />
                            </Link>
                        </div>
                    </div>
                </div>
            </nav>

            {/* Hero Section - Split Screen */}
            <header className="relative pt-32 pb-20 lg:pt-40 lg:pb-32 px-6 w-full flex justify-center">
                <div className="w-full max-w-[1600px] grid lg:grid-cols-2 gap-16 items-center">
                    {/* Left Content */}
                    <div className="text-left relative z-10">
                        <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-gray-50 border border-gray-200 mb-8 animate-in fade-in slide-in-from-bottom-4 duration-500">
                            <span className="relative flex h-2 w-2">
                                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                                <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
                            </span>
                            <span className="text-sm font-medium text-gray-600">Accepting New Talent for 2025</span>
                        </div>

                        <h1 className="text-6xl lg:text-8xl font-bold tracking-tighter mb-8 leading-[0.95] animate-in fade-in slide-in-from-bottom-8 duration-700">
                            Talent Booking, <br />
                            <span className="text-transparent bg-clip-text bg-gradient-to-r from-gray-900 via-gray-500 to-gray-900">Reimagined.</span>
                        </h1>

                        <p className="text-xl text-gray-500 mb-10 max-w-xl leading-relaxed animate-in fade-in slide-in-from-bottom-12 duration-1000">
                            The direct-to-talent platform for the modern creative industry.
                            Connect with verified models, photographers, and stylists instantly.
                        </p>

                        <div className="flex flex-col sm:flex-row gap-6 animate-in fade-in slide-in-from-bottom-16 duration-1000">
                            <Link to="/request-account" className="bg-black text-white px-10 py-5 text-xl font-bold rounded-full hover:bg-gray-800 transition-all transform hover:scale-105 shadow-xl flex items-center justify-center min-w-[200px]">
                                I'm a Client
                            </Link>
                            <Link to="/request-account" className="bg-white text-black border-2 border-gray-200 px-10 py-5 text-xl font-bold rounded-full hover:border-black transition-all flex items-center justify-center hover:bg-gray-50 min-w-[200px]">
                                Join as Talent
                            </Link>
                        </div>

                        <div className="mt-12 flex items-center gap-4 text-sm text-gray-500 animate-in fade-in slide-in-from-bottom-20 duration-1000">
                            <div className="flex -space-x-3">
                                <img className="w-12 h-12 rounded-full border-2 border-white object-cover" src="https://images.unsplash.com/photo-1500917293891-ef795e70e1f6?w=100&h=100&fit=crop" alt="" />
                                <img className="w-12 h-12 rounded-full border-2 border-white object-cover" src="https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop" alt="" />
                                <img className="w-12 h-12 rounded-full border-2 border-white object-cover" src="https://images.unsplash.com/photo-1531123897727-8f129e1688ce?w=100&h=100&fit=crop" alt="" />
                                <div className="w-12 h-12 rounded-full border-2 border-white bg-gray-100 flex items-center justify-center font-bold text-xs">+2k</div>
                            </div>
                            <p className="text-base">Trusted by 2,000+ creatives</p>
                        </div>
                    </div>

                    {/* Right Visual - Bento Grid Collage */}
                    <div className="relative hidden lg:grid grid-cols-2 gap-4 h-[700px] animate-in fade-in zoom-in duration-1000 delay-200">
                        <div className="space-y-4 pt-16">
                            <div className="bg-gray-100 rounded-3xl overflow-hidden h-72 relative group">
                                <img src="https://images.unsplash.com/photo-1500917293891-ef795e70e1f6?w=600&h=800&fit=crop&q=80" alt="High Fashion" className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-110" />
                                <div className="absolute bottom-4 left-4 bg-white/90 backdrop-blur px-4 py-2 rounded-full text-sm font-bold">High Fashion</div>
                            </div>
                            <div className="bg-gray-100 rounded-3xl overflow-hidden h-96 relative group">
                                <img src="https://images.unsplash.com/photo-1611558709796-e135a6924656?w=600&h=800&fit=crop&q=80" alt="Runway" className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-110" />
                                <div className="absolute bottom-4 left-4 bg-white/90 backdrop-blur px-4 py-2 rounded-full text-sm font-bold">Runway</div>
                            </div>
                        </div>
                        <div className="space-y-4">
                            <div className="bg-gray-100 rounded-3xl overflow-hidden h-96 relative group">
                                <img src="https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=600&h=800&fit=crop&q=80" alt="Editorial" className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-110" />
                                <div className="absolute bottom-4 left-4 bg-white/90 backdrop-blur px-4 py-2 rounded-full text-sm font-bold">Editorial</div>
                            </div>
                            <div className="bg-gray-100 rounded-3xl overflow-hidden h-72 relative group">
                                <img src="https://images.unsplash.com/photo-1483985988355-763728e1935b?w=600&h=800&fit=crop&q=80" alt="Street Style" className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-110" />
                                <div className="absolute bottom-4 left-4 bg-white/90 backdrop-blur px-4 py-2 rounded-full text-sm font-bold">Street Style</div>
                            </div>
                        </div>

                        {/* Decorative Elements */}
                        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[120%] h-[120%] bg-gradient-to-tr from-purple-200/30 via-transparent to-yellow-200/30 blur-3xl -z-10 rounded-full" />
                    </div>
                </div>
            </header>

            {/* Stats Strip */}
            <section className="bg-black text-white py-16 w-full flex justify-center">
                <div className="w-full max-w-[1600px] px-6">
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-8 divide-x divide-white/10">
                        <div className="text-center px-4">
                            <div className="text-4xl lg:text-5xl font-bold mb-2">10k+</div>
                            <div className="text-gray-400 text-sm uppercase tracking-wider">Active Talent</div>
                        </div>
                        <div className="text-center px-4">
                            <div className="text-4xl lg:text-5xl font-bold mb-2">$5M+</div>
                            <div className="text-gray-400 text-sm uppercase tracking-wider">Paid Out</div>
                        </div>
                        <div className="text-center px-4">
                            <div className="text-4xl lg:text-5xl font-bold mb-2">24h</div>
                            <div className="text-gray-400 text-sm uppercase tracking-wider">Avg. Booking Time</div>
                        </div>
                        <div className="text-center px-4">
                            <div className="text-4xl lg:text-5xl font-bold mb-2">4.9</div>
                            <div className="text-gray-400 text-sm uppercase tracking-wider">Client Rating</div>
                        </div>
                    </div>
                </div>
            </section>

            {/* Features Bento Grid */}
            <section id="features" className="py-32 px-6 bg-gray-50 w-full flex justify-center">
                <div className="w-full max-w-[1600px]">
                    <div className="text-center mb-20 max-w-3xl mx-auto">
                        <h2 className="text-4xl lg:text-5xl font-bold mb-6 tracking-tight">Everything you need to book.</h2>
                        <p className="text-xl text-gray-500">A complete ecosystem designed for the modern creative workflow.</p>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-4 grid-rows-2 gap-6 h-auto lg:h-[600px]">
                        {/* Large Block */}
                        <div className="md:col-span-2 lg:col-span-2 row-span-2 bg-white rounded-[2.5rem] p-10 shadow-sm border border-gray-100 relative overflow-hidden group">
                            <div className="relative z-10">
                                <div className="w-14 h-14 bg-black rounded-2xl flex items-center justify-center mb-6 text-white">
                                    <Globe className="w-7 h-7" />
                                </div>
                                <h3 className="text-3xl font-bold mb-4">Global Talent Pool</h3>
                                <p className="text-gray-500 text-lg leading-relaxed max-w-md">Access a curated network of professionals across 50+ cities worldwide. From New York to Tokyo, find the perfect look for your campaign.</p>
                            </div>
                            <img src="https://images.unsplash.com/photo-1469334031218-e382a71b716b?w=800&h=600&fit=crop" className="absolute right-0 bottom-0 w-2/3 h-2/3 object-cover rounded-tl-[2.5rem] opacity-90 transition-transform duration-700 group-hover:scale-105" alt="Map" />
                        </div>

                        {/* Medium Block 1 */}
                        <div className="md:col-span-1 lg:col-span-2 bg-black text-white rounded-[2.5rem] p-10 shadow-sm relative overflow-hidden group">
                            <div className="relative z-10">
                                <Shield className="w-10 h-10 mb-4 text-gray-400" />
                                <h3 className="text-2xl font-bold mb-2">Verified & Secure</h3>
                                <p className="text-gray-400">Identity verification and secure escrow payments for peace of mind.</p>
                            </div>
                            <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-gray-800 to-black rounded-bl-full opacity-50" />
                        </div>

                        {/* Small Block 1 */}
                        <div className="bg-white rounded-[2.5rem] p-8 shadow-sm border border-gray-100 flex flex-col justify-center hover:shadow-md transition-shadow">
                            <Zap className="w-10 h-10 mb-4 text-yellow-500" />
                            <h3 className="text-xl font-bold mb-2">Instant Booking</h3>
                            <p className="text-gray-500 text-sm">No emails. Book in seconds.</p>
                        </div>

                        {/* Small Block 2 */}
                        <div className="bg-white rounded-[2.5rem] p-8 shadow-sm border border-gray-100 flex flex-col justify-center hover:shadow-md transition-shadow">
                            <TrendingUp className="w-10 h-10 mb-4 text-green-500" />
                            <h3 className="text-xl font-bold mb-2">Zero Commission</h3>
                            <p className="text-gray-500 text-sm">Transparent pricing for all.</p>
                        </div>
                    </div>
                </div>
            </section>

            {/* Success Stories */}
            <section id="stories" className="py-32 px-6 bg-white w-full flex justify-center">
                <div className="w-full max-w-[1600px]">
                    <div className="flex justify-between items-end mb-16">
                        <div>
                            <h2 className="text-4xl font-bold mb-4">Success Stories</h2>
                            <p className="text-gray-500 text-lg">Real results from real creatives.</p>
                        </div>
                        <Link to="/request-account" className="hidden md:flex items-center font-bold text-lg hover:underline decoration-2 underline-offset-4">
                            Read all stories <ArrowRight className="ml-2 w-5 h-5" />
                        </Link>
                    </div>

                    <div className="grid md:grid-cols-3 gap-8">
                        {[
                            {
                                name: "Sarah Jenkins",
                                role: "Model, NYC",
                                quote: "I booked my first national campaign within 48 hours of joining. The platform is a game changer.",
                                image: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=100&h=100&fit=crop"
                            },
                            {
                                name: "David Lee",
                                role: "Photographer, LA",
                                quote: "Finally, a platform that respects creatives. The payment system is flawless and the talent is top tier.",
                                image: "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=100&h=100&fit=crop"
                            },
                            {
                                name: "Elena Rodriguez",
                                role: "Stylist, Paris",
                                quote: "I've expanded my client base internationally. The 'Global Talent' feature really works.",
                                image: "https://images.unsplash.com/photo-1531123897727-8f129e1688ce?w=100&h=100&fit=crop"
                            }
                        ].map((story, i) => (
                            <div key={i} className="group p-8 rounded-3xl bg-gray-50 hover:bg-white border border-transparent hover:border-gray-100 hover:shadow-xl transition-all duration-300">
                                <div className="flex items-center gap-4 mb-6">
                                    <img src={story.image} alt={story.name} className="w-16 h-16 rounded-full object-cover ring-4 ring-white" />
                                    <div>
                                        <div className="font-bold text-lg">{story.name}</div>
                                        <div className="text-gray-500">{story.role}</div>
                                    </div>
                                </div>
                                <div className="flex gap-1 mb-4">
                                    {[...Array(5)].map((_, i) => (
                                        <Star key={i} className="w-4 h-4 fill-black text-black" />
                                    ))}
                                </div>
                                <p className="text-xl font-medium leading-relaxed text-gray-800">"{story.quote}"</p>
                            </div>
                        ))}
                    </div>
                </div>
            </section>

            {/* CTA Section */}
            <section className="py-24 px-6 w-full flex justify-center">
                <div className="w-full max-w-[1600px] bg-black rounded-[3rem] p-12 md:p-32 text-center relative overflow-hidden">
                    <div className="absolute top-0 left-0 w-full h-full opacity-30 bg-[url('https://images.unsplash.com/photo-1492633423870-43d1cd2775eb?w=1600&fit=crop')] bg-cover bg-center mix-blend-overlay" />

                    <div className="relative z-10 max-w-3xl mx-auto">
                        <h2 className="text-5xl md:text-7xl font-bold text-white mb-8 tracking-tight">Ready to start?</h2>
                        <p className="text-xl md:text-2xl text-gray-300 mb-12">
                            Join the world's fastest growing creative network today.
                        </p>
                        <div className="flex flex-col sm:flex-row justify-center gap-6">
                            <Link to="/request-account" className="bg-white text-black px-12 py-6 text-2xl font-bold rounded-full hover:bg-gray-100 transition-all transform hover:scale-105 shadow-xl min-w-[240px]">
                                Apply Now
                            </Link>
                            <Link to="/request-account" className="bg-transparent border-2 border-white text-white px-12 py-6 text-2xl font-bold rounded-full hover:bg-white hover:text-black transition-all min-w-[240px]">
                                Join as Talent
                            </Link>
                        </div>
                    </div>
                </div>
            </section>

            {/* Footer */}
            <footer className="bg-white border-t border-gray-100 py-20 px-6 w-full flex justify-center">
                <div className="w-full max-w-[1600px] grid md:grid-cols-4 gap-12">
                    <div className="col-span-1 md:col-span-2">
                        <div className="text-2xl font-bold tracking-tighter flex items-center gap-2 mb-6">
                            <div className="w-8 h-8 bg-black rounded-full flex items-center justify-center">
                                <span className="text-white text-xs font-bold">SC</span>
                            </div>
                            shootcast.ai
                        </div>
                        <p className="text-gray-500 max-w-sm mb-8">
                            Reimagining how creative talent is booked, managed, and paid.
                            Built for the future of work.
                        </p>
                        <div className="text-sm text-gray-400">
                            © 2025 shootcast.ai Inc.
                        </div>
                    </div>

                    <div>
                        <h4 className="font-bold mb-6">Platform</h4>
                        <ul className="space-y-4 text-gray-500">
                            <li><Link to="/browse" className="hover:text-black">Browse Talent</Link></li>
                            <li><Link to="/how-it-works" className="hover:text-black">How it Works</Link></li>
                            <li><Link to="/pricing" className="hover:text-black">Pricing</Link></li>
                            <li><Link to="/trust" className="hover:text-black">Trust & Safety</Link></li>
                        </ul>
                    </div>

                    <div>
                        <h4 className="font-bold mb-6">Company</h4>
                        <ul className="space-y-4 text-gray-500">
                            <li><Link to="/about" className="hover:text-black">About Us</Link></li>
                            <li><Link to="/careers" className="hover:text-black">Careers</Link></li>
                            <li><Link to="/terms" className="hover:text-black">Terms of Service</Link></li>
                            <li><Link to="/privacy" className="hover:text-black">Privacy Policy</Link></li>
                        </ul>
                    </div>
                </div>
            </footer>
        </div>
    );
}
