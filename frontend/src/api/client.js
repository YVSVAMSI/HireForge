import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const client = axios.create({
    baseURL: API_URL,
    withCredentials: true, // Important for sending/receiving refresh token cookies
    timeout: 65000 // Allow Render free-tier cold starts (up to ~60s) without premature abort
});

// Request interceptor to attach tab-scoped access token
client.interceptors.request.use(
    (config) => {
        const token = sessionStorage.getItem('access_token') || localStorage.getItem('access_token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

function parseJwtPayload(token) {
    try {
        const base64 = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
        return JSON.parse(atob(base64));
    } catch {
        return null;
    }
}

// Response interceptor to handle token refresh
client.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config;
        const url = originalRequest?.url || '';
        const isAuthEndpoint = url.includes('/auth/login') || url.includes('/auth/register') || url.includes('/auth/refresh');
        
        // If 401 on a protected request and we haven't already retried
        if (error.response?.status === 401 && !isAuthEndpoint && !originalRequest._retry) {
            originalRequest._retry = true;
            const expectedUserId = sessionStorage.getItem('auth_user_id') || '';
            
            try {
                const res = await axios.post(`${API_URL}/auth/refresh`, {}, {
                    withCredentials: true, // send httpOnly cookie
                    headers: expectedUserId ? { 'X-Expected-User-Id': expectedUserId } : {},
                });
                
                const { access_token } = res.data;
                const payload = parseJwtPayload(access_token);
                if (expectedUserId && payload?.sub && payload.sub !== expectedUserId) {
                    throw new Error('Refreshed token belongs to a different user');
                }
                sessionStorage.setItem('access_token', access_token);
                localStorage.setItem('access_token', access_token);
                
                // Retry the original request
                originalRequest.headers.Authorization = `Bearer ${access_token}`;
                return client(originalRequest);
                
            } catch (refreshError) {
                // If refresh fails or belongs to another user logged in on another tab, clear tab session
                sessionStorage.removeItem('access_token');
                sessionStorage.removeItem('auth_user_id');
                sessionStorage.removeItem('auth_user_role');
                localStorage.removeItem('access_token');
                window.location.href = '/login';
                return Promise.reject(refreshError);
            }
        }
        
        return Promise.reject(error);
    }
);

export default client;
