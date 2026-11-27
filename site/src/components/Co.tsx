// The three fictional companies wear one quiet green: a small nod to The Matrix.
// Used only on names in running text and the footer, never on charts.
export default function Co({ children }: { children: React.ReactNode }) {
  return <span className="co">{children}</span>;
}
