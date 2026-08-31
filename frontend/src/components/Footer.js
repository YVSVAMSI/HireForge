import React from "react";
import { Link } from "react-router-dom";
import { BrandMark } from "./Navigation";

const FONT = "'DM Sans', system-ui, sans-serif";
const C_MUTED = "#666666";
const C_BORDER = "#D9D9D9";
const C_BLACK = "#111111";
const C_CYAN = "#2ED3D8";
const C_BG_ALT = "#F7F7F5";

const lnk = {
  fontSize: 13,
  color: C_MUTED,
  textDecoration: "none",
  fontWeight: 400,
  transition: "color 0.18s",
  display: "block",
  marginBottom: 9,
  fontFamily: FONT,
};

export default function Footer() {
  return (
    <footer style={{ background: C_BG_ALT, borderTop: `1px solid ${C_BORDER}`, padding: "52px 24px 28px", fontFamily: FONT }}>
      <div style={{ maxWidth: 1200, margin: "0 auto" }}>

        {/* Grid */}
        <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr 1fr 1fr", gap: 40, marginBottom: 44 }}>

          {/* Brand */}
          <div>
            <Link to="/" style={{ display: "flex", alignItems: "center", gap: 9, textDecoration: "none", marginBottom: 14 }}>
              <BrandMark size={28} />
              <div style={{ display: "flex", flexDirection: "column", lineHeight: 1 }}>
                <span style={{ fontSize: 13, fontWeight: 700, color: C_BLACK, letterSpacing: "-0.01em" }}>Career Co-Pilot</span>
                <span style={{ fontSize: 9, fontWeight: 600, color: C_CYAN, letterSpacing: "0.04em", marginTop: 2 }}>BETA</span>
              </div>
            </Link>
            <p style={{ fontSize: 13, color: C_MUTED, lineHeight: 1.7, maxWidth: 250, margin: 0 }}>
              Measure your readiness for the roles you want. Identify gaps, build evidence, and track your progress week over week.
            </p>
          </div>

          {/* Product */}
          <div>
            <h4 style={{ fontSize: 11, fontWeight: 700, color: C_BLACK, letterSpacing: "0.07em", textTransform: "uppercase", marginBottom: 14 }}>Product</h4>
            {[{ to: "/features", label: "Features" }, { to: "/workspace", label: "Workspace" }, { to: "/docs", label: "Guides" }].map(l => (
              <Link key={l.to} to={l.to} style={lnk}
                onMouseEnter={e => e.currentTarget.style.color = C_BLACK}
                onMouseLeave={e => e.currentTarget.style.color = C_MUTED}
              >{l.label}</Link>
            ))}
          </div>

          {/* Resources */}
          <div>
            <h4 style={{ fontSize: 11, fontWeight: 700, color: C_BLACK, letterSpacing: "0.07em", textTransform: "uppercase", marginBottom: 14 }}>Resources</h4>
            {[{ to: "/docs", label: "Resume Guide" }, { to: "/docs", label: "Interview Prep" }, { to: "/docs", label: "Career Planning" }].map(l => (
              <Link key={l.label} to={l.to} style={lnk}
                onMouseEnter={e => e.currentTarget.style.color = C_BLACK}
                onMouseLeave={e => e.currentTarget.style.color = C_MUTED}
              >{l.label}</Link>
            ))}
          </div>

          {/* Developers */}
          <div>
            <h4 style={{ fontSize: 11, fontWeight: 700, color: C_BLACK, letterSpacing: "0.07em", textTransform: "uppercase", marginBottom: 14 }}>Developers</h4>
            {[
              { href: "/docs", label: "API Reference" },
              { href: "/health", label: "Health Check" },
              { href: "#", label: "Changelog" },
            ].map(l => (
              <a key={l.label} href={l.href}
                target={l.href.startsWith("http") ? "_blank" : undefined}
                rel={l.href.startsWith("http") ? "noopener noreferrer" : undefined}
                style={lnk}
                onMouseEnter={e => e.currentTarget.style.color = C_BLACK}
                onMouseLeave={e => e.currentTarget.style.color = C_MUTED}
              >{l.label}</a>
            ))}
          </div>
        </div>

        {/* Bottom */}
        <div style={{ borderTop: `1px solid ${C_BORDER}`, paddingTop: 22, display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10 }}>
          <p style={{ fontSize: 12, color: C_MUTED, margin: 0 }}>© 2026 Career Co-Pilot. Built for students and early-career professionals.</p>
          <div style={{ display: "flex", gap: 20 }}>
            {["Privacy", "Terms", "Cookies"].map(l => (
              <a key={l} href="#" style={{ fontSize: 12, color: C_MUTED, textDecoration: "none" }}
                onMouseEnter={e => e.currentTarget.style.color = C_BLACK}
                onMouseLeave={e => e.currentTarget.style.color = C_MUTED}
              >{l}</a>
            ))}
          </div>
        </div>
      </div>
    </footer>
  );
}
