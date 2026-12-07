import React, { useState, useEffect } from "react";
import { Link, useLocation } from "react-router-dom";
import MobileNavigation from "./MobileNavigation";
import { useAuth } from "../context/AuthContext";

/* ── Brand Mark SVG: geometric C-path with cyan accent ── */
export function BrandMark({ size = 32 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" fill="none">
      <rect width="32" height="32" rx="9" fill="#111111" />
      <path
        d="M22 10 C22 10 12 10 10 16 C8 22 18 23 22 22"
        stroke="white"
        strokeWidth="2.5"
        strokeLinecap="round"
        fill="none"
      />
      <path
        d="M20 13 L24 16"
        stroke="#2ED3D8"
        strokeWidth="2.5"
        strokeLinecap="round"
      />
    </svg>
  );
}

const FONT = "'DM Sans', system-ui, sans-serif";

export default function Navigation() {
  const location = useLocation();
  const [scrolled, setScrolled] = useState(false);
  const { user, logout } = useAuth();

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 10);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  const isActive = (path) => location.pathname === path;

  const navLinks = [
    { 
      path: "/",          
      label: "Home",
      icon: <svg width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/></svg>
    },
    { 
      path: "/guides",      
      label: "Guides & Features",
      icon: <svg width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253"/></svg>
    },
    ...(user ? (
      user.role === "admin"
        ? [{
            path: "/admin",
            label: "Admin Portal",
            icon: <svg width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/></svg>
          }]
        : [
            {
              path: "/preparation",
              label: "Preparation",
              icon: <svg width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"/></svg>
            },
            {
              path: "/workspace",
              label: "Workspace",
              icon: <svg width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v4a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v4a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"/></svg>
            }
          ]
    ) : []),
  ];

  return (
    <div className="sticky top-0 z-40 w-full flex justify-center px-4 pt-4 pb-2 pointer-events-none">
      <header
        style={{
          background: scrolled ? "rgba(255,255,255,0.92)" : "rgba(255,255,255,0.98)",
          backdropFilter: "blur(16px)",
          WebkitBackdropFilter: "blur(16px)",
          border: "1px solid #D9D9D9",
          borderRadius: 999,
          boxShadow: scrolled
            ? "0 8px 32px rgba(0,0,0,0.06)"
            : "0 2px 12px rgba(0,0,0,0.03)",
          maxWidth: 1200,
          width: "100%",
          transition: "all 0.3s ease",
          fontFamily: FONT,
        }}
        className="pointer-events-auto"
      >
        <div style={{ padding: "12px 24px" }} className="flex items-center justify-between">

          {/* Logo */}
          <Link to="/" style={{ textDecoration: "none", display: "flex", alignItems: "center", gap: 12 }} aria-label="Career Co-Pilot Home" className="group">
            <div className="transform group-hover:scale-105 transition-transform duration-200">
              <BrandMark size={34} />
            </div>
            <div style={{ display: "flex", flexDirection: "column", lineHeight: 1.1 }}>
              <span style={{ fontSize: 16, fontWeight: 700, color: "#111111", letterSpacing: "-0.01em" }}>
                Career Co-Pilot
              </span>
              <span style={{ fontSize: 10, fontWeight: 700, color: "#2ED3D8", letterSpacing: "0.06em", marginTop: 2 }}>
                BETA
              </span>
            </div>
          </Link>

          {/* Desktop Nav */}
          <nav className="hidden md:flex items-center" style={{ gap: "32px" }}>
            {navLinks.map((link) => {
              const active = isActive(link.path);
              return (
                <Link
                  key={link.path}
                  to={link.path}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "8px",
                    padding: "10px 16px",
                    borderRadius: 999,
                    fontSize: 15,
                    fontWeight: active ? 600 : 500,
                    textDecoration: "none",
                    transition: "all 0.25s ease",
                    background: active ? "#E6FAFA" : "transparent",
                    color: active ? "#111111" : "#333333",
                    fontFamily: FONT,
                    borderBottom: active ? "2px solid #2ED3D8" : "2px solid transparent",
                    transform: "translateY(0px)",
                  }}
                  onMouseEnter={e => {
                    if (!active) {
                      e.currentTarget.style.background = "#F7F7F5";
                      e.currentTarget.style.color = "#111111";
                      e.currentTarget.style.transform = "translateY(-1px)";
                    }
                  }}
                  onMouseLeave={e => {
                    if (!active) {
                      e.currentTarget.style.background = "transparent";
                      e.currentTarget.style.color = "#333333";
                      e.currentTarget.style.transform = "translateY(0px)";
                    }
                  }}
                >
                  <span style={{ opacity: active ? 1 : 0.7 }}>{link.icon}</span>
                  {link.label}
                </Link>
              );
            })}
          </nav>

          {/* CTA */}
          <div className="flex items-center gap-2">
            {user ? (
                user.role === "admin" ? (
                  <div className="hidden md:flex items-center gap-2">
                    <Link
                      to="/admin"
                      className="flex items-center gap-2 px-4 py-2 hover:bg-gray-100 rounded-full transition-colors"
                      style={{ fontSize: 15, fontWeight: 500, color: '#111111', textDecoration: 'none' }}
                    >
                      <div className="w-6 h-6 bg-[#111111] text-white rounded-full flex items-center justify-center text-xs font-bold">
                        A
                      </div>
                      <span>Admin</span>
                    </Link>
                    <button
                      type="button"
                      onClick={logout}
                      className="px-3 py-1.5 text-sm font-medium text-rose-600 hover:bg-rose-50 rounded-full transition-colors"
                    >
                      Sign out
                    </button>
                  </div>
                ) : (
                  <Link 
                      to="/profile"
                      className="hidden md:flex items-center gap-2 px-4 py-2 hover:bg-gray-100 rounded-full transition-colors"
                      style={{ fontSize: 15, fontWeight: 500, color: '#111111', textDecoration: 'none' }}
                  >
                      <div className="w-6 h-6 bg-[#E6FAFA] text-[#008080] rounded-full flex items-center justify-center text-xs font-bold">
                          {user.name.charAt(0)}
                      </div>
                      {user.name.split(' ')[0]}
                  </Link>
                )
            ) : (
                <div className="hidden md:flex items-center gap-3">
                    <Link
                        to="/login"
                        style={{
                            fontSize: 15,
                            fontWeight: 500,
                            color: '#111111',
                            textDecoration: 'none',
                            padding: '8px 16px',
                        }}
                        className="hover:text-gray-600 transition-colors"
                    >
                        Sign In
                    </Link>
                    <Link
                        to="/register"
                        className="flex items-center group relative overflow-hidden"
                        style={{
                            height: 44,
                            padding: "0 20px",
                            borderRadius: 999,
                            border: "none",
                            background: "#111111",
                            color: "#FFFFFF",
                            fontSize: 15,
                            fontWeight: 600,
                            cursor: "pointer",
                            transition: "all 0.25s ease",
                            fontFamily: FONT,
                            gap: "8px",
                            textDecoration: 'none'
                        }}
                        onMouseEnter={e => { 
                            e.currentTarget.style.background = "#2ED3D8"; 
                            e.currentTarget.style.color = "#111111"; 
                        }}
                        onMouseLeave={e => { 
                            e.currentTarget.style.background = "#111111"; 
                            e.currentTarget.style.color = "#FFFFFF"; 
                        }}
                    >
                        <span>Get Started</span>
                        <span className="transform transition-transform duration-250 group-hover:translate-x-1" style={{ fontSize: 16 }}>→</span>
                    </Link>
                </div>
            )}
            
            {/* Mobile Nav would be here, but we will temporarily remove or rewrite it to match. */}
          </div>
        </div>
      </header>
    </div>
  );
}
