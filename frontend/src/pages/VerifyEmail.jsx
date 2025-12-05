import React, { useEffect, useState } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { CheckCircle, XCircle, Loader2 } from 'lucide-react';

export default function VerifyEmail() {
    const [searchParams] = useSearchParams();
    const navigate = useNavigate();
    const token = searchParams.get('token');
    const [status, setStatus] = useState('verifying'); // verifying, success, error
    const [message, setMessage] = useState('Verifying your email...');

    useEffect(() => {
        if (!token) {
            setStatus('error');
            setMessage('Invalid verification link.');
            return;
        }

        const verify = async () => {
            try {
                const response = await fetch(`/api/v1/auth/verify-email?token=${token}`);
                const data = await response.json();

                if (response.ok) {
                    setStatus('success');
                    setMessage(data.message);
                } else {
                    setStatus('error');
                    setMessage(data.error || 'Verification failed.');
                }
            } catch (err) {
                setStatus('error');
                setMessage('An error occurred during verification.');
            }
        };

        verify();
    }, [token]);

    return (
        <div className="min-h-screen bg-white flex flex-col items-center justify-center p-6 text-center relative overflow-hidden">
            <div className="absolute top-0 left-0 w-full h-64 bg-gradient-to-b from-gray-50 to-transparent -z-10" />

            <div className="max-w-md w-full bg-white rounded-3xl p-8 shadow-xl border border-gray-100 animate-in fade-in zoom-in duration-500">

                {status === 'verifying' && (
                    <>
                        <div className="w-20 h-20 bg-gray-100 rounded-full flex items-center justify-center mb-6 mx-auto">
                            <Loader2 className="w-10 h-10 text-gray-500 animate-spin" />
                        </div>
                        <h1 className="text-2xl font-bold mb-2">Verifying Email</h1>
                        <p className="text-gray-500">{message}</p>
                    </>
                )}

                {status === 'success' && (
                    <>
                        <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mb-6 mx-auto">
                            <CheckCircle className="w-10 h-10 text-green-600" />
                        </div>
                        <h1 className="text-2xl font-bold mb-2">Email Verified!</h1>
                        <p className="text-gray-500 mb-8">{message}</p>
                        <button
                            onClick={() => navigate('/')}
                            className="w-full bg-black text-white px-8 py-4 rounded-xl font-bold hover:bg-gray-900 transition-all"
                        >
                            Return to Home
                        </button>
                    </>
                )}

                {status === 'error' && (
                    <>
                        <div className="w-20 h-20 bg-red-100 rounded-full flex items-center justify-center mb-6 mx-auto">
                            <XCircle className="w-10 h-10 text-red-600" />
                        </div>
                        <h1 className="text-2xl font-bold mb-2">Verification Failed</h1>
                        <p className="text-gray-500 mb-8">{message}</p>
                        <button
                            onClick={() => navigate('/request-account')}
                            className="w-full bg-gray-100 text-black px-8 py-4 rounded-xl font-bold hover:bg-gray-200 transition-all"
                        >
                            Request Account Again
                        </button>
                    </>
                )}
            </div>
        </div>
    );
}
