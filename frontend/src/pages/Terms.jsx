import React from 'react';
import { ChevronLeft } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export default function Terms() {
    const navigate = useNavigate();

    return (
        <div className="bg-background min-h-screen pb-20 p-6">
            <div className="mb-8 flex items-center">
                <button onClick={() => navigate(-1)} className="mr-4">
                    <ChevronLeft className="w-6 h-6" />
                </button>
                <h1 className="text-2xl font-bold">Terms of Use</h1>
            </div>

            <div className="prose prose-sm max-w-none text-gray-600 space-y-6">
                <p>Last updated: November 27, 2025</p>

                <section>
                    <h2 className="text-black font-bold text-lg mb-2">1. Acceptance of Terms</h2>
                    <p>By accessing and using this platform, you accept and agree to be bound by the terms and provision of this agreement.</p>
                </section>

                <section>
                    <h2 className="text-black font-bold text-lg mb-2">2. User Conduct</h2>
                    <p>All users are responsible for their communications and content. Professional conduct is expected at all times. Harassment or unprofessional behavior will result in immediate account suspension.</p>
                </section>

                <section>
                    <h2 className="text-black font-bold text-lg mb-2">3. Booking & Payments</h2>
                    <p>All bookings must be processed through the platform. Circumventing the platform to avoid fees is strictly prohibited and may result in a permanent ban.</p>
                </section>

                <section>
                    <h2 className="text-black font-bold text-lg mb-2">4. Content Rights</h2>
                    <p>You retain rights to the content you upload (photos, portfolios). By uploading, you grant us a license to display this content for the purpose of operating the service.</p>
                </section>

                <section>
                    <h2 className="text-black font-bold text-lg mb-2">5. Disclaimer</h2>
                    <p>The platform is provided "as is". We do not guarantee specific booking results or income levels.</p>
                </section>
            </div>
        </div>
    );
}
