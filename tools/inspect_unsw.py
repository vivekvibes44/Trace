"""Read-only, streaming inspection for Trace's CSV and Parquet datasets."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Iterable

import pyarrow.parquet as pq

REQUIRED_SEMANTIC_COLUMNS = {
    "attack_category": ("attack_cat",),
    "label": ("label", "Label"),
}
OPTIONAL_NETWORK_COLUMNS = {
    "source_ip": ("source_ip", "srcip", "src_ip"),
    "destination_ip": ("destination_ip", "dstip", "dst_ip"),
    "source_port": ("source_port", "sport", "src_port"),
    "destination_port": ("destination_port", "dsport", "dst_port"),
}
PREPROCESSING_VERSION = "phase1.1-v1"


@dataclass
class InspectionResult:
    dataset_name: str
    version: str
    relative_path: str
    filename: str
    format: str
    file_size_bytes: int
    sha256: str
    encoding: str | None
    delimiter: str | None
    columns: list[str]
    source_columns: list[str]
    header_warnings: list[str]
    column_count: int
    inferred_types: dict[str, str]
    required_columns: dict[str, bool]
    semantic_columns: dict[str, str | None]
    network_identity_fields: dict[str, str | None]
    row_count: int = 0
    malformed_row_count: int = 0
    malformed_rows: list[dict[str, str | int]] = field(default_factory=list)
    empty_fields: dict[str, int] = field(default_factory=dict)
    label_counts: dict[str, int] = field(default_factory=dict)
    attack_category_counts: dict[str, int] = field(default_factory=dict)
    duplicate_rows_within_file: int = 0
    split_status: str = "not_created"
    train: None = None
    validation: None = None
    test: None = None
    split_notes: str = (
        "Official train/test files are inspected as supplied; validation boundaries "
        "will be created in Phase 2."
    )
    preprocessing_version: str = PREPROCESSING_VERSION


class InspectionError(RuntimeError):
    """Raised when a file cannot be safely inspected."""


def _canonical_row(row: list[Any]) -> bytes:
    return json.dumps(
        row, ensure_ascii=False, separators=(",", ":"), default=str, allow_nan=True
    ).encode("utf-8")


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _infer_type(values: list[str]) -> str:
    nonempty = [value.strip() for value in values if value.strip()]
    if not nonempty:
        return "empty"
    if all(_is_int(value) for value in nonempty):
        return "integer"
    if all(_is_float(value) for value in nonempty):
        return "number"
    return "string"


def _is_int(value: str) -> bool:
    try:
        int(value)
    except ValueError:
        return False
    return True


def _is_float(value: str) -> bool:
    try:
        float(value)
    except ValueError:
        return False
    return True


def _semantic_columns(columns: list[str], path: Path) -> tuple[dict[str, bool], dict[str, str | None]]:
    resolved = {
        semantic: next((name for name in aliases if name in columns), None)
        for semantic, aliases in REQUIRED_SEMANTIC_COLUMNS.items()
    }
    missing = [semantic for semantic, name in resolved.items() if semantic == "label" and name is None]
    if missing:
        raise InspectionError(f"{path}: missing required columns: {', '.join(missing)}")
    return {semantic: name is not None for semantic, name in resolved.items()}, resolved


def _network_columns(columns: list[str]) -> dict[str, str | None]:
    return {
        semantic: next((candidate for candidate in candidates if candidate in columns), None)
        for semantic, candidates in OPTIONAL_NETWORK_COLUMNS.items()
    }


def _new_result(
    path: Path,
    *,
    dataset_name: str,
    version: str,
    relative_path: str | None,
    file_format: str,
    encoding: str | None,
    delimiter: str | None,
    columns: list[str],
    source_columns: list[str],
    header_warnings: list[str],
    inferred_types: dict[str, str],
) -> InspectionResult:
    required, semantic = _semantic_columns(columns, path)
    return InspectionResult(
        dataset_name=dataset_name,
        version=version,
        relative_path=relative_path or path.as_posix(),
        filename=path.name,
        format=file_format,
        file_size_bytes=path.stat().st_size,
        sha256=_file_sha256(path),
        encoding=encoding,
        delimiter=delimiter,
        columns=columns,
        source_columns=source_columns,
        header_warnings=header_warnings,
        column_count=len(columns),
        inferred_types=inferred_types,
        required_columns=required,
        semantic_columns=semantic,
        network_identity_fields=_network_columns(columns),
        empty_fields={name: 0 for name in columns},
    )


def _detect_delimiter(sample: str) -> str:
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except csv.Error:
        return ","


def _iter_csv_rows(path: Path, encoding: str, delimiter: str) -> Iterable[tuple[int, list[str]]]:
    with path.open("r", encoding=encoding, newline="") as handle:
        reader = csv.reader(handle, delimiter=delimiter, strict=True)
        next(reader)
        for row in reader:
            yield reader.line_num, row


def _inspect_csv(path: Path, *, dataset_name: str, version: str, relative_path: str | None) -> InspectionResult:
    raw_sample = path.read_bytes()[:64 * 1024]
    encoding = "utf-8-sig" if raw_sample.startswith(b"\xef\xbb\xbf") else "utf-8"
    try:
        sample = raw_sample.decode(encoding)
        delimiter = _detect_delimiter(sample)
        with path.open("r", encoding=encoding, newline="") as handle:
            reader = csv.reader(handle, delimiter=delimiter, strict=True)
            header = [cell.strip() for cell in next(reader)]
    except (UnicodeDecodeError, csv.Error, StopIteration) as exc:
        raise InspectionError(f"{path}: unable to read a valid CSV header: {exc}") from exc
    if not header or any(not name for name in header):
        raise InspectionError(f"{path}: header contains an empty column name")
    source_header = list(header)
    warnings: list[str] = []
    seen: Counter[str] = Counter()
    unique_header: list[str] = []
    for name in header:
        seen[name] += 1
        unique_header.append(name if seen[name] == 1 else f"{name}__{seen[name]}")
    if len(unique_header) != len(set(header)):
        warnings.append("Duplicate header names were disambiguated with stable __N suffixes.")
    header = unique_header
    result = _new_result(
        path, dataset_name=dataset_name, version=version, relative_path=relative_path,
        file_format="csv", encoding=encoding, delimiter=delimiter, columns=header,
        source_columns=source_header, header_warnings=warnings, inferred_types={}
    )
    values: dict[str, list[str]] = {name: [] for name in header}
    hashes: set[bytes] = set()
    labels: Counter[str] = Counter()
    categories: Counter[str] = Counter()
    label_column = result.semantic_columns["label"]
    if label_column is None:
        raise InspectionError(f"{path}: missing required label column")
    label_index = header.index(label_column)
    category_column = result.semantic_columns["attack_category"]
    category_index = header.index(category_column) if category_column else None
    try:
        for line_number, row in _iter_csv_rows(path, encoding, delimiter):
            if len(row) != len(header):
                result.malformed_row_count += 1
                result.malformed_rows.append({"line": line_number, "error": f"expected {len(header)} fields, got {len(row)}"})
                continue
            result.row_count += 1
            for name, value in zip(header, row, strict=True):
                if len(values[name]) < 1000:
                    values[name].append(value)
                if not value.strip():
                    result.empty_fields[name] += 1
            labels[row[label_index].strip()] += 1
            if category_index is not None:
                categories[row[category_index].strip() or "<empty>"] += 1
            digest = hashlib.sha256(_canonical_row(row)).digest()
            if digest in hashes:
                result.duplicate_rows_within_file += 1
            hashes.add(digest)
    except csv.Error as exc:
        result.malformed_row_count += 1
        result.malformed_rows.append({"line": 0, "error": f"unrecoverable CSV error: {exc}"})
        raise InspectionError(f"{path}: unrecoverable CSV structure: {exc}") from exc
    result.label_counts = dict(labels)
    result.attack_category_counts = dict(categories)
    result.inferred_types = {name: _infer_type(sampled) for name, sampled in values.items()}
    return result


def _inspect_parquet(path: Path, *, dataset_name: str, version: str, relative_path: str | None) -> InspectionResult:
    try:
        parquet = pq.ParquetFile(path)
        schema = parquet.schema_arrow
    except Exception as exc:
        raise InspectionError(f"{path}: unable to open Parquet file: {exc}") from exc
    columns = schema.names
    result = _new_result(
        path, dataset_name=dataset_name, version=version, relative_path=relative_path,
        file_format="parquet", encoding=None, delimiter=None, columns=columns,
        source_columns=columns, header_warnings=[],
        inferred_types={field.name: str(field.type) for field in schema}
    )
    hashes: set[bytes] = set()
    labels: Counter[str] = Counter()
    categories: Counter[str] = Counter()
    label_column = result.semantic_columns["label"]
    category_column = result.semantic_columns["attack_category"]
    try:
        for batch in parquet.iter_batches():
            names = batch.schema.names
            for name, array in zip(names, batch.columns, strict=True):
                result.empty_fields[name] += array.null_count
            for row in batch.to_pylist():
                result.row_count += 1
                labels[str(row[label_column])] += 1
                if category_column:
                    categories[str(row[category_column]) or "<empty>"] += 1
                digest = hashlib.sha256(_canonical_row([row[name] for name in names])).digest()
                if digest in hashes:
                    result.duplicate_rows_within_file += 1
                hashes.add(digest)
    except Exception as exc:
        result.malformed_row_count += 1
        result.malformed_rows.append({"line": 0, "error": f"unreadable Parquet batch: {exc}"})
        raise InspectionError(f"{path}: unreadable Parquet batch: {exc}") from exc
    result.label_counts = dict(labels)
    result.attack_category_counts = dict(categories)
    return result


def inspect_file(path: Path, *, dataset_name: str = "dataset", version: str = "unknown", relative_path: str | None = None) -> InspectionResult:
    if not path.is_file():
        raise InspectionError(f"Input file does not exist: {path}")
    if path.suffix.lower() == ".csv":
        return _inspect_csv(path, dataset_name=dataset_name, version=version, relative_path=relative_path)
    if path.suffix.lower() == ".parquet":
        return _inspect_parquet(path, dataset_name=dataset_name, version=version, relative_path=relative_path)
    raise InspectionError(f"{path}: unsupported format; expected .csv or .parquet")


def _iter_row_hashes(result: InspectionResult) -> Iterable[bytes]:
    path = Path(result.relative_path)
    if result.format == "csv":
        for _, row in _iter_csv_rows(path, result.encoding or "utf-8", result.delimiter or ","):
            if len(row) == result.column_count:
                yield hashlib.sha256(_canonical_row(row)).digest()
        return
    parquet = pq.ParquetFile(path)
    for batch in parquet.iter_batches():
        names = batch.schema.names
        for row in batch.to_pylist():
            yield hashlib.sha256(_canonical_row([row[name] for name in names])).digest()


def combined_result(results: list[InspectionResult]) -> dict:
    if not results:
        raise ValueError("At least one inspection result is required")
    schemas = [tuple(result.columns) for result in results]
    compatible = all(schema == schemas[0] for schema in schemas[1:])
    all_hashes: set[bytes] = set()
    across = 0
    for result in results:
        file_hashes: set[bytes] = set()
        for digest in _iter_row_hashes(result):
            if digest in all_hashes and digest not in file_hashes:
                across += 1
            all_hashes.add(digest)
            file_hashes.add(digest)
    return {
        "dataset_name": results[0].dataset_name,
        "version": results[0].version,
        "files": [asdict(result) for result in results],
        "schema_compatible": compatible,
        "columns": list(schemas[0]) if compatible else sorted({column for result in results for column in result.columns}),
        "row_count": sum(result.row_count for result in results),
        "malformed_row_count": sum(result.malformed_row_count for result in results),
        "duplicate_rows_within_file": sum(result.duplicate_rows_within_file for result in results),
        "duplicate_rows_across_files": across,
        "split_status": "not_created", "train": None, "validation": None, "test": None,
        "split_notes": "Official train/test files detected; validation split will be created in Phase 2.",
        "preprocessing_version": PREPROCESSING_VERSION,
    }


def write_manifest(value: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_report(value: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Dataset inspection: {value['dataset_name']}", "",
        f"Generated at: `{datetime.now(UTC).isoformat()}`", "", "## Summary", "",
        f"- Rows: {value.get('row_count', 'see per-file results')}",
        f"- Schema compatible: `{value.get('schema_compatible', True)}`",
        f"- Preprocessing version: `{value['preprocessing_version']}`",
        f"- Split status: `{value['split_status']}`", "", "## Files", "",
        "| File | Format | Rows | Columns | SHA-256 | Duplicates within file |",
        "|---|---|---:|---:|---|---:|",
    ]
    for item in value.get("files", [value]):
        lines.append(f"| `{item['filename']}` | {item['format']} | {item['row_count']} | {item['column_count']} | `{item['sha256']}` | {item['duplicate_rows_within_file']} |")
    lines.extend(["", "## Duplicate accounting", "", f"- Duplicates within files: {value.get('duplicate_rows_within_file', 0)}", f"- Duplicates across files: {value.get('duplicate_rows_across_files', 0)}", "", "## Split status", "", "No train, validation, or test boundaries were created in Phase 1."])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--dataset-name", default="dataset")
    parser.add_argument("--version", default="unknown")
    parser.add_argument("--manifest-dir", type=Path, default=Path("data/manifests"))
    parser.add_argument("--report-dir", type=Path, default=Path("data/processed/reports"))
    args = parser.parse_args(argv)
    results: list[InspectionResult] = []
    try:
        for path in args.files:
            result = inspect_file(path, dataset_name=args.dataset_name, version=args.version, relative_path=path.as_posix())
            results.append(result)
            write_manifest(asdict(result), args.manifest_dir / f"{path.stem.lower().replace('-', '_')}.json")
        combined = combined_result(results)
        write_manifest(combined, args.manifest_dir / f"{args.dataset_name}_combined.json")
        write_report(combined, args.report_dir / f"{args.dataset_name}_combined.md")
        for result in results:
            write_report(asdict(result), args.report_dir / f"{Path(result.filename).stem}.md")
    except InspectionError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
