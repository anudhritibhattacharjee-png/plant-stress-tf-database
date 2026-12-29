#!/usr/bin/env python3
"""Validate cross-table integrity and curated-source concordance."""

import json
import os
import sys
from typing import Any, Dict

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from sqlalchemy import func, text

from backend.app.database import Base, SessionLocal
from backend.app.models import (
    ImportAudit,
    TranscriptionFactor,
)

SOURCE_JSON = os.path.join(PROJECT_ROOT, "data", "raw", "prototype_63_records.json")


def validate_database() -> Dict[str, Any]:
    """Run database-wide relational checks and compare curated TF source rows."""
    session = SessionLocal()
    results: Dict[str, Any] = {
        "status": "PASSED",
        "errors": [],
        "warnings": [],
        "table_counts": {},
        "concordance_checked": 0,
        "concordance_passed": 0,
    }

    try:
        results["table_counts"] = {
            table.name: session.query(func.count()).select_from(table).scalar()
            for table in Base.metadata.sorted_tables
        }

        if session.bind.dialect.name == "sqlite":
            foreign_key_errors = session.execute(text("PRAGMA foreign_key_check")).all()
            for table_name, rowid, parent, fk_index in foreign_key_errors:
                results["errors"].append(
                    f"Foreign-key violation in {table_name} row {rowid}: "
                    f"references {parent} (constraint {fk_index})"
                )

        transcription_factors = session.query(TranscriptionFactor).all()
        for tf in transcription_factors:
            if tf.family is None:
                results["errors"].append(
                    f"TF ID #{tf.id} ({tf.tf_name}) has no valid family relationship"
                )
            if tf.plant is None:
                results["errors"].append(
                    f"TF ID #{tf.id} ({tf.tf_name}) has no valid plant relationship"
                )
            if not tf.papers:
                results["errors"].append(
                    f"TF ID #{tf.id} ({tf.tf_name}) has no research-paper association"
                )
            if not tf.stresses:
                results["errors"].append(
                    f"TF ID #{tf.id} ({tf.tf_name}) has no stress-condition association"
                )

        if not session.query(ImportAudit.id).first():
            results["warnings"].append("No import audit records are present.")

        if not os.path.isfile(SOURCE_JSON):
            results["errors"].append(f"Curated source JSON is missing: {SOURCE_JSON}")
        else:
            with open(SOURCE_JSON, "r", encoding="utf-8") as source_file:
                source_records = json.load(source_file)
            if not isinstance(source_records, list):
                raise ValueError("Curated source JSON must contain a list of records")

            source_indices = set()
            database_rows = {
                tf.source_row_index: tf
                for tf in transcription_factors
                if tf.source_row_index is not None
            }
            results["concordance_checked"] = len(source_records)

            for source_index, record in enumerate(source_records, start=1):
                source_indices.add(source_index)
                tf = database_rows.get(source_index)
                if tf is None:
                    results["errors"].append(
                        f"Curated source record #{source_index} has no matching database TF"
                    )
                    continue

                row_valid = True
                source_name = record.get("TF / TF family", "").strip()
                if tf.tf_name != source_name:
                    results["errors"].append(
                        f"Record #{source_index} TF name mismatch: "
                        f"source '{source_name}', database '{tf.tf_name}'"
                    )
                    row_valid = False

                source_stress = record.get("Stress condition", "").strip()
                if tf.raw_stress != source_stress:
                    results["errors"].append(
                        f"Record #{source_index} raw stress mismatch: "
                        f"source '{source_stress}', database '{tf.raw_stress}'"
                    )
                    row_valid = False

                identifier = record.get(
                    "Uniprot Accession ID/Valid Gene ID", ""
                ).strip()
                uncertain = (
                    "not verified" in identifier.lower()
                    or "not sure" in identifier.lower()
                    or not identifier
                )
                if uncertain and tf.is_verified:
                    results["errors"].append(
                        f"Record #{source_index} ({tf.tf_name}) has an uncertain "
                        "source identifier but is marked verified"
                    )
                    row_valid = False

                if row_valid:
                    results["concordance_passed"] += 1

            unmatched_database_rows = set(database_rows) - source_indices
            for source_index in sorted(unmatched_database_rows):
                results["errors"].append(
                    f"Database TF source row #{source_index} has no curated JSON record"
                )

            missing_indices = [
                tf.id
                for tf in transcription_factors
                if tf.source_row_index is None
            ]
            for tf_id in missing_indices:
                results["errors"].append(
                    f"TF ID #{tf_id} has no source_row_index for curated-source concordance"
                )

        if results["errors"]:
            results["status"] = "FAILED"
    except Exception as exc:
        results["status"] = "FAILED"
        results["errors"].append(f"Validation execution error: {exc}")
    finally:
        session.close()

    return results


def main() -> int:
    print("Running database-wide integrity and curated-source validation...")
    result = validate_database()
    print(f"\nValidation status: {result['status']}")
    print("Database table counts (informational):")
    for table_name, count in sorted(result["table_counts"].items()):
        print(f"  {table_name:<32} {count}")
    print(
        "Curated-source concordance: "
        f"{result['concordance_passed']}/{result['concordance_checked']} records"
    )
    for warning in result["warnings"]:
        print(f"WARNING: {warning}")
    for error in result["errors"]:
        print(f"ERROR: {error}")
    if not result["errors"]:
        print("Database integrity and source concordance checks passed.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
