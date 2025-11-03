import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
import type { CSSProperties, ReactNode } from "react";

export const metadata: Metadata = {
  title: "Fort PriceCompare",
  description: "Internal tooling for multi-vendor BOM and CAD quoting workflows."
};

type RootLayoutProps = {
  children: ReactNode;
};

export default function RootLayout({ children }: RootLayoutProps) {
  return (
    <html lang="en">
      <body style={bodyStyle}>
        <header style={headerStyle}>
          <h1 style={{ margin: 0, fontSize: "1.4rem" }}>Fort PriceCompare</h1>
          <nav style={{ display: "flex", gap: "1rem" }}>
            <Link href="/" style={linkStyle}>
              BOM Compare
            </Link>
            <Link href="/cad" style={linkStyle}>
              3D Quotes
            </Link>
          </nav>
        </header>
        <main style={mainStyle}>{children}</main>
        <footer style={footerStyle}>
          <small>© {new Date().getFullYear()} Fort Systems</small>
        </footer>
      </body>
    </html>
  );
}

const bodyStyle: CSSProperties = {
  margin: 0,
  fontFamily: "Inter, system-ui, -apple-system, BlinkMacSystemFont, sans-serif",
  backgroundColor: "#f5f5f5",
  color: "#1f2933"
};

const headerStyle: CSSProperties = {
  display: "flex",
  justifyContent: "space-between",
  alignItems: "center",
  padding: "1.5rem 2rem",
  backgroundColor: "#111827",
  color: "#f9fafb"
};

const linkStyle: CSSProperties = {
  color: "#f9fafb",
  textDecoration: "none",
  fontWeight: 600
};

const mainStyle: CSSProperties = {
  maxWidth: "960px",
  margin: "0 auto",
  padding: "2rem",
  minHeight: "calc(100vh - 160px)"
};

const footerStyle: CSSProperties = {
  textAlign: "center",
  padding: "1rem",
  backgroundColor: "#111827",
  color: "#f9fafb"
};
