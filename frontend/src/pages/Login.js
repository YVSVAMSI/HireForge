import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Login() {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    
    const { login } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);
        
        try {
            const data = await login(email, password);
            if (data?.user?.role === 'admin') {
                navigate('/admin');
            } else {
                navigate('/workspace');
            }
        } catch (err) {
            if (err.code === 'ECONNABORTED' || !err.response) {
                setError('Server is waking up or unreachable. Please wait a few seconds and try again.');
            } else {
                setError(err.response?.data?.detail || 'Failed to login. Please try again.');
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex bg-white">
            {/* Left side: Product Preview / Value Prop */}
            <div className="hidden lg:flex lg:w-1/2 bg-[#FAFAFA] flex-col justify-between p-12 border-r border-[#EAEAEA]">
                <div>
                    <h1 className="text-3xl font-semibold tracking-tight mb-4">
                        Accelerate your career readiness.
                    </h1>
                    <p className="text-gray-500 text-lg max-w-md">
                        Join thousands of students building their career profiles, analyzing skill gaps, and preparing for their target roles.
                    </p>
                </div>
                
                <div className="bg-white p-8 rounded-2xl shadow-sm border border-[#EAEAEA]">
                    <div className="flex items-center gap-4 mb-6">
                        <div className="w-12 h-12 bg-[#E6FAFA] rounded-full flex items-center justify-center">
                            <span className="text-[#008080] font-semibold text-xl">85</span>
                        </div>
                        <div>
                            <div className="font-medium">Career Readiness Score</div>
                            <div className="text-sm text-gray-500">Based on your latest resume</div>
                        </div>
                    </div>
                    <div className="space-y-3">
                        <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                            <div className="h-full bg-[#008080] w-[85%] rounded-full"></div>
                        </div>
                        <div className="text-sm text-gray-500 flex justify-between">
                            <span>Strong match for Software Engineer</span>
                            <span className="font-medium text-black">Top 15%</span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Right side: Login Form */}
            <div className="w-full lg:w-1/2 flex items-center justify-center p-8">
                <div className="w-full max-w-md">
                    <div className="mb-8">
                        <h2 className="text-2xl font-semibold mb-2">Welcome back</h2>
                        <p className="text-gray-500">Enter your credentials to access your workspace.</p>
                    </div>

                    <form onSubmit={handleSubmit} className="space-y-6">
                        {error && (
                            <div className="p-3 bg-red-50 text-red-600 text-sm rounded-lg border border-red-100">
                                {error}
                            </div>
                        )}
                        
                        <div>
                            <label className="block text-sm font-medium mb-2">Email address</label>
                            <input 
                                type="email"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                placeholder="name@college.edu"
                                required
                            />
                        </div>

                        <div>
                            <div className="flex justify-between items-center mb-2">
                                <label className="block text-sm font-medium">Password</label>
                                <a href="#" className="text-sm text-gray-500 hover:text-black">Forgot password?</a>
                            </div>
                            <input 
                                type="password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                placeholder="••••••••"
                                required
                            />
                        </div>

                        <button 
                            type="submit"
                            disabled={loading}
                            className="w-full bg-black text-white py-3 rounded-xl font-medium hover:bg-gray-800 transition-colors disabled:opacity-50"
                        >
                            {loading ? 'Signing in...' : 'Sign in'}
                        </button>
                    </form>

                    <div className="mt-8 text-center text-sm text-gray-500">
                        Don't have an account? <Link to="/register" className="text-black font-medium hover:underline">Sign up</Link>
                    </div>
                </div>
            </div>
        </div>
    );
}
