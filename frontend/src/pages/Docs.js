import React, { useState } from "react";
import { C, FONT, card, CyanAccentBar, useScrollReveal } from "../components/ui/DS";

export default function Docs() {
  const [activeDoc, setActiveDoc] = useState("star");
  const reveal = useScrollReveal();

  const docs = [
    { id: "star", title: "STAR Response Method" },
    { id: "ats", title: "ATS Ingestion Rules" },
    { id: "github", title: "GitHub Portfolio Hygiene" }
  ];

  return (
    <div style={{ background: C.bg, minHeight: "100vh", fontFamily: FONT }}>
      <div 
        ref={reveal.ref}
        className={reveal.isVisible ? "anim-fade-up" : ""}
        style={{ maxWidth: 1200, mx: "auto", margin: "0 auto", padding: "60px 24px 80px", opacity: reveal.isVisible ? 1 : 0 }}
      >
        
        {/* ── HEADER ── */}
        <div style={{ marginBottom: 48 }}>
          <h1 style={{ fontSize: "clamp(36px, 4vw, 44px)", fontWeight: 700, color: C.black, marginBottom: 12 }}>Guides</h1>
          <p style={{ fontSize: 16, color: C.muted }}>Practical frameworks to help you prepare for your next placement.</p>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "240px 1fr", gap: 48, alignItems: "start" }}>
          
          {/* ── SIDEBAR ── */}
          <aside style={{ position: "sticky", top: 100 }}>
            <nav style={{ display: "flex", flexDirection: "column", gap: 4 }}>
              {docs.map(doc => {
                const isActive = activeDoc === doc.id;
                return (
                  <button
                    key={doc.id}
                    onClick={() => setActiveDoc(doc.id)}
                    style={{
                      textAlign: "left",
                      padding: "12px 16px",
                      background: isActive ? C.cyanL : "transparent",
                      border: "none",
                      borderLeft: isActive ? `3px solid ${C.cyan}` : "3px solid transparent",
                      color: isActive ? C.black : C.muted,
                      fontSize: 15,
                      fontWeight: isActive ? 600 : 500,
                      cursor: "pointer",
                      transition: "all 0.15s ease",
                      fontFamily: FONT,
                      borderRadius: "0 8px 8px 0"
                    }}
                    onMouseEnter={e => { if(!isActive) e.currentTarget.style.color = C.black; }}
                    onMouseLeave={e => { if(!isActive) e.currentTarget.style.color = C.muted; }}
                  >
                    {doc.title}
                  </button>
                );
              })}
            </nav>
          </aside>

          {/* ── MAIN CONTENT ── */}
          <main className="anim-fade-in" key={activeDoc}>
            {activeDoc === "star" && <StarContent />}
            {activeDoc === "ats" && <AtsContent />}
            {activeDoc === "github" && <GithubContent />}
          </main>

        </div>
      </div>
    </div>
  );
}

/* ── Content Sections ── */

function StarContent() {
  const letters = [
    { l: 'S', title: 'Situation', desc: 'Describe the context or problem you faced. Keep it concise (e.g. "Our team needed to parse 500 PDF resumes dynamically in under 2 seconds").' },
    { l: 'T', title: 'Task', desc: 'Explain your responsibility in the situation. What did you need to achieve? (e.g. "I was tasked with setting up the indexing parser").' },
    { l: 'A', title: 'Action', desc: 'Detail the steps you took to address the problem. Highlight the libraries, algorithms, and tools (e.g. "I integrated LangChain PyPDF and set up concurrent threads").' },
    { l: 'R', title: 'Result', desc: 'Share the outcome. Always quantify metrics where possible (e.g. "Decreased parsing latency by 45% and reduced error margins to 1.2%").' }
  ];

  return (
    <div>
      <h2 style={{ fontSize: 28, fontWeight: 700, color: C.black, marginBottom: 12 }}>STAR Prep Framework Guide</h2>
      <p style={{ fontSize: 16, color: C.dark, lineHeight: 1.6, marginBottom: 32, maxWidth: 700 }}>
        The STAR method is a structured technique used to answer behavioral and competency-based questions. During your practice interviews, you will be evaluated against this format.
      </p>
      
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20 }}>
        {letters.map((item) => (
          <StarCard key={item.l} item={item} />
        ))}
      </div>
    </div>
  );
}

