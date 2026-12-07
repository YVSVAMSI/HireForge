import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import client from '../api/client';

export default function Profile() {
    const { user, logout } = useAuth();
    const [profile, setProfile] = useState(null);
    const [loading, setLoading] = useState(true);
    const [isEditing, setIsEditing] = useState(false);
    
    const [formData, setFormData] = useState({
        full_name: '',
        college: '',
        graduation_year: '',
        branch: '',
        cgpa: '',
        tenth_pct: '',
        twelfth_pct: '',
        active_backlogs: 0,
        github_url: '',
        leetcode_url: '',
        portfolio_url: ''
    });

    const fetchProfile = async () => {
        try {
            const res = await client.get('/student/me');
            setProfile(res.data);
            setFormData({
                full_name: res.data?.name || user?.name || '',
                college: res.data?.college || '',
                graduation_year: res.data?.graduation_year || '',
                branch: res.data?.branch || '',
                cgpa: res.data?.cgpa ?? '',
                tenth_pct: res.data?.tenth_pct ?? '',
                twelfth_pct: res.data?.twelfth_pct ?? '',
                active_backlogs: res.data?.active_backlogs ?? 0,
                github_url: res.data?.github_url || '',
                leetcode_url: res.data?.leetcode_url || '',
                portfolio_url: res.data?.portfolio_url || ''
            });
        } catch (err) {
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchProfile();
    }, []);

    const handleSave = async () => {
        setLoading(true);
        try {
            await client.post('/student/profile', {
                ...formData,
                graduation_year: formData.graduation_year === '' ? null : Number(formData.graduation_year),
                cgpa: formData.cgpa === '' ? null : Number(formData.cgpa),
                tenth_pct: formData.tenth_pct === '' ? null : Number(formData.tenth_pct),
                twelfth_pct: formData.twelfth_pct === '' ? null : Number(formData.twelfth_pct),
                active_backlogs: formData.active_backlogs === '' ? 0 : Number(formData.active_backlogs),
            });
            await fetchProfile();
            setIsEditing(false);
        } catch (err) {
            alert(err.response?.data?.detail?.[0]?.msg || "Failed to save profile updates.");
        } finally {
            setLoading(false);
        }
    };

    if (loading && !profile) return <div className="p-8">Loading profile...</div>;

    return (
        <div className="max-w-4xl mx-auto px-6 py-12">
            <div className="flex justify-between items-end mb-8">
                <div>
                    <h1 className="text-3xl font-semibold tracking-tight mb-2">My Profile</h1>
                    <p className="text-gray-500">Manage your career settings and active resume.</p>
                </div>
                <div className="flex gap-4">
                    {isEditing ? (
                        <button 
                            onClick={handleSave}
                            disabled={loading}
                            className="bg-black text-white font-medium px-4 py-2 rounded-lg hover:bg-gray-800 transition-colors"
                        >
                            {loading ? 'Saving...' : 'Save Changes'}
                        </button>
                    ) : (
                        <button 
                            onClick={() => setIsEditing(true)}
                            className="border border-[#EAEAEA] font-medium px-4 py-2 rounded-lg hover:bg-gray-50 transition-colors"
                        >
                            Edit Profile
                        </button>
                    )}
                    <button 
                        onClick={logout}
                        className="text-red-600 hover:text-red-700 font-medium px-4 py-2 rounded-lg hover:bg-red-50 transition-colors"
                    >
                        Sign out
                    </button>
                </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                <div className="md:col-span-2 space-y-6">
                    <div className="bg-white border border-[#EAEAEA] rounded-2xl p-6 shadow-sm">
                        <h2 className="text-xl font-medium mb-4">Personal Details</h2>
                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">Full Name</label>
                                {isEditing ? (
                                    <input type="text" className="w-full border rounded-lg px-3 py-2" value={formData.full_name} onChange={e => setFormData({...formData, full_name: e.target.value})} />
                                ) : (
                                    <div className="font-medium">{profile?.name || user?.name}</div>
                                )}
                            </div>
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">Email</label>
                                <div className="font-medium">{user?.email}</div>
                            </div>
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">College</label>
                                {isEditing ? (
                                    <input type="text" className="w-full border rounded-lg px-3 py-2" value={formData.college} onChange={e => setFormData({...formData, college: e.target.value})} />
                                ) : (
                                    <div className="font-medium">{profile?.college || 'Not set'}</div>
                                )}
                            </div>
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">Graduation Year</label>
                                {isEditing ? (
                                    <input type="number" className="w-full border rounded-lg px-3 py-2" value={formData.graduation_year} onChange={e => setFormData({...formData, graduation_year: e.target.value})} />
                                ) : (
                                    <div className="font-medium">{profile?.graduation_year || 'Not set'}</div>
                                )}
                            </div>
                        </div>
                    </div>

                    <div className="bg-white border border-[#EAEAEA] rounded-2xl p-6 shadow-sm">
                        <h2 className="text-xl font-medium mb-4">Academic Eligibility Profile</h2>
                        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">Branch</label>
                                {isEditing ? (
                                    <input type="text" placeholder="e.g. CSE" className="w-full border rounded-lg px-3 py-2" value={formData.branch} onChange={e => setFormData({...formData, branch: e.target.value})} />
                                ) : (
                                    <div className="font-medium">{profile?.branch || 'Not set'}</div>
                                )}
                            </div>
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">CGPA (0–10)</label>
                                {isEditing ? (
                                    <input type="number" step="0.01" min="0" max="10" className="w-full border rounded-lg px-3 py-2" value={formData.cgpa} onChange={e => setFormData({...formData, cgpa: e.target.value})} />
                                ) : (
                                    <div className="font-medium">{profile?.cgpa != null ? profile.cgpa : 'Not set'}</div>
                                )}
                            </div>
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">10th Percentage (%)</label>
                                {isEditing ? (
                                    <input type="number" step="0.1" min="0" max="100" className="w-full border rounded-lg px-3 py-2" value={formData.tenth_pct} onChange={e => setFormData({...formData, tenth_pct: e.target.value})} />
                                ) : (
                                    <div className="font-medium">{profile?.tenth_pct != null ? `${profile.tenth_pct}%` : 'Not set'}</div>
                                )}
                            </div>
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">12th Percentage (%)</label>
                                {isEditing ? (
                                    <input type="number" step="0.1" min="0" max="100" className="w-full border rounded-lg px-3 py-2" value={formData.twelfth_pct} onChange={e => setFormData({...formData, twelfth_pct: e.target.value})} />
                                ) : (
                                    <div className="font-medium">{profile?.twelfth_pct != null ? `${profile.twelfth_pct}%` : 'Not set'}</div>
                                )}
                            </div>
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">Active Backlogs</label>
                                {isEditing ? (
                                    <input type="number" min="0" className="w-full border rounded-lg px-3 py-2" value={formData.active_backlogs} onChange={e => setFormData({...formData, active_backlogs: e.target.value})} />
                                ) : (
                                    <div className="font-medium">{profile?.active_backlogs ?? 0}</div>
                                )}
                            </div>
                        </div>
                    </div>

                    <div className="bg-white border border-[#EAEAEA] rounded-2xl p-6 shadow-sm">
                        <h2 className="text-xl font-medium mb-4">Online Presence</h2>
                        <div className="space-y-4">
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">GitHub</label>
                                {isEditing ? (
                                    <input type="url" className="w-full border rounded-lg px-3 py-2" value={formData.github_url} onChange={e => setFormData({...formData, github_url: e.target.value})} />
                                ) : (
                                    <div className="font-medium text-[#008080]">{profile?.github_url || 'Not connected'}</div>
                                )}
                            </div>
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">LeetCode</label>
                                {isEditing ? (
                                    <input type="url" className="w-full border rounded-lg px-3 py-2" value={formData.leetcode_url} onChange={e => setFormData({...formData, leetcode_url: e.target.value})} />
                                ) : (
                                    <div className="font-medium text-[#008080]">{profile?.leetcode_url || 'Not connected'}</div>
                                )}
                            </div>
                            <div>
                                <label className="block text-sm text-gray-500 mb-1">Portfolio</label>
                                {isEditing ? (
                                    <input type="url" className="w-full border rounded-lg px-3 py-2" value={formData.portfolio_url} onChange={e => setFormData({...formData, portfolio_url: e.target.value})} />
                                ) : (
                                    <div className="font-medium text-[#008080]">{profile?.portfolio_url || 'Not connected'}</div>
                                )}
                            </div>
                        </div>
                    </div>
                </div>

                <div className="md:col-span-1">
                    <div className="bg-[#FAFAFA] border border-[#EAEAEA] rounded-2xl p-6">
                        <h2 className="text-xl font-medium mb-4">Active Resume</h2>
                        
                        {profile?.has_resume ? (
                            <div className="space-y-4">
                                <div className="flex items-center gap-3">
                                    <div className="w-10 h-10 bg-[#E6FAFA] text-[#008080] rounded-lg flex items-center justify-center">
                                        📄
                                    </div>
                                    <div>
                                        <div className="font-medium truncate">Resume</div>
                                        <div className="text-xs text-gray-500">Target: {profile.career_goal}</div>
                                    </div>
                                </div>
                                <hr className="border-[#EAEAEA]" />
                                <label className="w-full block text-center py-2 bg-white border border-[#EAEAEA] rounded-xl font-medium hover:border-gray-300 transition-colors cursor-pointer">
                                    Replace Resume
                                    <input 
                                        type="file" 
                                        className="hidden" 
                                        accept=".pdf,.doc,.docx"
                                        onChange={async (e) => {
                                            const file = e.target.files[0];
                                            if (file) {
                                                setLoading(true);
                                                const uploadData = new FormData();
                                                uploadData.append("file", file);
                                                uploadData.append("career_goal", profile.career_goal);
                                                try {
                                                    await client.post('/upload_resume', uploadData);
                                                    window.location.reload();
                                                } catch (err) {
                                                    alert("Failed to upload resume");
                                                    setLoading(false);
                                                }
                                            }
                                        }}
                                    />
                                </label>
                            </div>
                        ) : (
                            <div className="text-center py-6">
                                <p className="text-gray-500 mb-4 text-sm">No active resume found.</p>
                                <a href="/profile/setup" className="inline-block py-2 px-4 bg-black text-white rounded-xl font-medium text-sm">
                                    Upload Resume
                                </a>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
