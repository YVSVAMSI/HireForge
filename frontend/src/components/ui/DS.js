import React, { useState, useEffect, useRef } from 'react';

/* ─── Shared Design Tokens ─────────────────────────────────── */
export const C = {
  black:     "#111111",
  dark:      "#333333",
  muted:     "#666666",
  border:    "#D9D9D9",
  bg:        "#FFFFFF",
  bgAlt:     "#F7F7F5",
  cyan:      "#2ED3D8",
  cyanHover: "#20BCC1",
  cyanL:     "#E6FAFA",
  purple:    "#7B4AE2",
  purpleL:   "#F1EBFF",
  green:     "#198754",
  greenL:    "#DDF5E8",
  yellow:    "#D98B00",
  yellowL:   "#FFF2C7",
  blue:      "#0891B2",
  blueL:     "#DDF4FA",
  pink:      "#BE185D",
  pinkL:     "#F9E4EC",
};

export const FONT = "'DM Sans', system-ui, -apple-system, sans-serif";

/* ─── Shared Style Helpers ─────────────────────────────────── */
export const card = (extra = {}) => ({
  background: C.bg,
  border: `1px solid ${C.border}`,
  borderRadius: 18,
  padding: 32,
  fontFamily: FONT,
  position: "relative",
  overflow: "hidden",
  ...extra,
});

export const btn = (bg, color, extra = {}) => ({
  display: "inline-flex",
  alignItems: "center",
  justifyContent: "center",
  gap: 8,
  padding: "12px 24px",
  borderRadius: 999,
  border: "none",
  background: bg,
  color,
  fontSize: 15,
  fontWeight: 600,
  cursor: "pointer",
  transition: "all 0.2s",
  fontFamily: FONT,
  ...extra,
});

export const tag = (bg, color, extra = {}) => ({
  display: "inline-flex",
  alignItems: "center",
  gap: 5,
  padding: "4px 12px",
  borderRadius: 99,
  background: bg,
  color,
  fontSize: 12,
  fontWeight: 600,
  fontFamily: FONT,
  ...extra,
});

/* ─── UI Components ────────────────────────────────────────── */

export function ProgressBar({ pct, color = C.cyan, delay = 0, height = 6 }) {
  const [w, setW] = useState(0);
  useEffect(() => {
    const t = setTimeout(() => setW(pct), delay + 80);
    return () => clearTimeout(t);
  }, [pct, delay]);
  return (
    <div style={{ background: "#EBEBEB", borderRadius: 99, height, overflow: "hidden" }}>
      <div style={{ height: "100%", width: `${w}%`, background: color, borderRadius: 99, transition: "width 0.9s cubic-bezier(0.4,0,0.2,1)" }} />
    </div>
  );
}

export function AnimNum({ target, duration = 1100 }) {
  const [v, setV] = useState(0);
  useEffect(() => {
    let n = 0;
    const step = target / (duration / 16);
    const t = setInterval(() => {
      n += step;
      if (n >= target) { setV(target); clearInterval(t); }
      else setV(Math.floor(n));
    }, 16);
    return () => clearInterval(t);
  }, [target, duration]);
  return <>{v}</>;
}

export function CircleGauge({ value, size = 120, stroke = 10, color = C.cyan }) {
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const [off, setOff] = useState(circ);
  useEffect(() => {
    const t = setTimeout(() => setOff(circ - (value / 100) * circ), 160);
    return () => clearTimeout(t);
  }, [value, circ]);
  return (
    <svg width={size} height={size} style={{ transform: "rotate(-90deg)" }}>
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#EBEBEB" strokeWidth={stroke} />
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={color} strokeWidth={stroke}
        strokeDasharray={circ} strokeDashoffset={off} strokeLinecap="round"
        style={{ transition: "stroke-dashoffset 1.2s cubic-bezier(0.4,0,0.2,1)" }}
      />
    </svg>
  );
}

export function CyanAccentBar({ active = false }) {
  return (
    <div style={{
      position: "absolute",
      top: 0,
      left: 0,
      height: 4,
      width: active ? "100%" : "0%",
      background: C.cyan,
      transition: "width 0.35s ease",
      zIndex: 1
    }} />
  );
}

/* ─── Interactive Hooks ────────────────────────────────────── */

export function useTilt(maxTilt = 2) {
  const ref = useRef(null);
  useEffect(() => {
    const el = ref.current;
    if (!el || window.innerWidth < 768) return; // Disable on mobile
    
    const handleMouseMove = (e) => {
      const rect = el.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const centerX = rect.width / 2;
      const centerY = rect.height / 2;
      
      const tiltX = ((y - centerY) / centerY) * -maxTilt;
      const tiltY = ((x - centerX) / centerX) * maxTilt;
      
      el.style.transform = `perspective(1000px) rotateX(${tiltX}deg) rotateY(${tiltY}deg) scale3d(1.01, 1.01, 1.01)`;
      el.style.transition = "transform 0.1s ease-out";
    };
    
    const handleMouseLeave = () => {
      el.style.transform = "perspective(1000px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)";
      el.style.transition = "transform 0.4s ease-out";
    };
    
    el.addEventListener("mousemove", handleMouseMove);
    el.addEventListener("mouseleave", handleMouseLeave);
    
    return () => {
      el.removeEventListener("mousemove", handleMouseMove);
      el.removeEventListener("mouseleave", handleMouseLeave);
    };
  }, [maxTilt]);
  
  return ref;
}

export function useScrollReveal(threshold = 0.1) {
  const ref = useRef(null);
  const [isVisible, setIsVisible] = useState(false);
  
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setIsVisible(true);
        observer.unobserve(el);
      }
    }, { threshold });
    
    observer.observe(el);
    return () => observer.disconnect();
  }, [threshold]);
  
  return { ref, isVisible };
}
