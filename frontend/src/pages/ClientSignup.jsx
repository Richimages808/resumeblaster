import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { ArrowRight, Loader2, Building2, User, AlertCircle, CheckCircle2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function ClientSignup() {
    const navigate = useNavigate();
    const { login } = useAuth(); // We'll use this to auto-login after signup if possible, or just redirect
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState('');

    const [formData, setFormData] = useState({
        first_name: '',
        last_name: '',
        email: '',
        password: '',
        phone: '',
        client_type: 'business', // 'business' or 'individual'
        company_name: '',
        ein: ''
    });

    const handleSubmit = async (e) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError('');

        try {
            const response = await fetch('/api/v1/auth/signup/client', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(formData),
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to create account');
            }

            // Auto-login logic would go here, but for now let's redirect to login or onboarding
            // Assuming the backend doesn't return a token on signup, we might need to ask them to login
            // Or if we want to be smooth, we can try to login immediately with the credentials

            // For this flow, let's redirect to login with a success message or directly to onboarding if we can handle auto-login
            // Let's assume we redirect to login for security/simplicity first, or if your AuthContext supports it, login.

            // Simulating a "success" state or redirect
            navigate('/login', { state: { message: 'Account created! Please log in to continue setup.' } });

        } catch (err) {
            console.error("Signup error:", err);
            setError(err.message);
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <div className="min-h-screen bg-white flex flex-col md:flex-row">
            {/* Left Side - Visual */}
            <div className="hidden md:flex w-1/2 bg-black text-white p-12 flex-col justify-between relative overflow-hidden">
                <div className="relative z-10">
                    <div className="text-2xl font-bold tracking-tighter flex items-center gap-2 mb-12">
                        <div className="w-8 h-8 bg-white rounded-full flex items-center justify-center">
                            <span className="text-black text-xs font-bold">SC</span>
                        </div>
                        shootcast.ai
                    </div>
                    <h1 className="text-5xl font-bold leading-tight mb-6">
                        Hire top creative talent in minutes.
                    </h1>
                    <p className="text-xl text-gray-400 max-w-md">
                        Join thousands of brands and agencies using Shootcast to streamline their production workflow.
                    </p>
                </div>

                <div className="relative z-10 space-y-6">
                    <div className="flex items-center gap-4">
                        <div className="w-12 h-12 bg-white/10 rounded-full flex items-center justify-center backdrop-blur-sm">
                            <CheckCircle2 className="w-6 h-6 text-green-400" />
                        </div>
                        <div>
                            <div className="font-bold">Verified Talent</div>
                            <div className="text-sm text-gray-400">Every profile is vetted for quality.</div>
                        </div>
                    </div>
                    <div className="flex items-center gap-4">
                        <div className="w-12 h-12 bg-white/10 rounded-full flex items-center justify-center backdrop-blur-sm">
                            <CheckCircle2 className="w-6 h-6 text-green-400" />
                        </div>
                        <div>
                            <div className="font-bold">Secure Payments</div>
                            <div className="text-sm text-gray-400">Funds held in escrow until the job is done.</div>
                        </div>
                    </div>
                </div>

                {/* Background Pattern */}
                <div className="absolute top-0 right-0 w-full h-full opacity-20 bg-[url('https://images.unsplash.com/photo-1492633423870-43d1cd2775eb?w=1600&fit=crop')] bg-cover bg-center mix-blend-overlay" />
            </div>

            {/* Right Side - Form */}
            <div className="w-full md:w-1/2 p-6 md:p-12 overflow-y-auto">
                <div className="max-w-md mx-auto">
                    <div className="md:hidden mb-8">
                        <div className="text-2xl font-bold tracking-tighter flex items-center gap-2">
                            <div className="w-8 h-8 bg-black rounded-full flex items-center justify-center">
                                <span className="text-white text-xs font-bold">SC</span>
                            </div>
                            shootcast.ai
                        </div>
                    </div>

                    <h2 className="text-3xl font-bold mb-2">Create Client Account</h2>
                    <p className="text-gray-500 mb-8">Enter your details to start booking talent.</p>

                    {error && (
                        <div className="bg-red-50 text-red-600 p-4 rounded-xl mb-6 flex items-center text-sm">
                            <AlertCircle className="w-5 h-5 mr-2 flex-shrink-0" />
                            {error}
                        </div>
                    )}

                    <form onSubmit={handleSubmit} className="space-y-6">
                        {/* Client Type Selection */}
                        <div className="grid grid-cols-2 gap-4">
                            <button
                                type="button"
                                onClick={() => setFormData({ ...formData, client_type: 'business' })}
                                className={`p-4 rounded-xl border-2 text-left transition-all ${formData.client_type === 'business'
                                        ? 'border-black bg-black text-white'
                                        : 'border-gray-100 hover:border-gray-200 text-gray-600'
                                    }`}
                            >
                                <Building2 className="w-6 h-6 mb-2" />
                                <div className="font-bold text-sm">Business</div>
                            </button>
                            <button
                                type="button"
                                onClick={() => setFormData({ ...formData, client_type: 'individual' })}
                                className={`p-4 rounded-xl border-2 text-left transition-all ${formData.client_type === 'individual'
                                        ? 'border-black bg-black text-white'
                                        : 'border-gray-100 hover:border-gray-200 text-gray-600'
                                    }`}
                            >
                                <User className="w-6 h-6 mb-2" />
                                <div className="font-bold text-sm">Individual</div>
                            </button>
                        </div>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium mb-2">First Name</label>
                                <input
                                    type="text"
                                    required
                                    className="w-full p-3 bg-gray-50 rounded-lg border border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                                    value={formData.first_name}
                                    onChange={e => setFormData({ ...formData, first_name: e.target.value })}
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium mb-2">Last Name</label>
                                <input
                                    type="text"
                                    required
                                    className="w-full p-3 bg-gray-50 rounded-lg border border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                                    value={formData.last_name}
                                    onChange={e => setFormData({ ...formData, last_name: e.target.value })}
                                />
                            </div>
                        </div>

                        {formData.client_type === 'business' && (
                            <div>
                                <label className="block text-sm font-medium mb-2">Company Name</label>
                                <input
                                    type="text"
                                    required
                                    className="w-full p-3 bg-gray-50 rounded-lg border border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                                    value={formData.company_name}
                                    onChange={e => setFormData({ ...formData, company_name: e.target.value })}
                                />
                            </div>
                        )}

                        <div>
                            <label className="block text-sm font-medium mb-2">Email Address</label>
                            <input
                                type="email"
                                required
                                className="w-full p-3 bg-gray-50 rounded-lg border border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                                value={formData.email}
                                onChange={e => setFormData({ ...formData, email: e.target.value })}
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">Phone Number</label>
                            <input
                                type="tel"
                                required
                                className="w-full p-3 bg-gray-50 rounded-lg border border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                                value={formData.phone}
                                onChange={e => setFormData({ ...formData, phone: e.target.value })}
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium mb-2">Password</label>
                            <input
                                type="password"
                                required
                                minLength={8}
                                className="w-full p-3 bg-gray-50 rounded-lg border border-transparent focus:bg-white focus:border-black focus:ring-0 transition-all"
                                value={formData.password}
                                onChange={e => setFormData({ ...formData, password: e.target.value })}
                            />
                            <p className="text-xs text-gray-500 mt-2">Must be at least 8 characters with 1 uppercase, 1 lowercase, and 1 number.</p>
                        </div>

                        <button
                            type="submit"
                            disabled={isSubmitting}
                            className="w-full bg-black text-white font-bold py-4 rounded-full hover:bg-gray-900 transition-all transform hover:scale-[1.02] active:scale-[0.98] shadow-lg flex items-center justify-center"
                        >
                            {isSubmitting ? (
                                <>
                                    <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                                    Creating Account...
                                </>
                            ) : (
                                <>
                                    Create Account <ArrowRight className="w-5 h-5 ml-2" />
                                </>
                            )}
                        </button>

                        <p className="text-center text-gray-500 text-sm">
                            Already have an account? <Link to="/login" className="text-black font-bold hover:underline">Log in</Link>
                        </p>
                    </form>
                </div>
            </div>
        </div>
    );
}
