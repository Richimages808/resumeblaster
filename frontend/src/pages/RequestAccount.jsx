import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
    Upload, CheckCircle, AlertCircle, ChevronLeft, X, Play,
    Image as ImageIcon, Loader2, Camera, Palette, Scissors,
    Shirt, Clapperboard, Monitor, User, Briefcase, FileText, Sparkles
} from 'lucide-react';
import imageCompression from 'browser-image-compression';
import { db, storage } from '../services/firebase';
import { collection, addDoc, serverTimestamp } from 'firebase/firestore';
import { ref, uploadBytes, getDownloadURL } from 'firebase/storage';

// Import sample images
import lifestyleSample from '../assets/samples/lifestyle1.png';
import swimwearSample from '../assets/samples/swimwear.png';
import portraitSample from '../assets/samples/portrait.png';
import fashionSample from '../assets/samples/creative.png';

const ROLES = [
    { id: 'Model', label: 'Model', icon: User },
    { id: 'Photographer', label: 'Photographer', icon: Camera },
    { id: 'Makeup Artist', label: 'Makeup Artist', icon: Palette },
    { id: 'Hair Stylist', label: 'Hair Stylist', icon: Scissors },
    { id: 'Clothing Stylist', label: 'Clothing Stylist', icon: Shirt },
    { id: 'Grip', label: 'Grip', icon: Clapperboard },
    { id: 'Digitec', label: 'Digitec', icon: Monitor },
    { id: 'Assistant', label: 'Assistant', icon: Briefcase },
];

