import React from 'react';
import { Outlet, NavLink, useLocation } from 'react-router-dom';
import { Search, Briefcase, MessageSquare, Bell, User } from 'lucide-react';
import clsx from 'clsx';

const NavItem = ({ to, icon: Icon, label }) => {
    return (
        <NavLink
            to={to}
            className={({ isActive }) =>
                clsx(
                    "flex flex-col items-center justify-center w-full h-full space-y-1",
                    isActive ? "text-black" : "text-gray-400"
                )
            }
        >
            <Icon size={24} strokeWidth={1.5} />
            <span className="text-[10px] font-medium tracking-wide">{label}</span>
        </NavLink>
    );
};

export default function MainLayout() {
    return (
        <div className="flex flex-col h-screen bg-surface">
            {/* Main Content Area */}
            <main className="flex-1 overflow-y-auto pb-20">
                <Outlet />
            </main>

            {/* Bottom Navigation Bar */}
            <nav className="fixed bottom-0 left-0 right-0 h-[83px] bg-background border-t border-gray-200 pb-5 px-6 z-50">
                <div className="flex justify-between items-center h-full max-w-md mx-auto">
                    <NavItem to="/explore" icon={Search} label="DISCOVER" />
                    <NavItem to="/jobs" icon={Briefcase} label="JOBS" />
                    <NavItem to="/messages" icon={MessageSquare} label="MESSAGES" />
                    <NavItem to="/alerts" icon={Bell} label="ALERTS" />
                    <NavItem to="/profile" icon={User} label="PROFILE" />
                </div>
            </nav>
        </div>
    );
}
