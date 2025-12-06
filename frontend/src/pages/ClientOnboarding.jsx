import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Shield, CheckCircle, ArrowRight, Loader2, Lock } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function ClientOnboarding() {
    const navigate = useNavigate();
    const { user } = useAuth();
    const [isLoading, setIsLoading] = useState(false);
    const [verificationStatus, setVerificationStatus] = useState('pending'); // pending, in_progress, verified

    const handleStartVerification = async () => {
        setIsLoading(true);
        try {
            // Call backend to initiate Stripe Verification
            const response = await fetch('/api/v1/clients/verification/initiate', {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${await user.getIdToken()}`,
                    'Content-Type': 'application/json'
                }
            });

            const data = await response.json();

            if (data.url) {
                // Redirect to Stripe Identity flow
                window.location.href = data.url;
            } else {
                // Handle manual or other flow
                console.log("Verification initiated:", data);
            }
        } catch (error) {
            console.error("Verification error:", error);
            alert("Failed to start verification. Please try again.");
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-white">
            {/* Header */}
            <header className="border-b border-gray-100 bg-white/80 backdrop-blur-xl sticky top-0 z-50">
                <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
                    <div className="text-2xl font-bold tracking-tighter flex items-center gap-2">
                        <div className="w-9 h-9 bg-black rounded-full flex items-center justify-center">
                            <span className="text-white text-xs font-bold">SC</span>
                        </div>
                        shootcast.ai
                    </div>
                    <div className="text-sm font-medium text-gray-500">
                        Client Onboarding
                    </div>
                </div>
            </header>

            <main className="max-w-4xl mx-auto px-6 py-12">
                <div className="text-center mb-16">
                    <h1 className="text-4xl font-bold mb-4">Welcome to Shootcast!</h1>
                    <p className="text-xl text-gray-500">Let's get you set up to book talent safely and securely.</p>
                </div>

                {/* Steps */}
                <div className="grid md:grid-cols-3 gap-8 mb-16 relative">
                    {/* Connecting Line */}
                    <div className="hidden md:block absolute top-8 left-1/6 right-1/6 h-0.5 bg-gray-100 -z-10" />

                    {/* Step 1 */}
                    <div className="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm flex flex-col items-center text-center">
                        <div className="w-16 h-16 bg-black text-white rounded-full flex items-center justify-center text-2xl font-bold mb-4 shadow-lg">1</div>
                        <h3 className="font-bold text-lg mb-2">Create a Shoot</h3>
                        <p className="text-gray-500 text-sm">Define your project details, location, and requirements.</p>
                    </div>

                    {/* Step 2 */}
                    <div className="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm flex flex-col items-center text-center">
                        <div className="w-16 h-16 bg-black text-white rounded-full flex items-center justify-center text-2xl font-bold mb-4 shadow-lg">2</div>
                        <h3 className="font-bold text-lg mb-2">Browse Talent</h3>
                        <p className="text-gray-500 text-sm">Use AI to find the perfect match for your specific needs.</p>
                    </div>

                    {/* Step 3 */}
                    <div className="bg-white p-6 rounded-2xl border border-green-100 shadow-sm flex flex-col items-center text-center relative overflow-hidden">
                        <div className="absolute top-0 right-0 bg-green-500 text-white text-xs font-bold px-3 py-1 rounded-bl-xl">REQUIRED</div>
                        <div className="w-16 h-16 bg-green-500 text-white rounded-full flex items-center justify-center mb-4 shadow-lg">
                            <Shield className="w-8 h-8" />
                        </div>
                        <h3 className="font-bold text-lg mb-2">Verify Identity</h3>
                        <p className="text-gray-500 text-sm">Complete a quick ID check to ensure platform safety.</p>
                    </div>
                </div>

                {/* Verification Gate */}
                <div className="bg-gray-50 rounded-3xl p-8 md:p-12 text-center max-w-2xl mx-auto border border-gray-200">
                    <div className="w-16 h-16 bg-white rounded-full flex items-center justify-center mx-auto mb-6 shadow-sm">
                        <Lock className="w-8 h-8 text-gray-400" />
                    </div>
                    <h2 className="text-2xl font-bold mb-4">Verification Required</h2>
                    <p className="text-gray-600 mb-8 leading-relaxed">
                        To ensure the safety of our talent and maintain a professional community, we require all clients to verify their identity via Stripe before browsing or booking.
                    </p>

                    <button
                        onClick={handleStartVerification}
                        disabled={isLoading}
                        className="bg-black text-white px-8 py-4 rounded-full font-bold text-lg hover:bg-gray-900 transition-all transform hover:scale-105 shadow-xl flex items-center justify-center mx-auto min-w-[240px]"
                    >
                        {isLoading ? (
                            <>
                                <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                                Starting...
                            </>
                        ) : (
                            <>
                                Verify Identity <ArrowRight className="w-5 h-5 ml-2" />
                            </>
                        )}
                    </button>

                    <p className="mt-6 text-xs text-gray-400 flex items-center justify-center gap-2">
                        <Shield className="w-3 h-3" />
                        Secure identity verification powered by Stripe
                    </p>
                </div>
            </main>
        </div>
    );
}
