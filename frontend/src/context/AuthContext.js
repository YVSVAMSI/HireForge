import React, { createContext, useState, useEffect, useContext } from 'react';
import client from '../api/client';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        // Silently wake Render backend on initial page load to avoid cold-start timeouts on login/register
        const apiUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';
        const healthUrl = apiUrl.replace(/\/api\/?$/, '') + '/health';
        fetch(healthUrl).catch(() => {});

        const checkAuth = async () => {
            // Prefer per-tab sessionStorage so logging in as admin in one tab never hijacks a student tab
            let token = sessionStorage.getItem('access_token');
            if (!token) {
                token = localStorage.getItem('access_token');
                if (token) {
                    sessionStorage.setItem('access_token', token);
                }
            }
            if (!token) {
                setLoading(false);
                return;
            }

            try {
                const res = await client.get('/auth/me');
                sessionStorage.setItem('auth_user_id', res.data.id);
                sessionStorage.setItem('auth_user_role', res.data.role || 'student');
                setUser(res.data);
            } catch (err) {
                console.error("Auth check failed:", err);
                sessionStorage.removeItem('access_token');
                sessionStorage.removeItem('auth_user_id');
                sessionStorage.removeItem('auth_user_role');
                localStorage.removeItem('access_token');
            } finally {
                setLoading(false);
            }
        };

        checkAuth();
    }, []);

    const login = async (email, password) => {
        const res = await client.post('/auth/login', { email, password });
        const token = res.data.access_token;
        const loggedUser = res.data.user;
        sessionStorage.setItem('access_token', token);
        sessionStorage.setItem('auth_user_id', loggedUser.id);
        sessionStorage.setItem('auth_user_role', loggedUser.role || 'student');
        localStorage.setItem('access_token', token);
        setUser(loggedUser);
        return res.data;
    };

    const register = async (name, email, password) => {
        await client.post('/auth/register', { name, email, password });
        // Automatically log them in after registration
        return await login(email, password);
    };

    const logout = async () => {
        try {
            await client.post('/auth/logout');
        } catch (err) {
            console.error(err);
        } finally {
            sessionStorage.removeItem('access_token');
            sessionStorage.removeItem('auth_user_id');
            sessionStorage.removeItem('auth_user_role');
            localStorage.removeItem('access_token');
            localStorage.removeItem('cp_home_analysis');
            localStorage.removeItem('cp_mock_applications');
            setUser(null);
            window.location.href = '/login';
        }
    };

    return (
        <AuthContext.Provider value={{ user, loading, login, register, logout }}>
            {loading ? (
                <div className="min-h-screen flex flex-col items-center justify-center bg-[#FAFAFA] text-neutral-600 text-sm gap-3">
                    <div className="w-7 h-7 rounded-full border-2 border-neutral-300 border-t-black animate-spin" />
                    <div>Connecting to Career Co-Pilot...</div>
                </div>
            ) : children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => useContext(AuthContext);
