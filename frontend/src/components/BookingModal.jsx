import React, { useState, useEffect } from 'react';
import { X, Calendar, MapPin, DollarSign, CheckCircle } from 'lucide-react';
import LicenseSelector from './LicenseSelector';
import DigitalSignature from './DigitalSignature';
import api from '../services/api';

export default function BookingModal({ isOpen, onClose, talent }) {
    const [step, setStep] = useState(1);
    const [bookingData, setBookingData] = useState({
        shoot_date: '',
        location: { address: '', city: '', state: '' },
        usage_rights: null,
        description: ''
    });
    const [loading, setLoading] = useState(false);
    const [success, setSuccess] = useState(false);

    if (!isOpen || !talent) return null;

    const baseRate = talent.rates?.daily || 1500; // Fallback rate

    const handleSubmit = async (signatureData) => {
        setLoading(true);
        try {
            const payload = {
                talent_ids: [talent.user_id || talent.id],
                shoot_date: bookingData.shoot_date,
                location: bookingData.location,
                usage_rights: bookingData.usage_rights,
                total_budget: baseRate, // Simplified calculation
                description: bookingData.description,
                signature: signatureData
            };

            await api.post('/bookings', payload);
            setSuccess(true);
            setTimeout(() => {
                onClose();
                setSuccess(false);
                setStep(1);
            }, 2000);
        } catch (error) {
            console.error("Booking failed", error);
            alert("Failed to create booking. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
            <div className="bg-white rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto shadow-2xl">
                {success ? (
                    <div className="p-12 text-center">
                        <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                            <CheckCircle className="w-8 h-8 text-green-600" />
                        </div>
                        <h2 className="text-2xl font-bold mb-2">Booking Request Sent!</h2>
                        <p className="text-gray-500">The talent has been notified and will respond shortly.</p>
                    </div>
                ) : (
                    <>
                        <div className="p-6 border-b border-gray-100 flex justify-between items-center sticky top-0 bg-white z-10">
                            <div>
                                <h2 className="text-xl font-bold">Book {talent.name}</h2>
                                <p className="text-sm text-gray-500">Step {step} of 3</p>
                            </div>
                            <button onClick={onClose} className="p-2 hover:bg-gray-100 rounded-full">
                                <X className="w-5 h-5" />
                            </button>
                        </div>

                        <div className="p-6 space-y-6">
                            {step === 1 ? (
                                <>
                                    {/* Shoot Details */}
                                    <div className="space-y-4">
                                        <h3 className="font-bold text-lg">Shoot Details</h3>
                                        <div className="grid grid-cols-2 gap-4">
                                            <div>
                                                <label className="block text-xs font-bold text-gray-500 uppercase mb-1">Date</label>
                                                <div className="relative">
                                                    <Calendar className="absolute left-3 top-3 w-4 h-4 text-gray-400" />
                                                    <input
                                                        type="date"
                                                        className="w-full pl-10 p-3 bg-gray-50 rounded-xl border border-gray-200"
                                                        value={bookingData.shoot_date}
                                                        onChange={(e) => setBookingData({ ...bookingData, shoot_date: e.target.value })}
                                                    />
                                                </div>
                                            </div>
                                            <div>
                                                <label className="block text-xs font-bold text-gray-500 uppercase mb-1">Location</label>
                                                <div className="relative">
                                                    <MapPin className="absolute left-3 top-3 w-4 h-4 text-gray-400" />
                                                    <input
                                                        type="text"
                                                        placeholder="City, State"
                                                        className="w-full pl-10 p-3 bg-gray-50 rounded-xl border border-gray-200"
                                                        value={bookingData.location.city}
                                                        onChange={(e) => setBookingData({
                                                            ...bookingData,
                                                            location: { ...bookingData.location, city: e.target.value, address: 'TBD', state: 'NY' } // Simplified
                                                        })}
                                                    />
                                                </div>
                                            </div>
                                        </div>
                                        <div>
                                            <label className="block text-xs font-bold text-gray-500 uppercase mb-1">Description</label>
                                            <textarea
                                                className="w-full p-3 bg-gray-50 rounded-xl border border-gray-200 h-24"
                                                placeholder="Describe the shoot..."
                                                value={bookingData.description}
                                                onChange={(e) => setBookingData({ ...bookingData, description: e.target.value })}
                                            />
                                        </div>
                                    </div>

                                    <button
                                        onClick={() => setStep(2)}
                                        disabled={!bookingData.shoot_date || !bookingData.location.city}
                                        className="w-full bg-black text-white py-4 rounded-xl font-bold hover:bg-gray-900 disabled:opacity-50"
                                    >
                                        Next: Usage Rights
                                    </button>
                                </>
                            ) : step === 2 ? (
                                <>
                                    {/* Usage Rights */}
                                    <LicenseSelector
                                        onChange={(rights) => setBookingData({ ...bookingData, usage_rights: rights })}
                                    />

                                    <div className="bg-gray-50 p-4 rounded-xl space-y-2">
                                        <div className="flex justify-between text-sm">
                                            <span className="text-gray-600">Talent Rate</span>
                                            <span className="font-bold">${baseRate}</span>
                                        </div>
                                        <div className="flex justify-between text-sm">
                                            <span className="text-gray-600">Service Fee</span>
                                            <span className="font-bold">${baseRate * 0.15}</span>
                                        </div>
                                        <div className="pt-2 border-t border-gray-200 flex justify-between items-center">
                                            <span className="font-bold text-lg">Total</span>
                                            <span className="font-bold text-xl">${baseRate * 1.15}</span>
                                        </div>
                                    </div>

                                    <div className="flex gap-3">
                                        <button
                                            onClick={() => setStep(1)}
                                            className="flex-1 bg-white border border-gray-200 text-black py-4 rounded-xl font-bold hover:bg-gray-50"
                                        >
                                            Back
                                        </button>
                                        <button
                                            onClick={() => setStep(3)}
                                            className="flex-1 bg-black text-white py-4 rounded-xl font-bold hover:bg-gray-900 disabled:opacity-50 flex justify-center items-center"
                                        >
                                            Next: Review & Sign
                                        </button>
                                    </div>
                                </>
                            ) : (
                                <>
                                    {/* Digital Signature */}
                                    <DigitalSignature
                                        bookingData={bookingData}
                                        onSign={(signature) => {
                                            setBookingData({ ...bookingData, signature });
                                            // We need to trigger submit here, but state update is async.
                                            // Better to pass a callback that includes the signature
                                            handleSubmit(signature);
                                        }}
                                    />

                                    <div className="mt-4">
                                        <button
                                            onClick={() => setStep(2)}
                                            className="w-full text-gray-500 text-sm font-medium hover:text-black"
                                        >
                                            Back to Usage Rights
                                        </button>
                                    </div>
                                </>
                            )}
                        </div>
                    </>
                )}
            </div>
        </div>
    );
}
