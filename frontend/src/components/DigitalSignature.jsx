import React, { useState, useEffect } from 'react';
import { FileText, Check, AlertCircle } from 'lucide-react';
import api from '../services/api';

export default function DigitalSignature({ bookingData, onSign }) {
    const [agreementText, setAgreementText] = useState('');
    const [scrolledToBottom, setScrolledToBottom] = useState(false);
    const [agreed, setAgreed] = useState(false);
    const [signatureText, setSignatureText] = useState('');
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        // In a real app, we'd fetch the generated text from the backend
        // For now, we'll construct a preview based on the booking data
        const generatePreview = () => {
            const rights = bookingData.usage_rights || {};
            const media = rights.media ? rights.media.join(", ") : "N/A";

            return `LICENSE AGREEMENT PREVIEW

Date: ${new Date().toLocaleDateString()}

1. GRANT OF RIGHTS
Talent grants Client the following usage rights:
   Duration: ${rights.duration || 'N/A'}
   Territory: ${rights.territory || 'N/A'}
   Media: ${media}

2. TERMS
Subject to full payment of fees.

3. DIGITAL SIGNATURE
By signing this document, you acknowledge that you have read and agree to the terms above.
This electronic signature is legally binding.
`;
        };

        setAgreementText(generatePreview());
        setLoading(false);
    }, [bookingData]);

    const handleScroll = (e) => {
        const { scrollTop, scrollHeight, clientHeight } = e.target;
        if (scrollHeight - scrollTop <= clientHeight + 50) { // 50px buffer
            setScrolledToBottom(true);
        }
    };

    const handleSign = () => {
        if (!agreed || !signatureText) return;

        onSign({
            client_signature_text: signatureText,
            client_signed_at: new Date().toISOString(),
            client_ip_address: '127.0.0.1', // In real app, backend captures this
            agreement_version: '1.0'
        });
    };

    if (loading) return <div>Loading agreement...</div>;

    return (
        <div className="space-y-6">
            <div className="bg-blue-50 p-4 rounded-xl flex items-start gap-3">
                <AlertCircle className="w-5 h-5 text-blue-600 mt-0.5" />
                <div>
                    <h4 className="font-bold text-blue-900 text-sm">Review Agreement</h4>
                    <p className="text-blue-700 text-xs mt-1">
                        Please read the license agreement carefully. You must scroll to the bottom to sign.
                    </p>
                </div>
            </div>

            <div
                className="bg-gray-50 border border-gray-200 rounded-xl p-4 h-64 overflow-y-auto font-mono text-xs leading-relaxed"
                onScroll={handleScroll}
            >
                <pre className="whitespace-pre-wrap">{agreementText}</pre>
                <div className="h-8" /> {/* Spacer to ensure scroll triggers */}
            </div>

            <div className="space-y-4 pt-4 border-t border-gray-100">
                <label className={`flex items-center gap-3 p-3 rounded-xl border transition-all cursor-pointer ${agreed ? 'bg-green-50 border-green-200' : 'hover:bg-gray-50 border-gray-200'
                    }`}>
                    <div className={`w-5 h-5 rounded border flex items-center justify-center transition-colors ${agreed ? 'bg-green-500 border-green-500 text-white' : 'border-gray-300 bg-white'
                        }`}>
                        {agreed && <Check className="w-3.5 h-3.5" />}
                    </div>
                    <input
                        type="checkbox"
                        className="hidden"
                        checked={agreed}
                        onChange={(e) => setAgreed(e.target.checked)}
                        disabled={!scrolledToBottom}
                    />
                    <span className={`text-sm font-medium ${!scrolledToBottom ? 'text-gray-400' : 'text-gray-700'}`}>
                        I agree to the terms and conditions above
                    </span>
                </label>

                <div>
                    <label className="block text-xs font-bold text-gray-500 uppercase mb-1">
                        Type Full Name to Sign
                    </label>
                    <input
                        type="text"
                        value={signatureText}
                        onChange={(e) => setSignatureText(e.target.value)}
                        placeholder="e.g. John Doe"
                        className="w-full p-3 bg-white border border-gray-200 rounded-xl font-medium focus:ring-2 focus:ring-black focus:border-transparent outline-none"
                    />
                    <p className="text-[10px] text-gray-400 mt-1">
                        By typing your name, you are executing a legally binding electronic signature.
                    </p>
                </div>

                <button
                    onClick={handleSign}
                    disabled={!agreed || !signatureText}
                    className="w-full bg-black text-white py-4 rounded-xl font-bold hover:bg-gray-900 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
                >
                    Sign & Confirm Booking
                </button>
            </div>
        </div>
    );
}
