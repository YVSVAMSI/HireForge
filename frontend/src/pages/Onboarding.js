import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import client from '../api/client';
import { useAuth } from '../context/AuthContext';

export default function Onboarding() {
    const { user } = useAuth();
    const navigate = useNavigate();
    const [step, setStep] = useState(1);
    
    // Step 1: Personal & Academic Details
    const [college, setCollege] = useState('');
    const [graduationYear, setGraduationYear] = useState(new Date().getFullYear() + 1);
    const [branch, setBranch] = useState('');
    const [cgpa, setCgpa] = useState('');
    const [tenthPct, setTenthPct] = useState('');
    const [twelfthPct, setTwelfthPct] = useState('');
    const [activeBacklogs, setActiveBacklogs] = useState('0');
    
    // Step 2: Online Profiles
    const [githubUrl, setGithubUrl] = useState('');
    const [leetcodeUrl, setLeetcodeUrl] = useState('');
    const [portfolioUrl, setPortfolioUrl] = useState('');
    
    // Step 3: Resume Upload
    const [file, setFile] = useState(null);
    const [targetRole, setTargetRole] = useState('Software Engineer');
    
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleNext = async () => {
        if (step === 1) {
            if (!college) {
                setError("Please enter your college name.");
                return;
            }
            if (cgpa !== '' && (parseFloat(cgpa) < 0 || parseFloat(cgpa) > 10)) {
                setError("CGPA must be between 0.0 and 10.0.");
                return;
            }
            if (tenthPct !== '' && (parseFloat(tenthPct) < 0 || parseFloat(tenthPct) > 100)) {
                setError("10th percentage must be between 0 and 100.");
                return;
            }
            if (twelfthPct !== '' && (parseFloat(twelfthPct) < 0 || parseFloat(twelfthPct) > 100)) {
                setError("12th percentage must be between 0 and 100.");
                return;
            }
            if (activeBacklogs !== '' && parseInt(activeBacklogs, 10) < 0) {
                setError("Active backlogs cannot be negative.");
                return;
            }
            setError('');
            setStep(2);
        } else if (step === 2) {
            setError('');
            
            // Save preliminary profile data
            setLoading(true);
            try {
                await client.post('/student/profile', {
                    full_name: user?.name,
                    college,
                    graduation_year: graduationYear,
                    branch: branch || null,
                    cgpa: cgpa !== '' ? parseFloat(cgpa) : null,
                    tenth_pct: tenthPct !== '' ? parseFloat(tenthPct) : null,
                    twelfth_pct: twelfthPct !== '' ? parseFloat(twelfthPct) : null,
                    active_backlogs: activeBacklogs !== '' ? parseInt(activeBacklogs, 10) : 0,
                    github_url: githubUrl,
                    leetcode_url: leetcodeUrl,
                    portfolio_url: portfolioUrl
                });
                setStep(3);
            } catch (err) {
                setError("Failed to save profile. Please try again.");
            } finally {
                setLoading(false);
            }
        }
    };

    const handleUpload = async () => {
        if (!file) {
            setError("Please upload your resume to continue.");
            return;
        }

        setError('');
        setLoading(true);

        const formData = new FormData();
        formData.append("file", file);
        formData.append("career_goal", targetRole);

        try {
            await client.post('/upload_resume', formData); // Let Axios handle multipart boundary automatically
            window.location.href = '/'; // Hard reload to refetch /auth/me with updated profile_setup_completed
        } catch (err) {
            console.error("Upload error:", err.response?.data);
            let errMsg = "Error processing resume. Please try again.";
            const detail = err.response?.data?.detail;
            if (detail) {
                if (typeof detail === 'string') {
                    errMsg = detail;
                } else if (Array.isArray(detail) && detail.length > 0) {
                    // Extract FastAPI validation error
                    errMsg = `${detail[0].loc.join('.')} - ${detail[0].msg}`;
                } else if (typeof detail === 'object' && detail.msg) {
                    errMsg = detail.msg;
                }
            }
            setError(errMsg);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="min-h-screen bg-[#FAFAFA] flex flex-col items-center justify-center p-6">
            
            <div className="w-full max-w-2xl mb-8 flex justify-between items-center px-4">
                <div className="flex gap-2 items-center">
                    <div className={`w-3 h-3 rounded-full ${step >= 1 ? 'bg-black' : 'bg-gray-200'}`}></div>
                    <div className={`w-16 h-[2px] ${step >= 2 ? 'bg-black' : 'bg-gray-200'}`}></div>
                    <div className={`w-3 h-3 rounded-full ${step >= 2 ? 'bg-black' : 'bg-gray-200'}`}></div>
                    <div className={`w-16 h-[2px] ${step >= 3 ? 'bg-black' : 'bg-gray-200'}`}></div>
                    <div className={`w-3 h-3 rounded-full ${step >= 3 ? 'bg-black' : 'bg-gray-200'}`}></div>
                </div>
                <div className="text-sm font-medium text-gray-400">Step {step} of 3</div>
            </div>

            <div className="w-full max-w-2xl bg-white rounded-3xl p-10 border border-[#EAEAEA] shadow-sm">
                {error && (
                    <div className="mb-6 p-4 bg-red-50 text-red-600 text-sm rounded-xl border border-red-100">
                        {error}
                    </div>
                )}

                {step === 1 && (
                    <div className="animate-fade-in">
                        <h1 className="text-3xl font-semibold mb-3">Welcome to your Career Co-Pilot</h1>
                        <p className="text-gray-500 mb-8 text-lg">Let's start by getting to know your educational background.</p>
                        
                        <div className="space-y-6">
                            <div>
                                <label className="block text-sm font-medium mb-2">College / University *</label>
                                <input 
                                    type="text"
                                    value={college}
                                    onChange={(e) => setCollege(e.target.value)}
                                    className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                    placeholder="e.g. State University"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium mb-2">Expected Graduation Year *</label>
                                <select 
                                    value={graduationYear}
                                    onChange={(e) => setGraduationYear(Number(e.target.value))}
                                    className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                >
                                    {[2024, 2025, 2026, 2027, 2028].map(y => (
                                        <option key={y} value={y}>{y}</option>
                                    ))}
                                </select>
                            </div>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                <div>
                                    <label className="block text-sm font-medium mb-2">Branch / Department</label>
                                    <input
                                        type="text"
                                        list="onboarding-branch-options"
                                        value={branch}
                                        onChange={(e) => setBranch(e.target.value)}
                                        className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                        placeholder="e.g. CSE, ISE, ECE"
                                    />
                                    <datalist id="onboarding-branch-options">
                                        <option value="CSE" />
                                        <option value="ISE" />
                                        <option value="ECE" />
                                        <option value="EEE" />
                                        <option value="AI/ML" />
                                        <option value="IT" />
                                        <option value="MECH" />
                                        <option value="CIVIL" />
                                    </datalist>
                                </div>
                                <div>
                                    <label className="block text-sm font-medium mb-2">Current CGPA (0.0 – 10.0)</label>
                                    <input
                                        type="number"
                                        step="0.01"
                                        min="0"
                                        max="10"
                                        value={cgpa}
                                        onChange={(e) => setCgpa(e.target.value)}
                                        className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                        placeholder="e.g. 8.75"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium mb-2">10th Percentage (%)</label>
                                    <input
                                        type="number"
                                        step="0.1"
                                        min="0"
                                        max="100"
                                        value={tenthPct}
                                        onChange={(e) => setTenthPct(e.target.value)}
                                        className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                        placeholder="e.g. 92.5"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium mb-2">12th Percentage (%)</label>
                                    <input
                                        type="number"
                                        step="0.1"
                                        min="0"
                                        max="100"
                                        value={twelfthPct}
                                        onChange={(e) => setTwelfthPct(e.target.value)}
                                        className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                        placeholder="e.g. 89.0"
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-medium mb-2">Active Backlogs</label>
                                    <input
                                        type="number"
                                        min="0"
                                        value={activeBacklogs}
                                        onChange={(e) => setActiveBacklogs(e.target.value)}
                                        className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                        placeholder="0"
                                    />
                                </div>
                            </div>
                        </div>

                        <button 
                            onClick={handleNext}
                            className="mt-10 bg-black text-white px-8 py-3 rounded-xl font-medium hover:bg-gray-800 transition-colors"
                        >
                            Continue
                        </button>
                    </div>
                )}

                {step === 2 && (
                    <div className="animate-fade-in">
                        <h1 className="text-3xl font-semibold mb-3">Online Presence</h1>
                        <p className="text-gray-500 mb-8 text-lg">Add links to your work so we can factor them into your readiness score.</p>
                        
                        <div className="space-y-6">
                            <div>
                                <label className="block text-sm font-medium mb-2">GitHub Profile</label>
                                <input 
                                    type="url"
                                    value={githubUrl}
                                    onChange={(e) => setGithubUrl(e.target.value)}
                                    className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                    placeholder="https://github.com/username"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium mb-2">LeetCode Profile</label>
                                <input 
                                    type="url"
                                    value={leetcodeUrl}
                                    onChange={(e) => setLeetcodeUrl(e.target.value)}
                                    className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                    placeholder="https://leetcode.com/u/username"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium mb-2">Personal Portfolio</label>
                                <input 
                                    type="url"
                                    value={portfolioUrl}
                                    onChange={(e) => setPortfolioUrl(e.target.value)}
                                    className="w-full px-4 py-3 rounded-xl border border-[#EAEAEA] focus:outline-none focus:border-black transition-colors"
                                    placeholder="https://myportfolio.com"
                                />
                            </div>
                        </div>

                        <div className="mt-10 flex gap-4">
                            <button 
                                onClick={() => setStep(1)}
                                className="px-6 py-3 rounded-xl font-medium border border-[#EAEAEA] hover:bg-gray-50 transition-colors"
                            >
                                Back
                            </button>
                            <button 
                                onClick={handleNext}
                                disabled={loading}
                                className="bg-black text-white px-8 py-3 rounded-xl font-medium hover:bg-gray-800 transition-colors disabled:opacity-50"
                            >
                                {loading ? 'Saving...' : 'Continue'}
                            </button>
                        </div>
                    </div>
                )}

                {step === 3 && (
                    <div className="animate-fade-in">
                        <h1 className="text-3xl font-semibold mb-3">Build your career profile</h1>
                        <p className="text-gray-500 mb-8 text-lg">Upload your primary resume to establish your baseline skills.</p>
                        
                        <div className="space-y-8">
                            <div>
                                <label className="block text-sm font-medium mb-3">Target Role</label>
                                <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
                                    {['Software Engineer', 'Data Scientist', 'Product Manager', 'Frontend Developer', 'Backend Developer', 'UX Designer'].map(role => (
                                        <button
                                            key={role}
                                            onClick={() => setTargetRole(role)}
                                            className={`py-3 px-4 rounded-xl border text-sm transition-colors text-left ${targetRole === role ? 'border-black bg-[#E6FAFA] text-black font-medium' : 'border-[#EAEAEA] text-gray-600 hover:border-gray-300'}`}
                                        >
                                            {role}
                                        </button>
                                    ))}
                                </div>
                            </div>

                            <div>
                                <label className="block text-sm font-medium mb-3">General Resume</label>
                                <label className={`border-2 border-dashed rounded-2xl p-10 flex flex-col items-center justify-center cursor-pointer transition-colors ${file ? 'border-[#008080] bg-[#E6FAFA]/30' : 'border-[#EAEAEA] hover:border-gray-300'}`}>
                                    <input 
                                        type="file" 
                                        className="hidden" 
                                        accept=".pdf,.doc,.docx"
                                        onChange={(e) => setFile(e.target.files[0])}
                                    />
                                    {file ? (
                                        <div className="text-center">
                                            <div className="w-12 h-12 bg-[#008080] text-white rounded-full flex items-center justify-center mx-auto mb-3">
                                                ✓
                                            </div>
                                            <div className="font-medium">{file.name}</div>
                                            <div className="text-sm text-gray-500 mt-1">Ready to upload</div>
                                        </div>
                                    ) : (
                                        <div className="text-center">
                                            <div className="w-12 h-12 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-3 text-xl">
                                                📄
                                            </div>
                                            <div className="font-medium mb-1">Click to browse or drag file here</div>
                                            <div className="text-sm text-gray-400">PDF or DOCX (Max 5MB)</div>
                                        </div>
                                    )}
                                </label>
                            </div>
                        </div>

                        <div className="mt-10 flex gap-4">
                            <button 
                                onClick={() => setStep(2)}
                                className="px-6 py-3 rounded-xl font-medium border border-[#EAEAEA] hover:bg-gray-50 transition-colors"
                            >
                                Back
                            </button>
                            <button 
                                onClick={handleUpload}
                                disabled={loading || !file}
                                className="bg-black text-white px-8 py-3 rounded-xl font-medium hover:bg-gray-800 transition-colors disabled:opacity-50"
                            >
                                {loading ? 'Processing Resume...' : 'Analyze & Enter Workspace'}
                            </button>
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}
