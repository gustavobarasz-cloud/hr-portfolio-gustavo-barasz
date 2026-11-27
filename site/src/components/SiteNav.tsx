"use client";
import { usePathname } from "next/navigation";

const LINKS = [
  { href: "/case/", label: "The case" },
  { href: "/playbook/", label: "Playbook" },
  { href: "/method/", label: "How it was built" },
  { href: "/about/", label: "About" },
];

export default function SiteNav() {
  const path = usePathname();
  return (
    <nav className="site-nav" aria-label="Main">
      {LINKS.map((l) => {
        const current = l.href === "/" ? path === "/" : path.startsWith(l.href.replace(/\/$/, ""));
        return <a key={l.href} href={l.href} aria-current={current ? "page" : undefined}>{l.label}</a>;
      })}
    </nav>
  );
}
