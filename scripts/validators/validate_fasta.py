#!/usr/bin/env python3
"""Validate imported protein sequences against FASTA sources and TF records."""

import os
import sys
from typing import Any, Dict, List

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.app.database import SessionLocal
from backend.app.models import ProteinSequence, TranscriptionFactor

FASTA_DIR = os.path.join(
    PROJECT_ROOT,
    "FASTA sequence of TFs-20261008T053415Z-1-001",
    "FASTA sequence of TFs",
)
CANONICAL_AA = set("ACDEFGHIKLMNPQRSTVWY")


def _documented_mapping_checks(
    all_sequences: List[ProteinSequence], errors: List[str]
) -> None:
    """Retain the explicit anomaly resolutions in the Phase 5B import report."""
    expected_records = {
        "AtPLATZ2.txt": (54, 245, ">AtPLATZ2_AT1G76590", "Header generated"),
        "AtPLATZ4.txt": (55, 213, ">AtPLATZ4_AT1G32700", "Header generated"),
        "OsDOF1.txt": (12, 215, ">OsDOF1_Q9FE00", "Header generated"),
    }
    by_filename: Dict[str, List[ProteinSequence]] = {}
    for sequence in all_sequences:
        if sequence.source_filename:
            by_filename.setdefault(sequence.source_filename, []).append(sequence)

    for filename, (tf_id, length, header, status) in expected_records.items():
        records = by_filename.get(filename, [])
        if len(records) != 1:
            errors.append(
                f"Documented FASTA anomaly {filename} must resolve to one sequence record; "
                f"found {len(records)}"
            )
        elif (
            records[0].tf_id != tf_id
            or records[0].sequence_length != length
            or records[0].fasta_header != header
            or records[0].validation_status != status
        ):
            errors.append(
                f"Documented FASTA anomaly mapping does not match the import report: {filename}"
            )

    taznf = by_filename.get("TaZNF.fasta.txt", [])
    if len(taznf) != 1 or (
        taznf[0].tf_id != 2
        or taznf[0].sequence_length != 501
        or taznf[0].accession != "A0A1D5V0E4"
    ):
        errors.append("Documented TaZNF.fasta.txt accession/TF mapping is inconsistent")

    medicago_records = {
        sequence.source_filename: sequence
        for sequence in all_sequences
        if sequence.source_filename in {"MtNLP1.txt", "MtNLP1 (2).txt"}
    }
    expected_medicago = {
        "MtNLP1.txt": (31, "A0A977NVL6", 934),
        "MtNLP1 (2).txt": (32, "A0A072V3U8", 909),
    }
    for filename, (tf_id, accession, length) in expected_medicago.items():
        sequence = medicago_records.get(filename)
        if sequence is None or (
            sequence.tf_id != tf_id
            or sequence.accession != accession
            or sequence.sequence_length != length
        ):
            errors.append(
                f"Documented Medicago NLP1 disambiguation is inconsistent for {filename}"
            )

    shared_sequences = {
        "NLP7.txt": {29, 30, 34, 35},
        "OsMADS25.txt": {21, 22},
        "NLP2.txt": {28, 37},
    }
    for filename, expected_tf_ids in shared_sequences.items():
        actual_tf_ids = {
            sequence.tf_id for sequence in by_filename.get(filename, [])
        }
        if actual_tf_ids != expected_tf_ids:
            errors.append(
                f"Documented shared sequence mapping is inconsistent for {filename}: "
                f"found TF IDs {sorted(actual_tf_ids)}"
            )

    composite_sequences = {
        6: {"SlCDF1.txt", "SlCDF3.txt"},
        33: {"SlNLP1.txt", "SlNLP5.txt"},
        44: {"VOZ1.txt", "VOZ2.txt"},
    }
    for tf_id, filenames in composite_sequences.items():
        actual_filenames = {
            sequence.source_filename
            for sequence in all_sequences
            if sequence.tf_id == tf_id
        }
        if not filenames.issubset(actual_filenames):
            errors.append(
                f"Documented composite TF #{tf_id} is missing sequence associations: "
                f"{sorted(filenames - actual_filenames)}"
            )


