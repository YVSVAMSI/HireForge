import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import client from "../../api/client";
import { C, FONT, btn, CyanAccentBar } from "../ui/DS";

const TARGET_ROLES = ["Backend Engineer", "Frontend Developer", "Full Stack Developer", "Data Engineer", "ML Engineer", "Software Engineer"];

export default function UploadResume({ onUploaded, onDataReceived, mode = "profile", jobId = null }) {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("idle"); // idle, processing, ready
  const [error, setError] = useState("");
  const [progressStep, setProgressStep] = useState(0);
  const [profileData, setProfileData] = useState(null);
  const [targetRole, setTargetRole] = useState(TARGET_ROLES[0]);
  const [dragOver, setDragOver] = useState(false);
  const navigate = useNavigate();

  const STEPS = [
    "Reading resume format...",
    "Extracting experience & projects...",
    "Identifying skill taxonomies...",
    "Comparing against target roles...",
    "Building readiness profile..."
  ];

  async function handleUpload(selectedFile) {
    if (!selectedFile) return;
    setFile(selectedFile);
    setError("");
    setStatus("processing");
    setProgressStep(0);

    // Simulate structured processing steps for UX
    const stepInterval = setInterval(() => {
      setProgressStep(prev => (prev < 4 ? prev + 1 : prev));
    }, 800);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);
      if (mode === "analyze" && jobId) {
        formData.append("job_id", jobId);
      }
      
      const endpoint = mode === "analyze" ? "/analyze_resume" : "/upload_resume";
      const res = await client.post(endpoint, formData);
      
      clearInterval(stepInterval);
      setProgressStep(4);
            setTimeout(() => {
        setProfileData(res.data);
        if (onDataReceived) onDataReceived(res.data);
        setStatus("ready");
      }, 500);

    } catch (err) {
      clearInterval(stepInterval);
      setError("Upload failed. Please try again.");
      setStatus("idle");
      setFile(null);
    }
  }

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUpload(e.dataTransfer.files[0]);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      handleUpload(e.target.files[0]);
    }
  };

  const handleComplete = () => {
    localStorage.setItem("target_role", targetRole);
    if (onUploaded && typeof onUploaded === 'function') {
      onUploaded(profileData);
    } else {
      window.location.href = "/workspace";
    }
  };

  if (status === "processing") {
    return (
      <div style={{ background: C.bg, padding: 32, borderRadius: 16, border: `1px solid ${C.border}`, fontFamily: FONT, textAlign: "left" }}>
        <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 24 }}>
          Analyzing your profile
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
          {STEPS.map((step, idx) => {
            let state = "pending"; // gray
            if (idx < progressStep) state = "done"; // black check
            if (idx === progressStep) state = "active"; // cyan arrow

            return (
              <div key={idx} style={{ display: "flex", gap: 12, alignItems: "center", fontSize: 15, fontFamily: FONT, color: state === "pending" ? C.muted : C.black, opacity: state === "pending" ? 0.6 : 1, transition: "all 0.3s" }}>
                <span style={{ 
                  fontWeight: 800, 
                  color: state === "done" ? C.black : state === "active" ? C.cyan : C.muted,
                  width: 20, textAlign: "center"
                }}>
                  {state === "done" ? "✓" : state === "active" ? "→" : "○"}
                </span>
                <span style={{ fontWeight: state === "active" ? 600 : 500 }}>{step}</span>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  if (status === "ready") {
    return (
      <div className="anim-fade-in" style={{ background: C.bg, padding: 32, borderRadius: 16, border: `1px solid ${C.border}`, fontFamily: FONT, textAlign: "left" }}>
        <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12 }}>
          {mode === "analyze" ? "Resume Analysis" : "Profile Ready"}
        </div>
        {mode === "analyze" && file && (
          <div style={{ fontSize: 14, fontWeight: 600, color: C.cyan, marginBottom: 8 }}>
            Currently Analyzing: {file.name}
          </div>
        )}
        <div style={{ fontSize: 24, fontWeight: 700, color: C.black, marginBottom: 24 }}>
          {mode === "analyze" ? "Resume analysis complete." : "Your career profile is ready."}
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 32 }}>
          <div style={{ padding: 16, background: C.bgAlt, borderRadius: 12, border: `1px solid ${C.border}` }}>
            <div style={{ fontSize: 13, color: C.muted, marginBottom: 4 }}>Resume Match</div>
            <div style={{ fontSize: 24, fontWeight: 800, color: C.black }}>{profileData?.ats?.score || 0}%</div>
          </div>
          <div style={{ padding: 16, background: C.bgAlt, borderRadius: 12, border: `1px solid ${C.border}` }}>
            <div style={{ fontSize: 13, color: C.muted, marginBottom: 4 }}>Skills Identified</div>
            <div style={{ fontSize: 24, fontWeight: 800, color: C.black }}>{profileData?.canonical?.length || 0}</div>
          </div>
          <div style={{ padding: 16, background: C.bgAlt, borderRadius: 12, border: `1px solid ${C.border}` }}>
            <div style={{ fontSize: 13, color: C.muted, marginBottom: 4 }}>Projects</div>
            <div style={{ fontSize: 24, fontWeight: 800, color: C.black }}>{profileData?.structured_profile?.projects?.length || 0}</div>
          </div>
          <div style={{ padding: 16, background: C.bgAlt, borderRadius: 12, border: `1px solid ${C.border}` }}>
            <div style={{ fontSize: 13, color: C.muted, marginBottom: 4 }}>Experience</div>
            <div style={{ fontSize: 24, fontWeight: 800, color: C.black }}>{profileData?.structured_profile?.experience?.length || 0}</div>
          </div>
        </div>

        <div style={{ borderTop: `1px solid ${C.border}`, paddingTop: 24 }}>
          <div style={{ fontSize: 13, fontWeight: 700, color: C.black, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12 }}>
            Next: What role are you preparing for?
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginBottom: 24 }}>
            {TARGET_ROLES.map(r => (
              <button 
                key={r}
                onClick={() => setTargetRole(r)}
                style={{
                  padding: "10px 16px", borderRadius: 8, fontSize: 14, fontWeight: 600, cursor: "pointer",
                  border: `1px solid ${targetRole === r ? C.black : C.border}`,
                  background: targetRole === r ? C.black : C.bgAlt,
                  color: targetRole === r ? "white" : C.dark,
                  transition: "all 0.2s"
                }}
              >
                {r}
              </button>
            ))}
          </div>
          
          <button 
            onClick={handleComplete}
            style={btn(C.cyan, C.black, { width: "100%", padding: "16px", fontSize: 16 })}
          >
            Go to Career Workspace →
          </button>
        </div>
      </div>
    );
  }

  return (
    <div style={{ background: C.bg, padding: 40, borderRadius: 16, border: `1px solid ${C.border}`, fontFamily: FONT, textAlign: "left" }}>
      <div style={{ fontSize: 13, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 12 }}>
        Build Your Career Profile
      </div>
      <div style={{ fontSize: 18, color: C.dark, marginBottom: 32, lineHeight: 1.6 }}>
        Start with your resume. We'll turn it into a profile you can measure against the roles you're targeting.
      </div>

      <div 
        onDragOver={e => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        style={{
          position: "relative",
          border: `2px dashed ${dragOver ? C.cyan : C.border}`,
          borderRadius: 16,
          background: dragOver ? C.cyanL : C.bgAlt,
          padding: "40px 24px",
          textAlign: "center",
          transition: "all 0.2s ease-out",
          cursor: "pointer",
          transform: dragOver ? "translateY(-4px)" : "none",
          marginBottom: 32
        }}
        onMouseEnter={e => {
          if(!dragOver) {
            e.currentTarget.style.borderColor = C.cyan;
            e.currentTarget.style.background = C.cyanL;
            e.currentTarget.style.transform = "translateY(-2px)";
          }
        }}
        onMouseLeave={e => {
          if(!dragOver) {
            e.currentTarget.style.borderColor = C.border;
            e.currentTarget.style.background = C.bgAlt;
            e.currentTarget.style.transform = "none";
          }
        }}
      >
        <input 
          type="file" 
          style={{ position: "absolute", inset: 0, opacity: 0, cursor: "pointer" }}
          accept=".pdf,.docx"
          onChange={handleFileChange}
        />
        <div style={{ fontSize: 16, fontWeight: 700, color: C.black, marginBottom: 8 }}>
          {dragOver ? "Drop your resume to continue" : "Drop your resume here"}
        </div>
        <div style={{ fontSize: 14, color: C.muted, marginBottom: 16 }}>
          PDF or DOCX · Maximum 10MB
        </div>
        <div style={{ display: "inline-block", padding: "8px 16px", borderRadius: 8, background: "white", border: `1px solid ${C.border}`, fontSize: 14, fontWeight: 600, color: C.black }}>
          Browse files
        </div>
      </div>

      <div style={{ borderTop: `1px solid ${C.border}`, paddingTop: 24 }}>
        <div style={{ fontSize: 12, fontWeight: 700, color: C.muted, textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: 16 }}>
          What we'll extract
        </div>
        <div style={{ display: "flex", gap: 24, fontSize: 15, fontWeight: 600, color: C.black }}>
          <span>Education</span>
          <span>Experience</span>
          <span>Projects</span>
          <span>Skills</span>
        </div>
      </div>

      {error && (
        <div style={{ marginTop: 24, padding: "12px 16px", background: "#fee2e2", color: "#991b1b", borderRadius: 8, fontSize: 14, fontWeight: 600 }}>
          ⚠️ {error}
        </div>
      )}
    </div>
  );
}
