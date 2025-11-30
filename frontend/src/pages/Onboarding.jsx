import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, Sparkles, Check, ChevronRight, Loader2, Globe } from 'lucide-react';

export default function Onboarding() {
    const navigate = useNavigate();
    const [step, setStep] = useState(1); // 1: Upload, 2: Scanning, 3: Results
    const [files, setFiles] = useState([]);
    const [scanningProgress, setScanningProgress] = useState(0);
    const [aiResult, setAiResult] = useState(null);

    const handleFileUpload = (e) => {
        const newFiles = Array.from(e.target.files);
        setFiles([...files, ...newFiles]);
    };

    const startScanning = async () => {
        setStep(2);

        try {
            // Create FormData
            const formData = new FormData();
            // Just take the first file for analysis demo
            if (files.length > 0) {
                formData.append('file', files[0]);
            }

            // Simulate progress while waiting for API
            let progress = 0;
            const interval = setInterval(() => {
                progress += 10;
                if (progress < 90) setScanningProgress(progress);
            }, 500);

            // Call Real API
            // Note: In production, use the configured API URL
            const response = await fetch('https://virtualagency-22fda.web.app/api/v1/ai/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            clearInterval(interval);
            setScanningProgress(100);

            if (data.error) throw new Error(data.error);

            setAiResult(data);
            setStep(3);

        } catch (error) {
            console.error("AI Analysis failed:", error);
            // Fallback to simulation if API fails (e.g., no key)
            setAiResult({
                bio: "AI analysis unavailable. Please complete your profile manually.",
                traits: ["Manual Entry Required"],
                vibe: "Standard"
            });
            setStep(3);
        }
    };

    return (
        <div className="min-h-screen bg-white p-6 flex flex-col">
            {/* Progress Bar */}
            <div className="w-full bg-gray-100 h-1 rounded-full mb-8">
                <div
                    className="bg-black h-1 rounded-full transition-all duration-500"
                    style={{ width: `${(step / 3) * 100}%` }}
                />
            </div>

            {step === 1 && (
                <div className="flex-1 max-w-xl mx-auto w-full">
                    <h1 className="text-3xl font-bold mb-2">Build Your Portfolio</h1>
                    <p className="text-gray-500 mb-8">
                        Upload up to 50 images and 5 videos. Our AI will analyze your style to match you with the right clients.
                    </p>

                    <div className="grid grid-cols-2 gap-4 mb-8">
                        {files.map((file, i) => (
                            <div key={i} className="aspect-[3/4] bg-gray-100 rounded-xl overflow-hidden relative">
                                <img
                                    src={URL.createObjectURL(file)}
                                    alt="Preview"
                                    className="w-full h-full object-cover"
                                />
                            </div>
                        ))}
                        <div className="aspect-[3/4] border-2 border-dashed border-gray-200 rounded-xl flex flex-col items-center justify-center text-gray-400 hover:border-black hover:text-black transition-colors cursor-pointer relative">
                            <input
                                type="file"
                                multiple
                                accept="image/*,video/*"
                                onChange={handleFileUpload}
                                className="absolute inset-0 opacity-0 cursor-pointer"
                            />
                            <Upload className="w-8 h-8 mb-2" />
                            <span className="text-xs font-bold uppercase">Add Media</span>
                        </div>
                    </div>

                    <div className="space-y-3">
                        <button
                            onClick={startScanning}
                            disabled={files.length === 0}
                            className="w-full bg-black text-white font-bold py-4 rounded-xl hover:bg-gray-900 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
                        >
                            Analyze Portfolio <Sparkles className="w-5 h-5 ml-2" />
                        </button>

                        <button
                            onClick={() => alert("Import feature coming soon!")}
                            className="w-full bg-white border-2 border-gray-100 text-black font-bold py-4 rounded-xl hover:border-black transition-colors flex items-center justify-center"
                        >
                            Import from Website <Globe className="w-5 h-5 ml-2" />
                        </button>
                    </div>
                </div>
            )}

            {step === 2 && (
                <div className="flex-1 flex flex-col items-center justify-center text-center max-w-md mx-auto">
                    <div className="relative w-24 h-24 mb-8">
                        <div className="absolute inset-0 border-4 border-gray-100 rounded-full"></div>
                        <div
                            className="absolute inset-0 border-4 border-black rounded-full border-t-transparent animate-spin"
                        ></div>
                        <Sparkles className="absolute inset-0 m-auto w-8 h-8 text-black animate-pulse" />
                    </div>
                    <h2 className="text-2xl font-bold mb-2">Analyzing Your Style...</h2>
                    <p className="text-gray-500 mb-8">
                        Identifying key traits, aesthetic vibes, and generating your professional bio.
                    </p>
                    <div className="w-full bg-gray-100 h-2 rounded-full overflow-hidden">
                        <div
                            className="bg-black h-full transition-all duration-300"
                            style={{ width: `${scanningProgress}%` }}
                        />
                    </div>
                    <p className="text-xs font-bold mt-4 text-gray-400">{scanningProgress}% COMPLETE</p>
                </div>
            )}

            {step === 3 && aiResult && (
                <div className="flex-1 max-w-xl mx-auto w-full">
                    <div className="text-center mb-8">
                        <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                            <Check className="w-8 h-8 text-green-600" />
                        </div>
                        <h1 className="text-3xl font-bold mb-2">Analysis Complete</h1>
                        <p className="text-gray-500">Here's how we'll present you to clients.</p>
                    </div>

                    <div className="bg-gray-50 p-6 rounded-2xl mb-6">
                        <h3 className="text-xs font-bold uppercase text-gray-400 mb-3">AI Generated Bio</h3>
                        <p className="text-lg font-medium leading-relaxed mb-6">
                            "{aiResult.bio}"
                        </p>

                        <h3 className="text-xs font-bold uppercase text-gray-400 mb-3">Detected Traits</h3>
                        <div className="flex flex-wrap gap-2">
                            {aiResult.traits.map(trait => (
                                <span key={trait} className="bg-white px-3 py-1 rounded-full text-sm font-bold border border-gray-200">
                                    {trait}
                                </span>
                            ))}
                        </div>
                    </div>

                    <div className="bg-black text-white p-6 rounded-2xl mb-8 flex items-center justify-between">
                        <div>
                            <div className="text-xs font-bold opacity-70 uppercase mb-1">Your Vibe</div>
                            <div className="text-xl font-bold">{aiResult.vibe}</div>
                        </div>
                        <Sparkles className="w-6 h-6 text-yellow-400" />
                    </div>

                    <button
                        onClick={() => navigate('/profile')}
                        className="w-full bg-black text-white font-bold py-4 rounded-xl hover:bg-gray-900 transition-colors flex items-center justify-center"
                    >
                        Complete Profile <ChevronRight className="w-5 h-5 ml-2" />
                    </button>
                </div>
            )}
        </div>
    );
}
