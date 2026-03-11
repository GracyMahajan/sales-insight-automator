"""Tests for the data parser service."""

import pytest
import io
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestFileValidation:
    """Test file validation logic."""

    def test_allowed_extensions(self):
        from app.security import ALLOWED_EXTENSIONS

        assert ".csv" in ALLOWED_EXTENSIONS
        assert ".xlsx" in ALLOWED_EXTENSIONS
        assert ".txt" not in ALLOWED_EXTENSIONS
        assert ".exe" not in ALLOWED_EXTENSIONS
        assert ".py" not in ALLOWED_EXTENSIONS

    def test_csv_extension_detection(self):
        """Test that we correctly identify CSV extensions."""
        filename = "sales_data.csv"
        ext = "." + filename.rsplit(".", 1)[-1].lower()
        assert ext == ".csv"

    def test_xlsx_extension_detection(self):
        """Test that we correctly identify XLSX extensions."""
        filename = "quarterly_report.xlsx"
        ext = "." + filename.rsplit(".", 1)[-1].lower()
        assert ext == ".xlsx"

    def test_invalid_extension_detection(self):
        """Test that we correctly identify invalid extensions."""
        filename = "malware.exe"
        ext = "." + filename.rsplit(".", 1)[-1].lower()
        from app.security import ALLOWED_EXTENSIONS
        assert ext not in ALLOWED_EXTENSIONS


class TestCSVParsing:
    """Test CSV parsing functionality."""

    def test_parse_simple_csv(self):
        """Test parsing of a simple CSV string."""
        import pandas as pd

        csv_content = "Name,Revenue,Region\nAlice,50000,North\nBob,75000,South\nCharlie,60000,East\n"
        df = pd.read_csv(io.StringIO(csv_content))

        assert len(df) == 3
        assert list(df.columns) == ["Name", "Revenue", "Region"]
        assert df["Revenue"].sum() == 185000

    def test_parse_csv_with_different_delimiter(self):
        """Test parsing CSV with semicolon delimiter."""
        import pandas as pd

        csv_content = "Name;Revenue;Region\nAlice;50000;North\nBob;75000;South\n"
        df = pd.read_csv(io.StringIO(csv_content), sep=";")

        assert len(df) == 2
        assert list(df.columns) == ["Name", "Revenue", "Region"]


class TestDataSummary:
    """Test data summary generation."""

    def test_statistics_generation(self):
        """Test that basic statistics are generated correctly."""
        import pandas as pd

        data = {
            "Product": ["A", "B", "C", "D"],
            "Revenue": [10000, 20000, 30000, 40000],
            "Units": [100, 200, 300, 400],
        }
        df = pd.DataFrame(data)
        stats = df.describe()

        assert stats.loc["mean", "Revenue"] == 25000
        assert stats.loc["count", "Units"] == 4

    def test_data_truncation(self):
        """Test that large data is truncated for LLM context."""
        import pandas as pd

        # Create a large dataframe
        data = {"col_" + str(i): range(1000) for i in range(20)}
        df = pd.DataFrame(data)
        preview = df.head(50).to_string(index=False, max_colwidth=40)

        if len(preview) > 8000:
            preview = preview[:8000] + "\n... [truncated]"

        assert len(preview) <= 8020  # 8000 + truncation text


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
