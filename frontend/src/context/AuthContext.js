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
            const token = localStorage.getItem('access_token');
            if (!token) {
                setLoading(false);
                return;
            }

            try {
                const res = await client.get('/auth/me');
                setUser(res.data);
            } catch (err) {
                console.error("Auth check failed:", err);
                localStorage.removeItem('access_token');
            } finally {
                setLoading(false);
            }
        };

        checkAuth();
    }, []);

    const login = async (email, password) => {
        const res = await client.post('/auth/login', { email, password });
        localStorage.setItem('access_token', res.data.access_token);
        setUser(res.data.user);
        return res.data;
    };

    const register = async (name, email, password) => {
        const res = await client.post('/auth/register', { name, email, password });
        // Automatically log them in after registration
        return await login(email, password);
    };

    const logout = async () => {
        try {
            await client.post('/auth/logout');
        } catch (err) {
            console.error(err);
        } finally {
            localStorage.removeItem('access_token');
            localStorage.removeItem('cp_home_analysis');
            localStorage.removeItem('cp_mock_applications');
            setUser(null);
            window.location.href = '/login';
        }
    };

    return (
        <AuthContext.Provider value={{ user, loading, login, register, logout }}>
            {!loading && children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => useContext(AuthContext);
