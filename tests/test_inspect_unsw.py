import json
import unittest
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from tools.inspect_unsw import InspectionError, combined_result, inspect_file, write_manifest


HEADER = "dur,proto,service,state,attack_cat,label\n"
ROW_A = "0.1,tcp,http,FIN,Normal,0\n"
ROW_B = "0.2,tcp,-,CON,Exploits,1\n"


def make_csv(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


def test_inspects_actual_header_and_optional_network_fields(tmp_path):
    path = make_csv(tmp_path / "training.csv", HEADER + ROW_A + ROW_B + ROW_B)

    result = inspect_file(path)

    assert result.column_count == 6
    assert result.required_columns == {"attack_category": True, "label": True}
    assert all(value is None for value in result.network_identity_fields.values())
    assert result.row_count == 3
    assert result.label_counts == {"0": 1, "1": 2}
    assert result.attack_category_counts == {"Normal": 1, "Exploits": 2}
    assert result.duplicate_rows_within_file == 1


def test_rejects_headerless_file(tmp_path):
    path = make_csv(tmp_path / "headerless.csv", ROW_A)

    with unittest.TestCase().assertRaisesRegex(InspectionError, "missing required columns"):
        inspect_file(path)


def test_counts_malformed_field_count_and_empty_values(tmp_path):
    path = make_csv(tmp_path / "bad.csv", HEADER + ROW_A + "3,broken\n")

    result = inspect_file(path)

    assert result.row_count == 1
    assert result.malformed_row_count == 1
    assert result.malformed_rows[0]["line"] == 3


def test_unrecoverable_csv_error_is_not_silently_skipped(tmp_path):
    path = make_csv(tmp_path / "quoted.csv", HEADER + '1,"unterminated\n')

    with unittest.TestCase().assertRaisesRegex(InspectionError, "unrecoverable CSV structure"):
        inspect_file(path)


def test_manifest_serialization_is_stable(tmp_path):
    path = make_csv(tmp_path / "training.csv", HEADER + ROW_A)
    result = inspect_file(path)
    output = tmp_path / "manifest.json"

    write_manifest(result.__dict__, output)
    first = output.read_bytes()
    write_manifest(result.__dict__, output)

    assert output.read_bytes() == first
    assert "generated_at" not in json.loads(first)


def test_combined_reports_within_file_and_across_file_duplicates(tmp_path):
    first = inspect_file(make_csv(tmp_path / "train.csv", HEADER + ROW_A + ROW_B))
    second = inspect_file(make_csv(tmp_path / "test.csv", HEADER + ROW_B + ROW_B))

    combined = combined_result([first, second])

    assert combined["duplicate_rows_within_file"] == 1
    assert combined["duplicate_rows_across_files"] == 1


def test_inspects_parquet_with_label_and_no_attack_category(tmp_path):
    path = tmp_path / "cicids.parquet"
    pq.write_table(
        pa.table(
            {
                "duration": pa.array([1.0, 2.0]),
                "Label": pa.array(["BENIGN", "DDoS"]),
            }
        ),
        path,
    )

    result = inspect_file(path, dataset_name="cicids2017")

    assert result.format == "parquet"
    assert result.row_count == 2
    assert result.required_columns == {"attack_category": False, "label": True}
    assert result.semantic_columns == {"attack_category": None, "label": "Label"}
    assert result.label_counts == {"BENIGN": 1, "DDoS": 1}
