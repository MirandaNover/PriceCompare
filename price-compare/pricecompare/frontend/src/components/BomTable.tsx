"use client";

import type { CSSProperties } from "react";
import { CompareResult } from "../lib/types";

type BomTableProps = {
  data: CompareResult;
};

export default function BomTable({ data }: BomTableProps) {
  if (data.rows.length === 0) {
    return <p>No vendor offers were returned for this BOM.</p>;
  }

  return (
    <div style={{ overflowX: "auto" }}>
      <table style={tableStyle}>
        <thead>
          <tr>
            <th>Line</th>
            <th>MPN</th>
            <th>Quantity</th>
            <th>Best Vendor</th>
            <th>Total Cost</th>
            <th>Offers</th>
          </tr>
        </thead>
        <tbody>
          {data.rows.map((row, index) => (
            <tr key={`${row.mpn}-${index}`}>
              <td>{index + 1}</td>
              <td>{row.mpn}</td>
              <td>{row.quantity}</td>
              <td>{row.bestVendor ?? "—"}</td>
              <td>{row.bestTotalCost ? `$${row.bestTotalCost.toFixed(2)}` : "N/A"}</td>
              <td style={{ minWidth: "280px" }}>
                <OfferChips offers={row.offers} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const tableStyle: CSSProperties = {
  width: "100%",
  border: "1px solid #d1d5db"
};

type OfferChipsProps = {
  offers: CompareResult["rows"][number]["offers"];
};

function OfferChips({ offers }: OfferChipsProps) {
  if (!offers.length) return <span style={{ color: "#6b7280" }}>No offers</span>;
  return (
    <div style={chipContainer}>
      {offers.map((offer) => (
        <span key={offer.vendor} style={chipStyle}>
          <strong>{offer.vendor}</strong>&nbsp;${offer.unitPrice.toFixed(2)} • MOQ {offer.moq}
        </span>
      ))}
    </div>
  );
}

const chipContainer: CSSProperties = {
  display: "flex",
  flexWrap: "wrap",
  gap: "0.5rem"
};

const chipStyle: CSSProperties = {
  padding: "0.35rem 0.6rem",
  backgroundColor: "#e0e7ff",
  borderRadius: "999px",
  fontSize: "0.85rem"
};
