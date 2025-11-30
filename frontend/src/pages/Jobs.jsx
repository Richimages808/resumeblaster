import React, { useState } from 'react';
import { MapPin, ChevronLeft, CheckCircle, Clock, Briefcase } from 'lucide-react';

export default function Jobs() {
    const [selectedJob, setSelectedJob] = useState(null);
    const [activeTab, setActiveTab] = useState('my_jobs'); // 'my_jobs' or 'open_calls'
    const [appliedJobs, setAppliedJobs] = useState([]);

    // Mock Data
    const jobs = [
        {
            id: 1,
            client: "Luxury Brand",
            clientImage: "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=64&h=64&q=80",
            title: "SS25 Campaign",
            type: "Lookbook",
            location: "New York, NY",
            role: "Makeup Artists",
            status: "Completed",
            date: "Mar 1st 2024 at 9:00 am",
            amount: 750.00,
            fee: 112.50,
            total: 637.50,
            notes: "Studio shoot."
        },
        {
            id: 2,
            client: "Auto Co.",
            clientImage: "https://images.unsplash.com/photo-1503376763036-066120622c74?auto=format&fit=crop&w=64&h=64&q=80",
            title: "TV Commercial",
            type: "Moving Image",
            location: "New York, NY",
            role: "Female Models",
            status: "Completed",
            date: "Feb 28th 2024 at 10:00 am",
            amount: 1200.00,
            fee: 180.00,
            total: 1020.00,
            notes: "Commercial shoot."
        }
    ];

    const openCalls = [
        {
            id: 101,
            client: "Fashion Magazine",
            clientImage: "https://images.unsplash.com/photo-1542206395-9feb3edaa68d?auto=format&fit=crop&w=64&h=64&q=80",
            title: "September Editorial",
            type: "Editorial",
            location: "Milan, Italy",
            role: "Fashion Models",
            status: "Open",
            date: "Sep 15th 2025",
            amount: 2500.00,
            description: "Looking for high-fashion models for a 2-day editorial shoot in Milan. Travel and accommodation provided."
        },
        {
            id: 102,
            client: "Sportswear Giant",
            clientImage: "https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=64&h=64&q=80",
            title: "Global Run Campaign",
            type: "Commercial",
            location: "Los Angeles, CA",
            role: "Athletic Models",
            status: "Open",
            date: "Oct 10th 2025",
            amount: 5000.00,
            description: "Casting athletic models for upcoming global running campaign. Must be comfortable running long distances."
        },
        {
            id: 103,
            client: "Retail Chain",
            clientImage: "https://images.unsplash.com/photo-1441986300917-64674bd600d8?auto=format&fit=crop&w=64&h=64&q=80",
            title: "E-Commerce Catalog",
            type: "E-Commerce",
            location: "Madrid, Spain",
            role: "Photographer",
            status: "Open",
            date: "Nov 5th 2025",
            amount: 1500.00,
            description: "Experienced e-commerce photographer needed for 3-day shoot. Must have own equipment."
        }
    ];

    const handleApply = (jobId) => {
        setAppliedJobs([...appliedJobs, jobId]);
    };

    if (selectedJob) {
        return (
            <div className="bg-background min-h-screen pb-20">
                {/* Header */}
                <div className="p-4 flex items-center">
                    <button onClick={() => setSelectedJob(null)} className="p-2 -ml-2">
                        <ChevronLeft className="w-6 h-6" />
                    </button>
                </div>

                <div className="px-6">
                    <div className="text-center mb-8">
                        <h1 className="text-lg font-bold uppercase tracking-wide mb-2">JOB WITH {selectedJob.client}</h1>
                        <div className="text-orange-500 text-sm font-medium">This job has been completed!</div>
                    </div>

                    <div className="space-y-6 text-sm">
                        <div className="flex justify-between">
                            <span className="text-gray-500 uppercase text-xs tracking-wider">LOCATION</span>
                            <span className="font-medium uppercase">{selectedJob.location}</span>
                        </div>

                        <div className="flex justify-between">
                            <span className="text-gray-500 uppercase text-xs tracking-wider">JOB TYPE</span>
                            <span className="font-medium uppercase">{selectedJob.type}</span>
                        </div>

                        <div>
                            <div className="text-gray-500 uppercase text-xs tracking-wider mb-1">NOTES</div>
                            <div className="font-medium">{selectedJob.notes}</div>
                        </div>

                        <div className="flex justify-between items-center">
                            <span className="text-gray-500 uppercase text-xs tracking-wider">CLIENT</span>
                            <span className="font-medium text-orange-500 uppercase">{selectedJob.client}</span>
                        </div>

                        <div className="flex justify-between items-center">
                            <span className="text-gray-500 uppercase text-xs tracking-wider">TALENT</span>
                            <span className="font-medium text-orange-500 uppercase">SARAH M.</span>
                        </div>

                        <div className="pt-6 border-t border-gray-100">
                            <div className="flex justify-between mb-4">
                                <span className="text-gray-500 uppercase text-xs tracking-wider">DATE</span>
                                <span className="text-gray-500 uppercase text-xs tracking-wider">AMOUNT</span>
                            </div>
                            <div className="flex justify-between mb-8">
                                <span className="font-medium">{selectedJob.date}</span>
                                <span className="font-medium">$ {selectedJob.amount}</span>
                            </div>

                            <div className="text-gray-500 uppercase text-xs tracking-wider mb-4">FEES & TAXES</div>

                            <div className="flex justify-between mb-4">
                                <span className="text-gray-600">SERVICE FEE (15.0%)</span>
                                <span className="font-medium">$ {selectedJob.fee.toFixed(2)}</span>
                            </div>

                            <div className="flex justify-between text-orange-500 font-medium pt-4 border-t border-gray-100">
                                <span className="uppercase text-xs tracking-wider">TOTAL YOU ARE PAID</span>
                                <span>$ {selectedJob.total.toFixed(2)}</span>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="bg-background min-h-screen pb-20 p-6">
            <div className="bg-white rounded-2xl p-6 shadow-sm mb-8 text-center">
                <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                    <Briefcase className="w-8 h-8 text-gray-400" />
                </div>
                <p className="text-gray-500 text-sm mb-6">
                    Manage your bookings and find new opportunities.
                </p>
                <button className="w-full bg-primary text-white font-bold py-3 rounded-xl">
                    Start Job Posting
                </button>

                <div className="flex mt-6 border-b border-gray-100">
                    <button className="flex-1 pb-3 text-sm font-medium border-b-2 border-black">As Client</button>
                    <button className="flex-1 pb-3 text-sm font-medium text-gray-400">As Talent</button>
                </div>
            </div>

            <div className="flex mb-8 border-b border-gray-100">
                <button
                    className={`flex-1 pb-4 text-xs font-bold tracking-widest uppercase transition-colors ${activeTab === 'my_jobs' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                    onClick={() => setActiveTab('my_jobs')}
                >
                    My Jobs
                </button>
                <button
                    className={`flex-1 pb-4 text-xs font-bold tracking-widest uppercase transition-colors ${activeTab === 'open_calls' ? 'border-b-2 border-black text-black' : 'text-gray-400 hover:text-gray-600'}`}
                    onClick={() => setActiveTab('open_calls')}
                >
                    Open Calls
                </button>
            </div>

            {activeTab === 'my_jobs' && (
                <>
                    <h2 className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-4">PAST PROJECTS</h2>
                    <div className="space-y-4">
                        {jobs.map(job => (
                            <div
                                key={job.id}
                                onClick={() => setSelectedJob(job)}
                                className="flex bg-white p-4 rounded-xl shadow-sm active:scale-98 transition-transform cursor-pointer"
                            >
                                <img
                                    src={job.clientImage}
                                    alt={job.client}
                                    className="w-16 h-16 rounded-lg object-cover mr-4"
                                />
                                <div className="flex-1">
                                    <div className="flex items-center text-xs text-gray-500 mb-1">
                                        <CheckCircle className="w-3 h-3 mr-1" />
                                        {job.status}
                                    </div>
                                    <h3 className="font-bold text-sm mb-1">{job.client} {job.title}</h3>
                                    <p className="text-sm text-gray-600 mb-1">{job.type}</p>
                                    <p className="text-xs text-gray-500">{job.location}</p>
                                    <p className="text-xs text-gray-500">For {job.role}</p>
                                </div>
                            </div>
                        ))}
                    </div>
                </>
            )}

            {activeTab === 'open_calls' && (
                <div className="space-y-4">
                    {openCalls.map(job => {
                        const isApplied = appliedJobs.includes(job.id);
                        return (
                            <div key={job.id} className="bg-white p-6 rounded-xl shadow-sm">
                                <div className="flex items-start justify-between mb-4">
                                    <div className="flex items-center">
                                        <img src={job.clientImage} alt={job.client} className="w-12 h-12 rounded-full object-cover mr-4" />
                                        <div>
                                            <h3 className="font-bold text-sm">{job.client}</h3>
                                            <p className="text-xs text-gray-500">{job.location}</p>
                                        </div>
                                    </div>
                                    <span className="bg-black text-white text-[10px] font-bold px-2 py-1 rounded uppercase">
                                        {job.type}
                                    </span>
                                </div>

                                <h4 className="font-bold text-lg mb-2">{job.title}</h4>
                                <p className="text-sm text-gray-600 mb-4 line-clamp-2">{job.description}</p>

                                <div className="flex items-center justify-between text-xs font-medium text-gray-500 mb-6">
                                    <div className="flex items-center">
                                        <Clock className="w-4 h-4 mr-1" />
                                        {job.date}
                                    </div>
                                    <div>${job.amount}</div>
                                </div>

                                <button
                                    onClick={() => handleApply(job.id)}
                                    disabled={isApplied}
                                    className={`w-full text-sm font-bold py-3 rounded-lg transition-colors ${isApplied
                                            ? 'bg-green-600 text-white cursor-default'
                                            : 'bg-black text-white hover:bg-gray-800'
                                        }`}
                                >
                                    {isApplied ? 'Applied Successfully' : 'Apply Now'}
                                </button>
                            </div>
                        );
                    })}
                </div>
            )}
        </div>
    );
}
