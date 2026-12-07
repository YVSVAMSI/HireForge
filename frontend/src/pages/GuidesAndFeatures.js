import React, { useState } from "react";
import { C, FONT, card, CyanAccentBar } from "../components/ui/DS";

const PLATFORM_CAPABILITIES = [
  {
    num: "01",
    title: "Eligibility-Gated Placement Drives",
    desc: "Placement drives posted by your admin automatically evaluate CGPA, 10th/12th percentages, branch, and active backlogs so you focus only on roles you qualify for.",
  },
  {
    num: "02",
    title: "Google-Style JD ATS Evaluation",
    desc: "Your resume is scored against each company's official Job Description across required skills alignment, TF-IDF JD relevance, and quantified XYZ impact bullets.",
  },
  {
    num: "03",
    title: "Traceable Skill Gap Analysis",
    desc: "Every matched, missing, and partial skill is mapped directly from your resume to the target job's requirements — with zero fabricated percentages.",
  },
  {
    num: "04",
    title: "Gemini AI Preparation Mentor",
    desc: "A dedicated AI Mentor per placement drive that knows your resume, the company JD, your missing skills, and your persistent roadmap progress.",
  },
];

const GUIDES = [
  { id: "xyz", title: "Google XYZ Resume Method" },
  { id: "ats", title: "ATS Ingestion Rules" },
  { id: "star", title: "STAR Behavioral Framework" },
  { id: "github", title: "GitHub Portfolio Hygiene" },
];

export default function GuidesAndFeatures() {
  const [activeGuide, setActiveGuide] = useState("xyz");

  return (
    <div style={{ background: C.bg, minHeight: "100vh", fontFamily: FONT }}>
      <div style={{ maxWidth: 1200, margin: "0 auto", padding: "56px 24px 80px" }}>
        {/* Header */}
        <div style={{ maxWidth: 780, marginBottom: 48 }}>
          <div style={{ fontSize: 12, fontWeight: 700, letterSpacing: "0.08em", textTransform: "uppercase", color: "#008080", marginBottom: 10 }}>
            Platform Overview & Placement Guides
          </div>
          <h1 style={{ fontSize: "clamp(36px, 5vw, 52px)", fontWeight: 700, color: C.black, letterSpacing: "-0.025em", marginBottom: 16, lineHeight: 1.1 }}>
            Guides &amp; Features
          </h1>
          <p style={{ fontSize: 17, color: C.dark, lineHeight: 1.6 }}>
            How HireForge evaluates your fit against real campus placement drives, plus practical frameworks to close your skill gaps.
          </p>
        </div>

        {/* Platform Capabilities Grid */}
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))", gap: 20, marginBottom: 64 }}>
          {PLATFORM_CAPABILITIES.map((f) => (
            <div key={f.num} style={{ ...card({ padding: 28 }) }}>
              <CyanAccentBar active />
              <div style={{ fontSize: 12, fontWeight: 700, color: C.muted, marginBottom: 10 }}>{f.num}</div>
              <div style={{ fontSize: 18, fontWeight: 700, color: C.black, marginBottom: 8 }}>{f.title}</div>
              <div style={{ fontSize: 14, color: C.dark, lineHeight: 1.6 }}>{f.desc}</div>
            </div>
          ))}
        </div>

        {/* Practical Guides */}
        <div style={{ borderTop: `1px solid ${C.border}`, paddingTop: 48 }}>
          <h2 style={{ fontSize: 28, fontWeight: 700, color: C.black, marginBottom: 8 }}>Preparation Guides</h2>
          <p style={{ fontSize: 15, color: C.muted, marginBottom: 32 }}>
            Actionable standards used by top engineering recruiters and ATS parsers.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            <aside>
              <nav style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                {GUIDES.map((g) => {
                  const active = activeGuide === g.id;
                  return (
                    <button
                      key={g.id}
                      onClick={() => setActiveGuide(g.id)}
                      style={{
                        textAlign: "left",
                        padding: "12px 16px",
                        background: active ? C.cyanL : "transparent",
                        border: "none",
                        borderLeft: active ? `3px solid ${C.cyan}` : "3px solid transparent",
                        color: active ? C.black : C.muted,
                        fontSize: 14,
                        fontWeight: active ? 700 : 500,
                        cursor: "pointer",
                        borderRadius: "0 8px 8px 0",
                      }}
                    >
                      {g.title}
                    </button>
                  );
                })}
              </nav>
            </aside>

            <div className="md:col-span-3">
              {activeGuide === "xyz" && (
                <div style={card({ padding: 28 })}>
                  <h3 style={{ fontSize: 22, fontWeight: 700, marginBottom: 12 }}>Google XYZ Formula</h3>
                  <p style={{ fontSize: 15, color: C.dark, lineHeight: 1.6, marginBottom: 16 }}>
                    Frame resume bullets as: <strong>Accomplished [X] as measured by [Y], by doing [Z]</strong>.
                  </p>
                  <div className="bg-neutral-50 border border-neutral-200 rounded-xl p-4 text-sm space-y-2">
                    <div><strong className="text-rose-700">Weak:</strong> Worked on backend APIs using Python and SQL.</div>
                    <div><strong className="text-emerald-700">Strong (XYZ):</strong> Reduced p99 API latency by 42% across 1M daily requests by optimizing PostgreSQL indexes and migrating hot endpoints to FastAPI.</div>
                  </div>
                </div>
              )}

              {activeGuide === "ats" && (
                <div style={card({ padding: 28 })}>
                  <h3 style={{ fontSize: 22, fontWeight: 700, marginBottom: 12 }}>ATS Ingestion Rules</h3>
                  <ul className="space-y-3 text-sm text-neutral-700 list-disc pl-5">
                    <li>Use standard section headings: <strong>Experience</strong>, <strong>Education</strong>, <strong>Skills</strong>, and <strong>Projects</strong>.</li>
                    <li>Export text-selectable PDFs or DOCX files — scanned image PDFs have zero extractable text.</li>
                    <li>Mirror required skills and domain terminology from the company's official JD accurately in your project bullets.</li>
                    <li>Include email, phone, and GitHub/LinkedIn links in plain text headers.</li>
                  </ul>
                </div>
              )}

              {activeGuide === "star" && (
                <div style={card({ padding: 28 })}>
                  <h3 style={{ fontSize: 22, fontWeight: 700, marginBottom: 12 }}>STAR Behavioral Framework</h3>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
                    {[
                      { l: "S — Situation", d: "Set concise context: scale, team size, and technical constraint." },
                      { l: "T — Task", d: "Clarify your individual ownership and target goal." },
                      { l: "A — Action", d: "Detail the architecture, debugging, or trade-offs you drove." },
                      { l: "R — Result", d: "Quantify the measurable impact (latency, reliability, adoption)." },
                    ].map((item) => (
                      <div key={item.l} className="bg-neutral-50 border border-neutral-200 rounded-xl p-4">
                        <div className="font-bold text-neutral-900 mb-1">{item.l}</div>
                        <div className="text-neutral-600">{item.d}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {activeGuide === "github" && (
                <div style={card({ padding: 28 })}>
                  <h3 style={{ fontSize: 22, fontWeight: 700, marginBottom: 12 }}>GitHub Portfolio Hygiene</h3>
                  <ul className="space-y-3 text-sm text-neutral-700 list-disc pl-5">
                    <li>Pin your top 3–4 repositories that match the stack of your target drives.</li>
                    <li>Include a clear README with architecture diagram, setup steps, and benchmark results.</li>
                    <li>Link live demos or test suites so recruiters can verify your code quality quickly.</li>
                  </ul>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
