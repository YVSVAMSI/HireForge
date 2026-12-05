import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Register() {
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [loading, setLoading] = useState(false);
    
    const { register } = useAuth();
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        setLoading(true);
        
        try {
            await register(name, email, password);
            navigate('/profile/setup');
        } catch (err) {
            if (err.code === 'ECONNABORTED' || !err.response) {
                setError('Server is waking up or unreachable. Please wait a few seconds and try again.');
            } else {
                setError(err.response?.data?.detail || 'Failed to create account. Please try again.');
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen flex items-center justify-center p-8 bg-[#FAFAFA]">
            <div className="w-full max-w-md bg-white p-10 rounded-2xl shadow-sm border border-[#EAEAEA]">
                <div className="mb-8">
                    <h2 className="text-2xl font-semibold mb-2">Create your account</h2>
                    <p className="text-gray-500">Join Career Co-Pilot to analyze your skills and prepare for your target role.</p>
                </div>

                <form onSubmit={handleSubmit} className="space-y-5">
                    {error && (
                        <div className="p-3 bg-red-50 text-red-600 text-sm rounded-lg border border-red-100">
                            {error}
                        </div>
                    )}
                    
                    <div>
                        <label className="block text-sm font-medium mb-2">Full name</label>
                        <input 
                            type="text"
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                            placeholder="Jane Doe"
                            required
                        />
                    </div>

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
                        <label className="block text-sm font-medium mb-2">Password</label>
                        <input 
                            type="password"
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                            placeholder="••••••••"
                            required
                            minLength={8}
                        />
                        <p className="text-xs text-gray-500 mt-2">Must be at least 8 characters long.</p>
                    </div>

                    <button 
                        type="submit"
                        disabled={loading}
                        className="w-full bg-black text-white py-3 rounded-xl font-medium hover:bg-gray-800 transition-colors disabled:opacity-50 mt-4"
                    >
                        {loading ? 'Creating account...' : 'Continue'}
                    </button>
                </form>

                <div className="mt-8 text-center text-sm text-gray-500">
                    Already have an account? <Link to="/login" className="text-black font-medium hover:underline">Sign in</Link>
                </div>
            </div>
        </div>
    );
}
