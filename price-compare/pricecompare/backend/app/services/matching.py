"""Part matching helpers."""

from __future__ import annotations

import csv
import io
from typing import List

from fastapi import UploadFile

from ..schemas import BomLine


async def parse_bom_csv(upload: UploadFile) -> List[BomLine]:
    """
    Parse a BOM CSV file into structured lines.

    Expected header: ``mpn,qty`` (case-insensitive). Additional columns are
    preserved when detected.
    """

    content = await upload.read()
    text = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))
    lines: List[BomLine] = []
    for idx, row in enumerate(reader, start=1):
        mpn_key = next((key for key in row.keys() if key.lower() in {"mpn", "part", "part number"}), "mpn")
        qty_key = next((key for key in row.keys() if key.lower() in {"qty", "quantity"}), "qty")
        mpn = row.get(mpn_key) or ""
        if not mpn:
            continue
        quantity_raw = row.get(qty_key) or "0"
        try:
            quantity = int(quantity_raw)
        except ValueError:
            quantity = 0
        if quantity <= 0:
            continue
        lines.append(
            BomLine(
                line_no=idx,
                mpn=mpn.strip(),
                quantity=quantity,
                reference=row.get("refdes") or row.get("reference"),
            )
        )
    return lines
