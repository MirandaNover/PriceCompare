import CadUploader from "../../components/CadUploader";
import type { CSSProperties } from "react";

export default function CadPage() {
  return (
    <section style={cardStyle}>
      <h2 style={{ marginTop: 0 }}>3D Manufacturing Quotes</h2>
      <p style={mutedText}>
        Upload STEP, STL, IGES, OBJ, or ZIP files to request mock quotes from Xometry, SendCutSend,
        Protolabs, Fictiv, and Hubs.
      </p>
      <CadUploader />
    </section>
  );
}

const cardStyle: CSSProperties = {
  backgroundColor: "#ffffff",
  borderRadius: "12px",
  padding: "2rem",
  boxShadow: "0 8px 24px rgba(15, 23, 42, 0.08)"
};

const mutedText: CSSProperties = {
  color: "#4b5563"
};
