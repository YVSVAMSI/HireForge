import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { BrandMark } from "./Navigation";

const FONT = "'DM Sans', system-ui, sans-serif";

export default function MobileNavigation({ resumeId, handleSeedMock, loadingSeed }) {
  const [isOpen, setIsOpen] = useState(false);
  const location = useLocation();
  const isActive = (path) => location.pathname === path;

  const navLinks = [
    { 
      path: "/",          
      label: "Home",
      icon: <svg width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/></svg>
    },
    { 
      path: "/guides",      
      label: "Guides & Features",
      icon: <svg width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/></svg>
    },
    { 
      path: "/preparation", 
      label: "Preparation",
      icon: <svg width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"/></svg>
    },
    { 
      path: "/workspace", 
      label: "Workspace",
      icon: <svg width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v4a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v4a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"/></svg>
    },
  ];

  return (
    <div className="md:hidden relative">
      {/* Hamburger */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        aria-label="Toggle navigation"
        aria-expanded={isOpen}
        style={{
          width: 44,
          height: 44,
          borderRadius: 999,
          border: "1px solid #D9D9D9",
          background: "white",
          cursor: "pointer",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <svg width="20" height="20" fill="none" stroke="#111111" strokeWidth="2.5" strokeLinecap="round" viewBox="0 0 24 24">
          {isOpen ? (
            <><line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" /></>
          ) : (
            <><line x1="4" y1="7" x2="20" y2="7" /><line x1="4" y1="12" x2="20" y2="12" /><line x1="4" y1="17" x2="20" y2="17" /></>
          )}
        </svg>
      </button>

      {/* Dropdown */}
      <div
        style={{
          position: "absolute",
          top: "calc(100% + 12px)",
          right: 0,
          width: 260,
          background: "rgba(255,255,255,0.98)",
          backdropFilter: "blur(16px)",
          border: "1px solid #D9D9D9",
          borderRadius: 22,
          boxShadow: "0 12px 40px rgba(0,0,0,0.12)",
          padding: 16,
          zIndex: 1000,
          fontFamily: FONT,
          opacity: isOpen ? 1 : 0,
          pointerEvents: isOpen ? "auto" : "none",
          transform: isOpen ? "translateY(0)" : "translateY(-10px)",
          transition: "all 0.25s cubic-bezier(0.16, 1, 0.3, 1)",
        }}
      >
        {/* Brand in dropdown */}
        <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "4px 8px 16px", borderBottom: "1px solid #F0F0F0", marginBottom: 12 }}>
          <BrandMark size={28} />
          <span style={{ fontSize: 14, fontWeight: 700, color: "#111111" }}>Career Co-Pilot</span>
        </div>

        <nav style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          {navLinks.map((link) => {
            const active = isActive(link.path);
            return (
              <Link
                key={link.path}
                to={link.path}
                onClick={() => setIsOpen(false)}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: "10px",
                  padding: "12px 14px",
                  borderRadius: 12,
                  fontSize: 15,
                  fontWeight: active ? 600 : 500,
                  textDecoration: "none",
                  background: active ? "#E6FAFA" : "transparent",
                  color: active ? "#111111" : "#333333",
                  transition: "background 0.2s",
                  fontFamily: FONT,
                }}
              >
                <span style={{ opacity: active ? 1 : 0.7 }}>{link.icon}</span>
                {link.label}
              </Link>
            )
          })}
        </nav>

        <div style={{ borderTop: "1px solid #F0F0F0", marginTop: 16, paddingTop: 16 }}>
          <button
            onClick={() => { handleSeedMock(); setIsOpen(false); }}
            disabled={loadingSeed}
            style={{
              width: "100%",
              padding: "14px 16px",
              borderRadius: 12,
              border: "none",
              background: "#111111",
              color: "white",
              fontSize: 15,
              fontWeight: 600,
              cursor: loadingSeed ? "not-allowed" : "pointer",
              opacity: loadingSeed ? 0.6 : 1,
              fontFamily: FONT,
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            {loadingSeed ? "Loading…" : "Explore Workspace"}
            {!loadingSeed && <span style={{ fontSize: 18 }}>→</span>}
          </button>
        </div>
      </div>
    </div>
  );
}
