import React, { useState } from "react";
import { C, FONT, card, CyanAccentBar, useScrollReveal } from "../components/ui/DS";

export default function Features() {
  const headerReveal = useScrollReveal();
  const bentoReveal = useScrollReveal();

  const techFeatures = [
    {
      num: "01",
      title: "RAG Document Retrieval",
      desc: "Local job descriptions, career notes, and interview guides converted into dense embeddings. Stored in a FAISS vector store for high-accuracy sub-second retrieval.",
    },
    {
      num: "02",
      title: "LLM Parsing Engine",
      desc: "Raw documents processed through structured JSON schemas. Output is guaranteed to map perfectly to education, skill taxonomies, and project definitions.",
    },
    {
      num: "03",
      title: "Adaptive Interview Cycles",
      desc: "Technical and behavioral questioning adapts in real-time. If you struggle on system design trade-offs, the engine dynamically drills deeper into that specific weakness.",
    },
    {
      num: "04",
      title: "GitHub Code Auditing",
      desc: "Real-time analysis of active repositories, commit consistency, and language distribution. We compare your code evidence directly against your resume claims.",
    }
  ];

  return (
    <div style={{ background: C.bg, minHeight: "100vh", fontFamily: FONT }}>
      {/* ── HEADER ── */}
      <section 
        ref={headerReveal.ref}
        className={headerReveal.isVisible ? "anim-fade-up" : ""}
        style={{ padding: "80px 24px 60px", maxWidth: 1200, margin: "0 auto", opacity: headerReveal.isVisible ? 1 : 0 }}
      >
        <div style={{ maxWidth: 800 }}>
          <h1 style={{ fontSize: "clamp(44px, 5vw, 56px)", fontWeight: 700, color: C.black, letterSpacing: "-0.025em", marginBottom: 20, lineHeight: 1.1 }}>
            How it works under the hood.
          </h1>
          <p style={{ fontSize: 18, color: C.dark, lineHeight: 1.6, maxWidth: 640 }}>
            No fake intelligence. Our platform uses actual vector search, real-time code auditing, and structured semantic extraction to measure your readiness.
          </p>
        </div>
      </section>

      {/* ── BENTO GRID ── */}
      <section 
        ref={bentoReveal.ref}
        className={bentoReveal.isVisible ? "anim-fade-up" : ""}
        style={{ padding: "0 24px 80px", maxWidth: 1200, margin: "0 auto", opacity: bentoReveal.isVisible ? 1 : 0 }}
      >
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(340px, 1fr))", gap: 20 }}>
          {techFeatures.map((f, i) => (
            <FeatureBentoCard key={f.num} f={f} index={i} />
          ))}
        </div>

        {/* ── STATS STRIP ── */}
        <div style={{
          marginTop: 40,
          background: C.bg,
          border: `1px solid ${C.border}`,
          borderRadius: 20,
          padding: "32px 40px",
          display: "flex",
          flexWrap: "wrap",
          gap: 40,
          justifyContent: "space-between"
        }}>
          <div>
            <div style={{ fontSize: 36, fontWeight: 700, color: C.black }}>150+</div>
            <div style={{ fontSize: 14, color: C.muted, fontWeight: 500 }}>Skill Taxonomies</div>
          </div>
          <div>
            <div style={{ fontSize: 36, fontWeight: 700, color: C.black }}>12k+</div>
            <div style={{ fontSize: 14, color: C.muted, fontWeight: 500 }}>RAG Questions</div>
          </div>
          <div>
            <div style={{ fontSize: 36, fontWeight: 700, color: C.black }}>95%</div>
            <div style={{ fontSize: 14, color: C.muted, fontWeight: 500 }}>Accuracy Rate</div>
          </div>
          <div>
            <div style={{ fontSize: 36, fontWeight: 700, color: C.black }}>&lt;2s</div>
            <div style={{ fontSize: 14, color: C.muted, fontWeight: 500 }}>Response Time</div>
          </div>
        </div>
      </section>
    </div>
  );
}

function FeatureBentoCard({ f, index }) {
  const [hover, setHover] = useState(false);
  
  return (
    <div 
      style={{
        ...card({ padding: 32, cursor: "pointer", transition: "all 0.3s ease" }),
        transform: hover ? "translateY(-4px)" : "none",
        boxShadow: hover ? "0 12px 32px rgba(0,0,0,0.06)" : "none",
        borderColor: hover ? C.cyan : C.border,
      }}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
    >
      <CyanAccentBar active={hover} />
      
      <div style={{ fontSize: 16, fontWeight: 800, color: C.muted, marginBottom: 20 }}>
        {f.num}
      </div>
      
      <h3 style={{ fontSize: 22, fontWeight: 700, color: C.black, marginBottom: 12 }}>
        {f.title}
      </h3>
      
      <p style={{ fontSize: 15, color: C.dark, lineHeight: 1.6 }}>
        {f.desc}
      </p>
    </div>
  );
}
