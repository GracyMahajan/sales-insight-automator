"""Data parser service for CSV and XLSX files."""

import csv
import io
from typing import Dict, Any

import pandas as pd
from fastapi import UploadFile


async def parse_file(file: UploadFile) -> Dict[str, Any]:
    """Parse an uploaded CSV or XLSX file and return structured data summary.

    Returns a dict with:
        - filename: original filename
        - row_count: total number of data rows
        - columns: list of column names
        - sample_data: first 20 rows as list of dicts
        - statistics: basic numerical statistics as formatted string
        - data_preview: tabular text representation for the LLM
    """
    content = await file.read()
    filename = file.filename or "unknown"
    ext = filename.rsplit(".", 1)[-1].lower()

    if ext == "csv":
        df = _parse_csv(content)
    elif ext == "xlsx":
        df = _parse_xlsx(content)
    else:
        raise ValueError(f"Unsupported file format: .{ext}")

    # Build a structured summary
    row_count = len(df)
    columns = list(df.columns)

    # Basic statistics for numeric columns
    stats_df = df.describe(include="all")
    stats_text = stats_df.to_string()

    # Sample rows (first 20 for context)
    sample_rows = df.head(20).to_dict(orient="records")

    # Create a text preview for the LLM (first 50 rows, truncated)
    preview_df = df.head(50)
    data_preview = preview_df.to_string(index=False, max_colwidth=40)

    # Truncate if too large for LLM context (~8000 chars)
    if len(data_preview) > 8000:
        data_preview = data_preview[:8000] + "\n... [truncated]"

    if len(stats_text) > 3000:
        stats_text = stats_text[:3000] + "\n... [truncated]"

    return {
        "filename": filename,
        "row_count": row_count,
        "columns": columns,
        "sample_data": sample_rows,
        "statistics": stats_text,
        "data_preview": data_preview,
    }


def _parse_csv(content: bytes) -> pd.DataFrame:
    """Parse CSV bytes into a pandas DataFrame."""
    text = content.decode("utf-8", errors="replace")
    # Try to detect delimiter
    sniffer = csv.Sniffer()
    try:
        dialect = sniffer.sniff(text[:4096])
        delimiter = dialect.delimiter
    except csv.Error:
        delimiter = ","

    return pd.read_csv(io.StringIO(text), sep=delimiter, on_bad_lines="skip")


def _parse_xlsx(content: bytes) -> pd.DataFrame:
    """Parse XLSX bytes into a pandas DataFrame."""
    return pd.read_excel(io.BytesIO(content), engine="openpyxl")