export default function RequestAccount() {
    const navigate = useNavigate();
    const [step, setStep] = useState('roles'); // roles, form, success
    const [isCompressing, setIsCompressing] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [showPolicyModal, setShowPolicyModal] = useState(false);
    const [acceptedPolicy, setAcceptedPolicy] = useState(false);

    const [formData, setFormData] = useState({
        name: '',
        email: '',
        roles: [],
        instagram: '',
        website: '',
        about: ''
    });

    const [portfolio, setPortfolio] = useState({
        // Model specific
        lifestyle: null,
        portrait: null,
        fashion: null,
        swimwear: null,
        video: null,
        // Generic
        sample1: null,
        sample2: null,
        sample3: null,
        sample4: null
    });

    const [previews, setPreviews] = useState({
        lifestyle: null,
        portrait: null,
        fashion: null,
        swimwear: null,
        video: null,
        sample1: null,
        sample2: null,
        sample3: null,
        sample4: null
    });

    const [error, setError] = useState('');

    // Cleanup object URLs
    useEffect(() => {
        return () => {
            Object.values(previews).forEach(url => {
                if (url) URL.revokeObjectURL(url);
            });
        };
    }, []);

    const isModel = formData.roles.includes('Model');

    const toggleRole = (roleId) => {
        setFormData(prev => {
            const newRoles = prev.roles.includes(roleId)
                ? prev.roles.filter(r => r !== roleId)
                : [...prev.roles, roleId];
            return { ...prev, roles: newRoles };
        });
        setError('');
    };

    const generateVideoThumbnail = (file) => {
        return new Promise((resolve) => {
            const video = document.createElement('video');
            video.preload = 'metadata';
            video.onloadedmetadata = () => {
                video.currentTime = 0.1;
            };
            video.onseeked = () => {
                const canvas = document.createElement('canvas');
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
                resolve(canvas.toDataURL('image/jpeg'));
                video.remove();
            };
            video.onerror = () => resolve(null);
            video.src = URL.createObjectURL(file);
        });
    };

    const handleFileChange = async (key, e) => {
        const file = e.target.files[0];
        if (!file) return;

        if (key === 'video') {
            if (file.size > 50 * 1024 * 1024) {
                setError(`Video ${file.name} is too large (Max 50MB)`);
                return;
            }
            setPortfolio(prev => ({ ...prev, [key]: file }));
            const thumb = await generateVideoThumbnail(file);
            setPreviews(prev => ({ ...prev, [key]: thumb }));
            return;
        }

        if (file.type.startsWith('image/')) {
            setIsCompressing(true);
            setError('');
            try {
                const options = {
                    maxSizeMB: 1,
                    maxWidthOrHeight: 1920,
                    useWebWorker: true
                };
                const compressedFile = await imageCompression(file, options);
                setPortfolio(prev => ({ ...prev, [key]: compressedFile }));
                const previewUrl = URL.createObjectURL(compressedFile);
                setPreviews(prev => ({ ...prev, [key]: previewUrl }));
            } catch (err) {
                console.error("Compression error:", err);
                setError('Failed to process image.');
            } finally {
                setIsCompressing(false);
            }
        } else {
            setPortfolio(prev => ({ ...prev, [key]: file }));
        }
    };

    const removeFile = (key) => {
        setPortfolio(prev => ({ ...prev, [key]: null }));
        if (previews[key]) {
            URL.revokeObjectURL(previews[key]);
            setPreviews(prev => ({ ...prev, [key]: null }));
        }
    };

    const handleSubmit = async (e) => {
        e.preventDefault();

        // Validation logic
        let requiredFields = [];
        if (isModel) {
            requiredFields = ['lifestyle', 'portrait', 'fashion', 'swimwear', 'video'];
        } else {
            requiredFields = ['sample1', 'sample2', 'sample3', 'sample4'];
        }

        const missing = requiredFields.filter(field => !portfolio[field]);

        if (missing.length > 0) {
            setError(`Please upload all required ${isModel ? 'portfolio' : 'work'} samples.`);
            return;
        }

        if (!acceptedPolicy) {
            setError('You must review and accept the Terms & Policy to continue.');
            return;
        }

        setIsSubmitting(true);
        setError('');

        try {
            // 1. Upload Files
            const portfolioUrls = {};
            const uploadPromises = Object.entries(portfolio).map(async ([key, file]) => {
                if (!file) return;

                const fileRef = ref(storage, `requests/${Date.now()}_${key}_${file.name}`);
                await uploadBytes(fileRef, file);
                const url = await getDownloadURL(fileRef);
                portfolioUrls[key] = url;
            });

            await Promise.all(uploadPromises);

            // 2. Submit to Backend API
            const response = await fetch('/api/v1/auth/request-account', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    ...formData,
                    portfolio: portfolioUrls
                }),
            });

            if (!response.ok) {
                const text = await response.text();
                try {
                    const errorData = JSON.parse(text);
                    throw new Error(errorData.error || 'Failed to submit request');
                } catch (e) {
                    console.error('Raw error response:', text);
                    throw new Error(`Server error (${response.status}): ${text.substring(0, 100)}...`);
                }
            }

            const responseData = await response.json();

            // Check for debug token (Development Mode)
            if (responseData.debug_token) {
                console.log("------------------------------------------------");
                console.log("🔧 DEVELOPMENT MODE - EMAIL VERIFICATION");
                console.log("Token:", responseData.debug_token);
                console.log("Link:", `${window.location.origin}/verify-email?token=${responseData.debug_token}`);
                console.log("------------------------------------------------");
                alert(`DEV MODE: Email Verification Link logged to console.\nToken: ${responseData.debug_token}`);
            }

            setStep('success');
        } catch (err) {
            console.error("Submission error:", err);
            const errorMessage = err.message || 'Unknown error occurred';
            setError(`Failed to submit: ${errorMessage}`);
            alert(`Submission Error: ${errorMessage}`);
        } finally {
            setIsSubmitting(false);
        }
    };

    const UploadCard = ({ label, fieldKey, accept = "image/*", icon: Icon, description, sampleImage, isVideo = false }) => {
        const hasFile = !!portfolio[fieldKey];
        const previewUrl = previews[fieldKey];

        return (
            <div className={`relative group rounded-2xl overflow-hidden border-2 transition-all duration-300 ${hasFile ? 'border-black' : 'border-gray-200 hover:border-black bg-gray-50'
                } ${isVideo ? 'col-span-full aspect-video md:aspect-[21/9]' : 'aspect-[4/5]'}`}>

                <div className="absolute inset-0 z-0">
                    {previewUrl ? (
                        <img src={previewUrl} alt="Preview" className="w-full h-full object-cover" />
                    ) : (
                        sampleImage && (
                            <img src={sampleImage} alt="Sample" className="w-full h-full object-cover opacity-40 group-hover:opacity-20 transition-opacity" />
                        )
                    )}
                    <div className={`absolute inset-0 bg-gradient-to-t ${hasFile ? 'from-black/80 via-black/20 to-transparent' : 'from-black/60 to-transparent'}`} />
                </div>

                <div className="absolute inset-0 z-10 flex flex-col items-center justify-center p-4 text-center">
                    {hasFile ? (
                        <div className="flex flex-col items-center w-full h-full justify-end pb-6 animate-in fade-in zoom-in duration-300">
                            <div className="w-10 h-10 bg-green-500 rounded-full flex items-center justify-center mb-2 shadow-lg">
                                <CheckCircle className="w-6 h-6 text-white" />
                            </div>
                            <p className="text-sm font-semibold text-white truncate w-full px-4 mb-3 drop-shadow-md">
                                {portfolio[fieldKey].name}
                            </p>
                            <button
                                type="button"
                                onClick={(e) => { e.preventDefault(); removeFile(fieldKey); }}
                                className="text-xs bg-white/90 hover:bg-white text-red-600 px-4 py-2 rounded-full font-bold shadow-lg transition-all transform hover:scale-105"
                            >
                                Remove & Replace
                            </button>
                        </div>
                    ) : (
                        <>
                            <div className={`w-12 h-12 rounded-full flex items-center justify-center mb-3 shadow-sm backdrop-blur-sm ${isVideo ? 'bg-white/20 text-white' : 'bg-white text-gray-900'}`}>
                                <Icon className="w-6 h-6" />
                            </div>
                            <h3 className={`font-bold mb-1 ${isVideo || sampleImage ? 'text-white' : 'text-gray-900'}`}>{label}</h3>
                            <p className={`text-xs max-w-[200px] ${isVideo || sampleImage ? 'text-gray-200' : 'text-gray-500'}`}>{description}</p>

                            <input
                                type="file"
                                accept={accept}
                                onChange={(e) => handleFileChange(fieldKey, e)}
                                className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                                disabled={isCompressing || isSubmitting}
                            />
                        </>
                    )}
                </div>
            </div>
        );
    };

    // --- RENDER STEPS ---

    if (step === 'success') {
        return (
            <div className="min-h-screen bg-white flex flex-col items-center justify-center p-6 text-center relative overflow-hidden">
                {/* Background Decoration */}
                <div className="absolute top-0 left-0 w-full h-64 bg-gradient-to-b from-gray-50 to-transparent -z-10" />

                <div className="max-w-md w-full bg-white rounded-3xl p-8 shadow-xl border border-gray-100 animate-in fade-in zoom-in duration-500">
                    <div className="w-20 h-20 bg-green-500 rounded-full flex items-center justify-center mb-6 mx-auto shadow-lg">
                        <CheckCircle className="w-10 h-10 text-white" />
                    </div>

                    <h1 className="text-3xl font-bold mb-4 tracking-tight">Application Received!</h1>

                    <div className="space-y-4 text-gray-600 mb-8">
                        <p className="text-lg">
                            Thanks for applying, <span className="font-bold text-black">{formData.name}</span>!
                        </p>
                        <p className="leading-relaxed">
                            We will review your request shortly and get back to you through email. Expect to hear back within the next 7 days.
                        </p>
                        <div className="bg-blue-50 p-4 rounded-xl border border-blue-100 text-sm font-medium text-blue-800">
                            <strong>Next Step:</strong> Please check your email to verify your account. We cannot review your application until your email is verified.
                        </div>
                    </div>

                    <button
                        onClick={() => navigate('/')}
                        className="w-full bg-black text-white px-8 py-4 rounded-xl font-bold hover:bg-gray-900 transition-all transform hover:scale-[1.02] active:scale-[0.98] shadow-lg"
                    >
                        Return to Home
                    </button>
                </div>

                <p className="mt-8 text-xs text-gray-400 uppercase tracking-widest">Virtual Agency</p>
            </div>
        );
    }

    if (step === 'roles') {
        return (
            <div className="min-h-screen bg-white">
                <div className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-100 px-6 py-4 flex items-center justify-between">
                    <div className="flex items-center">
                        <button onClick={() => navigate(-1)} className="p-2 -ml-2 hover:bg-gray-100 rounded-full transition-colors">
                            <ChevronLeft className="w-6 h-6" />
                        </button>
                        <span className="ml-2 font-semibold">Back</span>
                    </div>
                    <h1 className="text-lg font-bold">Select Your Role</h1>
                    <div className="w-20" />
                </div>

                <div className="max-w-4xl mx-auto p-6 pb-24">
                    <div className="text-center mb-10">
                        <h2 className="text-3xl font-bold mb-3">What do you do?</h2>
                        <p className="text-gray-500">Select all that apply to your expertise.</p>
                    </div>

                    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                        {ROLES.map((role) => {
                            const Icon = role.icon;
                            const isSelected = formData.roles.includes(role.id);
                            return (
                                <button
                                    key={role.id}
                                    onClick={() => toggleRole(role.id)}
                                    className={`p-6 rounded-2xl border-2 text-left transition-all duration-200 flex flex-col items-center justify-center gap-4 aspect-square ${isSelected
                                        ? 'border-black bg-black text-white shadow-lg scale-[1.02]'
                                        : 'border-gray-100 hover:border-gray-300 bg-gray-50 text-gray-900 hover:bg-gray-100'
                                        }`}
                                >
                                    <Icon className={`w-8 h-8 ${isSelected ? 'text-white' : 'text-gray-900'}`} />
                                    <span className="font-bold text-sm md:text-base">{role.label}</span>
                                    {isSelected && <CheckCircle className="w-5 h-5 text-green-400 absolute top-4 right-4" />}
                                </button>
                            );
                        })}
                    </div>

                    <div className="fixed bottom-0 left-0 right-0 p-4 bg-white border-t border-gray-100 md:static md:bg-transparent md:border-none md:p-0 md:mt-10">
                        <div className="max-w-4xl mx-auto">
                            <button
                                onClick={() => setStep('form')}
                                disabled={formData.roles.length === 0}
                                className="w-full bg-black text-white font-bold py-4 rounded-full hover:bg-gray-900 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                            >
                                Continue
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    // --- FORM STEP ---
    return (
        <div className="min-h-screen bg-white">
            <div className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-gray-100 px-6 py-4 flex items-center justify-between">
                <div className="flex items-center">
                    <button onClick={() => setStep('roles')} className="p-2 -ml-2 hover:bg-gray-100 rounded-full transition-colors">
                        <ChevronLeft className="w-6 h-6" />
                    </button>
                    <span className="ml-2 font-semibold">Roles</span>
                </div>
                <h1 className="text-lg font-bold">Application</h1>
                <div className="w-20" />
            </div>

            <div className="max-w-6xl mx-auto p-6 pb-24">
                <div className="mb-10 text-center max-w-2xl mx-auto">
                    <h2 className="text-4xl font-bold mb-4 tracking-tight">Showcase Your Work</h2>
                    <p className="text-gray-500 text-lg">
                        Applying as: <span className="font-bold text-black">{formData.roles.join(', ')}</span>
                    </p>
                </div>

                <form onSubmit={handleSubmit} className="space-y-12">

                    {/* 1. Personal Details */}
                    <section className="bg-gray-50 rounded-3xl p-8">
                        <h3 className="text-xl font-bold mb-6">1. Your Details</h3>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                            <div>
                                <label className="block text-sm font-medium mb-2 ml-1">Full Name</label>
                                <input
                                    type="text"
                                    required
                                    className="w-full p-4 bg-white rounded-xl border border-gray-200 focus:border-black focus:ring-0 transition-colors"
                                    placeholder="Jane Doe"
                                    value={formData.name}
                                    onChange={e => setFormData({ ...formData, name: e.target.value })}
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2 ml-1">Email Address</label>
                                <input
                                    type="email"
                                    required
                                    className="w-full p-4 bg-white rounded-xl border border-gray-200 focus:border-black focus:ring-0 transition-colors"
                                    placeholder="jane@example.com"
                                    value={formData.email}
                                    onChange={e => setFormData({ ...formData, email: e.target.value })}
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2 ml-1">Instagram <span className="text-gray-400 font-normal">(Optional)</span></label>
                                <input
                                    type="text"
                                    placeholder="@username"
                                    className="w-full p-4 bg-white rounded-xl border border-gray-200 focus:border-black focus:ring-0 transition-colors"
                                    value={formData.instagram}
                                    onChange={e => setFormData({ ...formData, instagram: e.target.value })}
                                />
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-2 ml-1">Website / Portfolio Link <span className="text-gray-400 font-normal">(Optional)</span></label>
                                <input
                                    type="url"
                                    placeholder="https://yourportfolio.com"
                                    className="w-full p-4 bg-white rounded-xl border border-gray-200 focus:border-black focus:ring-0 transition-colors"
                                    value={formData.website}
                                    onChange={e => setFormData({ ...formData, website: e.target.value })}
                                />
                            </div>
                        </div>
                    </section>

                    {/* 2. Portfolio Grid */}
                    <section>
                        <div className="flex items-center justify-between mb-4">
                            <h3 className="text-xl font-bold">2. Portfolio Highlights</h3>
                            <span className="text-sm text-gray-500">{isModel ? '4 Specific Photos' : '4 Work Samples'} Required</span>
                        </div>

                        {isModel ? (
                            // MODEL GRID
                            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 md:gap-6">
                                <UploadCard label="Lifestyle" fieldKey="lifestyle" icon={ImageIcon} description="Candid, natural light" sampleImage={lifestyleSample} />
                                <UploadCard label="Portrait" fieldKey="portrait" icon={ImageIcon} description="Clear headshot" sampleImage={portraitSample} />
                                <UploadCard label="Fashion" fieldKey="fashion" icon={ImageIcon} description="Editorial or styled" sampleImage={fashionSample} />
                                <UploadCard label="Swimwear" fieldKey="swimwear" icon={ImageIcon} description="Full body shot" sampleImage={swimwearSample} />
                            </div>
                        ) : (
                            // GENERIC GRID
                            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 md:gap-6">
                                <UploadCard label="Work Sample 1" fieldKey="sample1" icon={ImageIcon} description="Best work example" />
                                <UploadCard label="Work Sample 2" fieldKey="sample2" icon={ImageIcon} description="Best work example" />
                                <UploadCard label="Work Sample 3" fieldKey="sample3" icon={ImageIcon} description="Best work example" />
                                <UploadCard label="Work Sample 4" fieldKey="sample4" icon={ImageIcon} description="Best work example" />
                            </div>
                        )}
                    </section>

                    {/* 3. Video Reel (Only for Models) */}
                    {isModel && (
                        <section>
                            <div className="flex items-center justify-between mb-4">
                                <h3 className="text-xl font-bold">3. Video Reel</h3>
                                <span className="text-sm text-gray-500">Required • Max 50MB</span>
                            </div>
                            <div className="bg-blue-50 text-blue-800 p-4 rounded-xl mb-6 text-sm">
                                <strong>Instructions:</strong> Please upload a short video including:
                                <ul className="list-disc ml-5 mt-1 space-y-1">
                                    <li>Introduction</li>
                                    <li>Front facing pose</li>
                                    <li>Side and Back profile</li>
                                    <li>Short walk</li>
                                </ul>
                            </div>
                            <UploadCard
                                label="Upload Video Reel"
                                fieldKey="video"
                                accept="video/*"
                                icon={Play}
                                description="Intro, Poses & Walk"
                                isVideo={true}
                            />
                        </section>
                    )}
                    <section className="bg-gray-50 rounded-3xl p-8">
                        <h3 className="text-xl font-bold mb-6">{isModel ? '4' : '3'}. About You</h3>
                        <div>
                            <label className="block text-sm font-medium mb-2 ml-1">Tell us about yourself</label>
                            <textarea
                                required
                                rows={4}
                                className="w-full p-4 bg-white rounded-xl border border-gray-200 focus:border-black focus:ring-0 transition-colors resize-none"
                                placeholder="Share your history, experience, and aspirations..."
                                value={formData.about}
                                onChange={e => setFormData({ ...formData, about: e.target.value })}
                            />
                        </div>
                    </section>

                    {/* 4. Terms & Policy */}
                    <section className="bg-gray-50 rounded-3xl p-8">
                        <h3 className="text-xl font-bold mb-6">4. Terms & Policy</h3>
                        <div className="flex items-center gap-4 p-4 bg-white rounded-xl border border-gray-200">
                            <div className="p-3 bg-gray-100 rounded-full">
                                <FileText className="w-6 h-6 text-gray-600" />
                            </div>
                            <div className="flex-1">
                                <h4 className="font-bold">Platform Guidelines</h4>
                                <p className="text-sm text-gray-500">Review our cancellation policy and code of conduct.</p>
                            </div>
                            <button
                                type="button"
                                onClick={() => setShowPolicyModal(true)}
                                className="px-4 py-2 bg-black text-white text-sm font-bold rounded-lg hover:bg-gray-800 transition-colors"
                            >
                                Review Terms
                            </button>
                        </div>

                        <div className="mt-4 flex items-center gap-3">
                            <input
                                type="checkbox"
                                id="policy-agree"
                                checked={acceptedPolicy}
                                onChange={(e) => setAcceptedPolicy(e.target.checked)}
                                className="w-5 h-5 rounded border-gray-300 text-black focus:ring-black"
                            />
                            <label htmlFor="policy-agree" className="text-sm text-gray-600 cursor-pointer select-none">
                                I have read and agree to the <button type="button" onClick={() => setShowPolicyModal(true)} className="underline font-bold text-black">Terms & Policy</button>
                            </label>
                        </div>
                    </section>

                    {/* Policy Modal */}
                    {showPolicyModal && (
                        <div className="fixed inset-0 z-[60] bg-black/50 flex items-center justify-center p-4 animate-in fade-in duration-200">
                            <div className="bg-white rounded-2xl shadow-xl max-w-lg w-full max-h-[80vh] overflow-y-auto p-6">
                                <div className="flex justify-between items-center mb-6">
                                    <h3 className="text-2xl font-bold">Terms & Policy</h3>
                                    <button type="button" onClick={() => setShowPolicyModal(false)} className="p-2 hover:bg-gray-100 rounded-full">
                                        <X className="w-5 h-5" />
                                    </button>
                                </div>

                                <div className="space-y-6 text-gray-600">
                                    <section>
                                        <h4 className="font-bold text-black mb-2">1. Cancellation Policy</h4>
                                        <ul className="list-disc pl-5 space-y-1 text-sm">
                                            <li>Free cancellation up to 48 hours before the booking.</li>
                                            <li>50% fee for cancellations within 24-48 hours.</li>
                                            <li>100% fee for cancellations within 24 hours or no-shows.</li>
                                        </ul>
                                    </section>

                                    <section>
                                        <h4 className="font-bold text-black mb-2">2. Code of Conduct</h4>
                                        <p className="text-sm">
                                            We maintain a strict standard of professionalism. Punctuality, respectful communication, and adherence to project briefs are mandatory.
                                            Violations may result in immediate account suspension.
                                        </p>
                                    </section>

                                    <section>
                                        <h4 className="font-bold text-black mb-2">3. Payment Terms</h4>
                                        <p className="text-sm">
                                            Payments are processed via Stripe Connect. Payouts are typically released 3-5 business days after job completion.
                                            Platform fees (10%) are deducted automatically.
                                        </p>
                                    </section>
                                </div>

                                <div className="mt-8 pt-6 border-t border-gray-100 flex justify-end">
                                    <button
                                        type="button"
                                        onClick={() => { setAcceptedPolicy(true); setShowPolicyModal(false); }}
                                        className="px-6 py-3 bg-black text-white font-bold rounded-xl hover:bg-gray-900 transition-colors"
                                    >
                                        I Agree
                                    </button>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Error & Submit */}
                    <div className="fixed bottom-0 left-0 right-0 p-4 bg-white border-t border-gray-100 md:static md:bg-transparent md:border-none md:p-0">
                        <div className="max-w-5xl mx-auto">
                            {error && (
                                <div className="flex items-center text-red-500 text-sm bg-red-50 p-4 rounded-xl mb-4">
                                    <AlertCircle className="w-5 h-5 mr-2 flex-shrink-0" />
                                    {error}
                                </div>
                            )}

                            <button
                                type="submit"
                                disabled={isCompressing || isSubmitting}
                                className="w-full bg-black text-white font-bold py-4 rounded-full hover:bg-gray-900 transition-all transform hover:scale-[1.01] active:scale-[0.99] shadow-xl disabled:opacity-70 disabled:cursor-not-allowed flex items-center justify-center"
                            >
                                {isSubmitting ? (
                                    <>
                                        <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                                        Submitting...
                                    </>
                                ) : isCompressing ? (
                                    <>
                                        <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                                        Optimizing Images...
                                    </>
                                ) : (
                                    'Submit Application'
                                )}
                            </button>
                        </div>
                    </div>
                </form>
            </div>
        </div>
    );
}
