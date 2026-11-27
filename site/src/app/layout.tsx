import type { Metadata } from "next";
import "@fontsource-variable/newsreader";
import "@fontsource/ibm-plex-sans/400.css";
import "@fontsource/ibm-plex-sans/600.css";
import "./globals.css";
import SiteNav from "@/components/SiteNav";
import Co from "@/components/Co";

export const metadata: Metadata = {
  title: { default: "Gustavo Barasz · Workforce analytics portfolio", template: "%s · Gustavo Barasz" },
  description: "A post-acquisition org design and workforce analytics case, built from public data.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <header className="site-header">
          <div className="inner">
            <a className="site-name" href="/">Gustavo Barasz</a>
            <SiteNav />
          </div>
        </header>
        <main>{children}</main>
        <footer className="site-footer">
          <div className="inner">
            <p>
              Personal portfolio project. <Co>Nebuchadnezzar Equity Partners</Co>, <Co>Switch &amp; Apoc Software</Co> and <Co>Tank &amp; Dozer Devices</Co> are
              fictional, named after the ship and crew in The Matrix (1999).
              Data: a public-domain sample HR database (hrsample, CC0) and U.S. government sources (BLS, O*NET); financials are calibrated to
              public peers&apos; SEC filings. No employer, client or personal data is used.
            </p>
            <p>
              This site includes information from the O*NET 31.0 Database by the U.S. Department of Labor, Employment and Training
              Administration (USDOL/ETA), used under the CC BY 4.0 license. O*NET® is a trademark of USDOL/ETA. Some information was modified;
              USDOL/ETA has not approved, endorsed, or tested these modifications.
            </p>
          </div>
        </footer>
      </body>
    </html>
  );
}
