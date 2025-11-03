"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import type { CSSProperties } from "react";
import { getCadJob, listCadVendors, uploadCadModel } from "../lib/api";
import { CadJob, CadVendor } from "../lib/types";

const defaultMaterial = "Aluminum";
const defaultProcess = "CNC";

export default function CadUploader() {
  const [vendors, setVendors] = useState<CadVendor[]>([]);
  const [vendor, setVendor] = useState<string>("");
  const [material, setMaterial] = useState(defaultMaterial);
  const [process, setProcess] = useState(defaultProcess);
  const [quantity, setQuantity] = useState<number>(1);
  const [file, setFile] = useState<File | null>(null);
  const [job, setJob] = useState<CadJob | null>(null);
  const [loading, setLoading] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const pollerRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    listCadVendors()
      .then((res) => {
        setVendors(res);
        if (res.length) {
          setVendor(res[0].name);
          setMaterial(res[0].materials[0]);
          setProcess(res[0].processes[0]);
        }
      })
      .catch((error) => {
        console.error(error);
        setStatusMessage("Failed to load vendor catalog.");
      });
    return () => {
      if (pollerRef.current) {
        clearTimeout(pollerRef.current);
      }
    };
  }, []);

  useEffect(() => {
    if (!vendors.length) {
      return;
    }
    const selected = currentVendor(vendors, vendor);
    if (!selected.materials.includes(material)) {
      setMaterial(selected.materials[0]);
    }
    if (!selected.processes.includes(process)) {
      setProcess(selected.processes[0]);
    }
  }, [vendor, vendors]);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!file) {
      setStatusMessage("Choose a 3D file to upload.");
      return;
    }
    try {
      setStatusMessage("Uploading model & requesting quote…");
      setLoading(true);
      if (pollerRef.current) {
        clearTimeout(pollerRef.current);
        pollerRef.current = null;
      }
      setJob(null);
      const response = await uploadCadModel({
        file,
        vendor,
        material,
        process,
        quantity
      });
      await pollJob(response.jobId);
    } catch (error) {
      console.error(error);
      setStatusMessage(error instanceof Error ? error.message : "Upload failed.");
    } finally {
      setLoading(false);
    }
  };

  const pollJob = async (jobId: string) => {
    try {
      const status = await getCadJob(jobId);
      setJob(status);
      if (status.status === "pending") {
        pollerRef.current = setTimeout(() => pollJob(jobId), 2000);
      } else if (status.status === "failed") {
        pollerRef.current = null;
        setStatusMessage("Vendor quote failed. Try a different vendor or file.");
      } else if (status.status === "ready") {
        pollerRef.current = null;
        setStatusMessage("Quote ready!");
      } else {
        pollerRef.current = null;
        setStatusMessage(`Status: ${status.status}`);
      }
    } catch (error) {
      console.error(error);
      setStatusMessage("Unable to fetch quote status.");
    }
  };

  return (
    <div style={{ display: "grid", gap: "1.5rem" }}>
      <form onSubmit={handleSubmit} style={formStyle}>
        <label style={labelStyle}>
          Vendor
          <select
            value={vendor}
            onChange={(event) => setVendor(event.target.value)}
            style={selectStyle}
          >
            {vendors.map((vendorOption) => (
              <option key={vendorOption.name} value={vendorOption.name}>
                {vendorOption.name}
              </option>
            ))}
          </select>
        </label>
        <label style={labelStyle}>
          Material
          <select
            value={material}
            onChange={(event) => setMaterial(event.target.value)}
            style={selectStyle}
          >
            {currentVendor(vendors, vendor)?.materials.map((mat) => (
              <option key={mat} value={mat}>
                {mat}
              </option>
            ))}
          </select>
        </label>
        <label style={labelStyle}>
          Process
          <select
            value={process}
            onChange={(event) => setProcess(event.target.value)}
            style={selectStyle}
          >
            {currentVendor(vendors, vendor)?.processes.map((proc) => (
              <option key={proc} value={proc}>
                {proc}
              </option>
            ))}
          </select>
        </label>
        <label style={labelStyle}>
          Quantity
          <input
            type="number"
            min={1}
            value={quantity}
            onChange={(event) => setQuantity(Number(event.target.value))}
            style={inputStyle}
          />
        </label>
        <label style={{ ...labelStyle, gridColumn: "1 / -1" }}>
          3D File
          <input
            type="file"
            accept=".step,.stp,.stl,.iges,.igs,.obj,.zip"
            onChange={(event) => setFile(event.target.files?.[0] ?? null)}
            style={inputStyle}
          />
        </label>
        <button type="submit" disabled={loading} style={buttonStyle}>
          {loading ? "Submitting…" : "Request Quote"}
        </button>
      </form>
      {statusMessage && <div style={statusStyle}>{statusMessage}</div>}
      {job && (
        <div style={quoteCardStyle}>
          <h3 style={{ marginTop: 0 }}>Latest Quote</h3>
          <p>Status: <strong>{job.status}</strong></p>
          {job.quoteUrl && (
            <p>
              Link:{" "}
              <a href={job.quoteUrl} target="_blank" rel="noreferrer">
                Open vendor portal
              </a>
            </p>
          )}
          <p>
            Total Price:{" "}
            {job.totalPrice !== undefined && job.totalPrice !== null
              ? `$${job.totalPrice.toFixed(2)} ${job.currency ?? "USD"}`
              : "N/A"}
          </p>
          <p>
            Lead Time:{" "}
            {job.leadTimeDays !== undefined && job.leadTimeDays !== null
              ? `${job.leadTimeDays} days`
              : "N/A"}
          </p>
        </div>
      )}
    </div>
  );
}

const fallbackVendor: CadVendor = {
  name: "Mock Vendor",
  supportsCad: true,
  materials: [defaultMaterial],
  processes: [defaultProcess]
};

function currentVendor(vendors: CadVendor[], name: string) {
  return vendors.find((vendor) => vendor.name === name) ?? vendors[0] ?? fallbackVendor;
}

const formStyle: CSSProperties = {
  display: "grid",
  gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
  gap: "1rem",
  padding: "1.5rem",
  border: "1px solid #d1d5db",
  borderRadius: "12px",
  backgroundColor: "#f9fafb"
};

const labelStyle: CSSProperties = {
  display: "flex",
  flexDirection: "column",
  fontWeight: 600,
  color: "#1f2937",
  fontSize: "0.95rem"
};

const selectStyle: CSSProperties = {
  marginTop: "0.5rem",
  padding: "0.5rem",
  borderRadius: "6px",
  border: "1px solid #cbd5f5"
};

const inputStyle: CSSProperties = {
  marginTop: "0.5rem",
  padding: "0.5rem",
  borderRadius: "6px",
  border: "1px solid #cbd5f5"
};

const buttonStyle: CSSProperties = {
  gridColumn: "1 / -1",
  backgroundColor: "#2563eb",
  color: "#f9fafb",
  border: "none",
  padding: "0.75rem 1.2rem",
  borderRadius: "8px",
  fontWeight: 600,
  cursor: "pointer",
  justifySelf: "start"
};

const statusStyle: CSSProperties = {
  backgroundColor: "#eef2ff",
  color: "#3730a3",
  padding: "1rem",
  borderRadius: "8px"
};

const quoteCardStyle: CSSProperties = {
  border: "1px solid #e5e7eb",
  borderRadius: "12px",
  padding: "1.5rem",
  backgroundColor: "#ffffff"
};
