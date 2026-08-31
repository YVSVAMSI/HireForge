import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

const client = axios.create({
    baseURL: API_URL,
    withCredentials: true // Important for sending/receiving refresh token cookies
});

// Request interceptor to attach access token
client.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => Promise.reject(error)
);

// Response interceptor to handle token refresh
client.interceptors.response.use(
    (response) => response,
    async (error) => {
        const originalRequest = error.config;
        
        // If 401 and we haven't already retried this request
        if (error.response?.status === 401 && !originalRequest._retry) {
            originalRequest._retry = true;
            
            try {
                const res = await axios.post(`${API_URL}/auth/refresh`, {}, {
                    withCredentials: true // send httpOnly cookie
                });
                
                const { access_token } = res.data;
                localStorage.setItem('access_token', access_token);
                
                // Retry the original request
                originalRequest.headers.Authorization = `Bearer ${access_token}`;
                return client(originalRequest);
                
            } catch (refreshError) {
                // If refresh fails, log out
                localStorage.removeItem('access_token');
                window.location.href = '/login';
                return Promise.reject(refreshError);
            }
        }
        
        return Promise.reject(error);
    }
);

export default client;