def run_fasta_validation() -> Dict[str, Any]:
    """Validate sequence records, source-file concordance, and TF relationships."""
    session = SessionLocal()
    results: Dict[str, Any] = {
        "status": "PASSED",
        "errors": [],
        "warnings": [],
        "checks_passed": 0,
        "metrics": {},
    }

    try:
        if not os.path.isdir(FASTA_DIR):
            results["errors"].append(f"FASTA source directory is missing: {FASTA_DIR}")
            results["status"] = "FAILED"
            return results

        source_files = sorted(
            name for name in os.listdir(FASTA_DIR)
            if os.path.isfile(os.path.join(FASTA_DIR, name))
        )
        all_sequences = session.query(ProteinSequence).all()
        results["metrics"]["physical_source_files"] = len(source_files)
        results["metrics"]["database_sequence_records"] = len(all_sequences)
        results["metrics"]["distinct_transcription_factors"] = len(
            {sequence.tf_id for sequence in all_sequences}
        )

        if not source_files:
            results["errors"].append("FASTA source directory contains no files.")
        if not all_sequences:
            results["errors"].append("No protein sequence records are present.")
        results["checks_passed"] += 1

        source_names = set(source_files)
        sequences_by_filename: Dict[str, List[ProteinSequence]] = {}
        total_residues = 0
        for sequence in all_sequences:
            if not sequence.sequence:
                results["errors"].append(
                    f"Sequence record #{sequence.id} contains an empty sequence"
                )
                continue
            if sequence.tf is None:
                results["errors"].append(
                    f"Sequence record #{sequence.id} has no associated transcription factor"
                )
            elif sequence.tf.plant is None or sequence.tf.family is None:
                results["errors"].append(
                    f"Sequence record #{sequence.id} has a TF with a missing plant or family"
                )

            if not sequence.sequence.isupper():
                results["errors"].append(
                    f"Sequence record #{sequence.id} is not uppercase"
                )
            invalid = set(sequence.sequence) - CANONICAL_AA
            if invalid:
                results["errors"].append(
                    f"Sequence record #{sequence.id} contains invalid amino-acid "
                    f"characters: {''.join(sorted(invalid))}"
                )
            if sequence.sequence_length != len(sequence.sequence):
                results["errors"].append(
                    f"Sequence record #{sequence.id} length metadata is "
                    f"{sequence.sequence_length}, actual length is {len(sequence.sequence)}"
                )
            if sequence.molecular_weight is not None and sequence.molecular_weight <= 0:
                results["errors"].append(
                    f"Sequence record #{sequence.id} has invalid molecular weight "
                    f"{sequence.molecular_weight}"
                )
            if not sequence.source_filename:
                results["errors"].append(
                    f"Sequence record #{sequence.id} has no source filename"
                )
            elif sequence.source_filename not in source_names:
                results["errors"].append(
                    f"Sequence record #{sequence.id} references missing FASTA source "
                    f"{sequence.source_filename}"
                )
            else:
                sequences_by_filename.setdefault(
                    sequence.source_filename, []
                ).append(sequence)
            total_residues += sequence.sequence_length
        results["checks_passed"] += 1
        results["metrics"]["total_database_residues"] = total_residues

        for filename in source_files:
            source_path = os.path.join(FASTA_DIR, filename)
            with open(source_path, "r", encoding="utf-8", errors="replace") as source:
                lines = source.read().splitlines()
            source_sequence = "".join(
                "".join(line.split())
                for line in lines
                if not line.startswith(">")
            ).upper()
            records = sequences_by_filename.get(filename, [])
            if not records:
                results["errors"].append(
                    f"FASTA source file {filename} has no database sequence record"
                )
                continue
            for record in records:
                if record.sequence != source_sequence:
                    results["errors"].append(
                        f"Sequence record #{record.id} does not match source file {filename}"
                    )
        results["checks_passed"] += 1

        _documented_mapping_checks(all_sequences, results["errors"])
        results["checks_passed"] += 1

        if results["errors"]:
            results["status"] = "FAILED"
    except Exception as exc:
        results["status"] = "FAILED"
        results["errors"].append(f"Validation execution error: {exc}")
    finally:
        session.close()

    return results


def main() -> int:
    print("PHYTOSTRESS TF ATLAS — FASTA SEQUENCE VALIDATION")
    results = run_fasta_validation()
    print(f"Validation status: {results['status']}")
    print("Informational metrics:")
    for name, value in results["metrics"].items():
        print(f"  {name}: {value}")
    for warning in results["warnings"]:
        print(f"WARNING: {warning}")
    for error in results["errors"]:
        print(f"ERROR: {error}")
    if not results["errors"]:
        print("FASTA sequence, source concordance, and TF relationship checks passed.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
