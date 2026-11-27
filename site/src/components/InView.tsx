"use client";
import { useEffect, useRef, useState, type ReactNode } from "react";

/** Adds the "in-view" class once its content scrolls into view, so charts build as the reader arrives. */
export default function InView({ children, className = "" }: { children: ReactNode; className?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const [seen, setSeen] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el || seen) return;
    if (!("IntersectionObserver" in window)) { setSeen(true); return; }
    const io = new IntersectionObserver(
      (entries) => entries.forEach((e) => { if (e.isIntersecting) { setSeen(true); io.disconnect(); } }),
      { threshold: 0.35 }
    );
    io.observe(el);
    return () => io.disconnect();
  }, [seen]);
  return <div ref={ref} className={`${className} ${seen ? "in-view" : ""}`.trim()}>{children}</div>;
}
