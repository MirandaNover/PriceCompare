"use client";

import { FormEvent, useState } from "react";
import type { CSSProperties } from "react";
import BomTable from "../components/BomTable";
import { uploadBom, compareBom } from "../lib/api";
import { CompareResult } from "../lib/types";

export default function HomePage() {
  const [file, setFile] = useState<File | null>(null);
  const [bomId, setBomId] = useState<string | null>(null);
  const [result, setResult] = useState<CompareResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!file) {
      setError("Select a BOM CSV before uploading.");
      return;
    }
    try {
      setError(null);
      setLoading(true);
      setResult(null);

      const uploadResponse = await uploadBom(file);
      setBomId(uploadResponse.bomId);

      const comparison = await compareBom(uploadResponse.bomId);
      setResult(comparison);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to process BOM");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section style={cardStyle}>
      <h2 style={{ marginTop: 0 }}>BOM Comparison</h2>
      <p style={mutedText}>
        Upload a CSV with <code>mpn,qty</code> columns to compare against Mouser, Digi-Key, Octopart, and fabrication vendors.
      </p>
      <form onSubmit={handleSubmit} style={formStyle}>
        <input
          type="file"
          accept=".csv"
          onChange={(event) => {
            const selected = event.target.files?.[0];
            setFile(selected ?? null);
          }}
        />
        <button type="submit" disabled={loading || !file} style={buttonStyle}>
          {loading ? "Processing…" : "Upload & Compare"}
        </button>
      </form>
      {bomId && (
        <p style={mutedText}>
          Stored BOM ID: <code>{bomId}</code>
        </p>
      )}
      {error && <div style={errorStyle}>{error}</div>}
      {result && (
        <div style={{ marginTop: "2rem" }}>
          <h3>Comparison Results</h3>
          <BomTable data={result} />
        </div>
      )}
    </section>
  );
}

const cardStyle: CSSProperties = {
  backgroundColor: "#ffffff",
  borderRadius: "12px",
  padding: "2rem",
  boxShadow: "0 8px 24px rgba(15, 23, 42, 0.08)"
};

const formStyle: CSSProperties = {
  display: "flex",
  alignItems: "center",
  gap: "1rem",
  marginTop: "1rem"
};

const buttonStyle: CSSProperties = {
  backgroundColor: "#2563eb",
  color: "#f9fafb",
  border: "none",
  padding: "0.6rem 1.2rem",
  borderRadius: "6px",
  cursor: "pointer",
  fontWeight: 600
};

const mutedText: CSSProperties = {
  color: "#4b5563"
};

const errorStyle: CSSProperties = {
  backgroundColor: "#fee2e2",
  color: "#991b1b",
  padding: "0.75rem 1rem",
  borderRadius: "8px",
  marginTop: "1rem"
};