function StarCard({ item }) {
  const [hover, setHover] = useState(false);
  return (
    <div
      style={{
        ...card({ padding: 32, transition: "all 0.25s" }),
        transform: hover ? "translateY(-4px)" : "none",
        borderColor: hover ? C.cyan : C.border,
        boxShadow: hover ? "0 12px 32px rgba(0,0,0,0.06)" : "none"
      }}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
    >
      <CyanAccentBar active={hover} />
      <div style={{ fontSize: 48, fontWeight: 800, color: C.black, lineHeight: 1, marginBottom: 16 }}>
        {item.l}
      </div>
      <h4 style={{ fontSize: 18, fontWeight: 700, color: C.black, marginBottom: 12 }}>{item.title}</h4>
      <p style={{ fontSize: 15, color: C.dark, lineHeight: 1.6 }}>{item.desc}</p>
    </div>
  );
}

function AtsContent() {
  const rules = [
    { title: 'Use Standard Formatting', desc: 'Stick to reverse-chronological order. Avoid tables, columns, and graphics that can confuse parsers.' },
    { title: 'Include Keywords', desc: 'Mirror job description keywords in your skills and experience sections. Use industry-standard terminology.' },
    { title: 'Simple File Types', desc: 'Submit .docx or .pdf files. Avoid .doc, .txt, or image-based formats unless specifically requested.' },
    { title: 'Clear Section Headers', desc: 'Use standard headers like "Experience", "Education", "Skills". Avoid creative titles that parsers might not recognize.' }
  ];

  return (
    <div>
      <h2 style={{ fontSize: 28, fontWeight: 700, color: C.black, marginBottom: 12 }}>ATS Ingestion Rules</h2>
      <p style={{ fontSize: 16, color: C.dark, lineHeight: 1.6, marginBottom: 32, maxWidth: 700 }}>
        Applicant Tracking Systems (ATS) parse resumes before they reach human recruiters. Follow these guidelines to ensure your resume passes through successfully.
      </p>

      <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        {rules.map((r) => (
          <div key={r.title} style={{ padding: "24px", background: C.bgAlt, borderLeft: `3px solid ${C.cyan}`, borderRadius: "0 12px 12px 0" }}>
            <h4 style={{ fontSize: 16, fontWeight: 700, color: C.black, marginBottom: 6 }}>{r.title}</h4>
            <p style={{ fontSize: 15, color: C.dark, lineHeight: 1.6 }}>{r.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function GithubContent() {
  const rules = [
    { title: 'Profile Completeness', desc: 'Add a professional profile picture, bio, and contact information. Link to your LinkedIn and portfolio website.' },
    { title: 'README Quality', desc: 'Every repository should have a comprehensive README with installation instructions, usage examples, and project documentation.' },
    { title: 'Commit Consistency', desc: 'Maintain regular commits with descriptive messages. Avoid large, infrequent code dumps.' },
    { title: 'Pinned Repositories', desc: 'Pin your 6 most impressive and relevant repositories to your profile for immediate visibility.' }
  ];

  return (
    <div>
      <h2 style={{ fontSize: 28, fontWeight: 700, color: C.black, marginBottom: 12 }}>GitHub Portfolio Hygiene</h2>
      <p style={{ fontSize: 16, color: C.dark, lineHeight: 1.6, marginBottom: 32, maxWidth: 700 }}>
        Your GitHub portfolio is often reviewed by recruiters and technical teams. Ensure your profile reflects your professional capabilities.
      </p>

      <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
        {rules.map((r) => (
          <div key={r.title} style={{ padding: "24px", background: C.bgAlt, borderLeft: `3px solid ${C.cyan}`, borderRadius: "0 12px 12px 0" }}>
            <h4 style={{ fontSize: 16, fontWeight: 700, color: C.black, marginBottom: 6 }}>{r.title}</h4>
            <p style={{ fontSize: 15, color: C.dark, lineHeight: 1.6 }}>{r.desc}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
