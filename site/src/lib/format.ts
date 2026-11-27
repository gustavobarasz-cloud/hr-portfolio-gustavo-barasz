export const fmtInt = (n: number) => Math.round(n).toLocaleString("en-US");
export const fmtM = (n: number, d = 1) => `$${n.toFixed(d)}M`;
export const fmtK = (n: number) => `$${Math.round(n / 1000).toLocaleString("en-US")}K`;
export const fmtPct = (n: number, d = 0) => `${(n * 100).toFixed(d)}%`;
export const fmtX = (n: number, d = 1) => `${n.toFixed(d)}x`;
