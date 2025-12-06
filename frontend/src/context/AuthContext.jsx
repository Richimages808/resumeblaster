import React, { createContext, useContext, useState, useEffect } from 'react';
import { onAuthStateChanged } from 'firebase/auth';
import { auth } from '../services/firebase';

const AuthContext = createContext();

export function useAuth() {
    return useContext(AuthContext);
}

export function AuthProvider({ children }) {
    const [currentUser, setCurrentUser] = useState(null);
    const [userProfile, setUserProfile] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const unsubscribe = onAuthStateChanged(auth, async (user) => {
            setCurrentUser(user);

            if (user) {
                try {
                    const token = await user.getIdToken();

                    // 1. Get User Profile
                    const userRes = await fetch('/api/v1/auth/me', {
                        headers: { 'Authorization': `Bearer ${token}` }
                    });
                    const userData = await userRes.json();

                    let profile = { ...userData.user };

                    // 2. If Client, Get Client Profile
                    if (profile.role === 'client') {
                        try {
                            const clientRes = await fetch('/api/v1/clients/profile', {
                                headers: { 'Authorization': `Bearer ${token}` }
                            });
                            if (clientRes.ok) {
                                const clientData = await clientRes.json();
                                profile = { ...profile, ...clientData.profile };
                            }
                        } catch (err) {
                            console.error("Failed to fetch client profile", err);
                        }
                    }

                    setUserProfile(profile);
                } catch (err) {
                    console.error("Failed to fetch user profile", err);
                }
            } else {
                setUserProfile(null);
            }

            setLoading(false);
        });

        return unsubscribe;
    }, []);

    const value = {
        currentUser,
        userProfile,
        loading
    };

    return (
        <AuthContext.Provider value={value}>
            {!loading && children}
        </AuthContext.Provider>
    );
}
