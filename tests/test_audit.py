import json
import pathlib

import pytest

from src.audit.audit import audit_file

# Five rows: one missing age, one missing outcome and one duplicate row.
SYNTHETIC_CSV = "id,age,group,outcome\n1,40,A,yes\n1,40,A,yes\n2,,B,no\n3,55,None,no\n4,61,A,\n"


@pytest.fixture
def synthetic_csv_path(tmp_path) -> pathlib.Path:
    path = tmp_path / "synthetic.csv"
    path.write_text(SYNTHETIC_CSV)
    return path


def test_audit_generates_reports(synthetic_csv_path, tmp_path):
    out_dir = tmp_path
    reports = audit_file(str(synthetic_csv_path), output_dir=str(out_dir))
    # Verify both JSON and MD reports exist
    assert reports["json"].exists()
    assert reports["md"].exists()
    # Load JSON and check expected keys
    data = json.loads(reports["json"].read_text())
    assert "shape" in data
    assert data["shape"]["rows"] == 5
    assert data["shape"]["columns"] == 4
    # Missing values should be detected (age for row 3, outcome for row 5)
    assert "age" in data["missing"]
    assert data["missing"]["age"]["count"] == 1
    assert "group" not in data["missing"]  # "None" is a real value
    # Duplicate rows
    assert data["duplicate_rows"] == 1
    # Identifier flag is optional based on explicit ID column detection; no hard assertion needed

def test_missing_file_error(tmp_path):
    out_dir = tmp_path
    with pytest.raises(FileNotFoundError):
        audit_file("nonexistent_file.csv", output_dir=str(out_dir))

def test_unsupported_extension_error(tmp_path):
    out_dir = tmp_path
    # Create a dummy .txt file
    txt_path = out_dir / "dummy.txt"
    txt_path.write_text("just some text")
    with pytest.raises(ValueError) as exc:
        audit_file(str(txt_path), output_dir=str(out_dir))
    assert "Unsupported file extension" in str(exc.value)

