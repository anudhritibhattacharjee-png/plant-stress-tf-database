#!/usr/bin/env python3
"""Validate AlphaFold structure assets and their transcription-factor links."""

import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.database import SessionLocal
from backend.app.models import ProteinStructure, TranscriptionFactor

AF_SOURCE_ROOT = PROJECT_ROOT / "AlphaFold -20261008T053401Z-1-001"


def run_alphafold_validation() -> Dict[str, Any]:
    """Validate stored structures against available assets and linked sequences."""
    session = SessionLocal()
    results: Dict[str, Any] = {
        "status": "PASSED",
        "errors": [],
        "warnings": [],
        "checks_passed": 0,
        "metrics": {},
        "manual_review_items": [],
    }

    try:
        if not AF_SOURCE_ROOT.is_dir():
            results["errors"].append(
                f"AlphaFold source directory is missing: {AF_SOURCE_ROOT}"
            )
            results["status"] = "FAILED"
            return results

        source_files = [
            path for path in AF_SOURCE_ROOT.rglob("*")
            if path.is_file()
        ]
        pdb_source_paths = {
            path.resolve()
            for path in source_files
            if path.suffix.lower() == ".pdb"
        }
        structures: List[ProteinStructure] = session.query(ProteinStructure).all()
        results["metrics"] = {
            "source_files": len(source_files),
            "source_pdb_files": len(pdb_source_paths),
            "database_structure_records": len(structures),
            "structured_transcription_factors": len(
                {structure.tf_id for structure in structures}
            ),
        }
        results["checks_passed"] += 1

        structure_paths = set()
        suite_ranks = defaultdict(list)
        plddt_values = []
        for structure in structures:
            if not structure.pdb_file_path:
                results["errors"].append(
                    f"Structure record #{structure.id} has no PDB path"
                )
                continue

            pdb_path = (PROJECT_ROOT / structure.pdb_file_path).resolve()
            if not pdb_path.is_file():
                results["errors"].append(
                    f"Structure record #{structure.id} references missing PDB file: "
                    f"{pdb_path}"
                )
            elif pdb_path.stat().st_size == 0:
                results["errors"].append(
                    f"Structure record #{structure.id} references an empty PDB file: "
                    f"{pdb_path}"
                )
            else:
                structure_paths.add(pdb_path)

            if not pdb_path.is_relative_to(AF_SOURCE_ROOT.resolve()):
                results["errors"].append(
                    f"Structure record #{structure.id} PDB path is outside the "
                    f"AlphaFold source directory: {pdb_path}"
                )

            if structure.tf is None:
                results["errors"].append(
                    f"Structure record #{structure.id} has no associated TF"
                )
            elif structure.tf.plant is None or structure.tf.family is None:
                results["errors"].append(
                    f"Structure record #{structure.id} has a TF with missing "
                    "plant or family relationship"
                )
            elif not structure.tf.sequences:
                results["errors"].append(
                    f"Structure record #{structure.id} belongs to TF "
                    f"#{structure.tf_id}, which has no sequence record"
                )

            if structure.rank_num < 1:
                results["errors"].append(
                    f"Structure record #{structure.id} has non-positive rank "
                    f"{structure.rank_num}"
                )
            suite_ranks[(structure.tf_id, structure.model_identifier)].append(
                structure.rank_num
            )

            if structure.mean_plddt is not None:
                if not 0.0 <= structure.mean_plddt <= 100.0:
                    results["errors"].append(
                        f"Structure record #{structure.id} has out-of-range "
                        f"mean_plddt {structure.mean_plddt}"
                    )
                else:
                    plddt_values.append(structure.mean_plddt)

            for attribute in (
                "pae_image_path",
                "plddt_image_path",
                "coverage_image_path",
            ):
                relative_path = getattr(structure, attribute)
                if relative_path:
                    image_path = (PROJECT_ROOT / relative_path).resolve()
                    if not image_path.is_file():
                        results["errors"].append(
                            f"Structure record #{structure.id} references missing "
                            f"{attribute}: {image_path}"
                        )

            if pdb_path.is_file() and structure.tf is not None:
                ca_atoms = 0
                with pdb_path.open("r", encoding="utf-8", errors="replace") as pdb:
                    for line in pdb:
                        if line.startswith("ATOM  ") and line[12:16].strip() == "CA":
                            ca_atoms += 1
                sequence_lengths = {
                    sequence.sequence_length
                    for sequence in structure.tf.sequences
                    if sequence.sequence_length > 0
                }
                if ca_atoms == 0 or ca_atoms not in sequence_lengths:
                    results["errors"].append(
                        f"Structure record #{structure.id} has {ca_atoms} C-alpha "
                        f"atoms, which matches none of TF #{structure.tf_id}'s "
                        f"sequence lengths {sorted(sequence_lengths)}"
                    )

        for suite, ranks in suite_ranks.items():
            if len(ranks) != len(set(ranks)):
                results["errors"].append(
                    f"Structure suite {suite} contains duplicate ranks: {sorted(ranks)}"
                )

        missing_source_records = pdb_source_paths - structure_paths
        if missing_source_records:
            results["errors"].append(
                f"{len(missing_source_records)} source PDB file(s) have no "
                "corresponding database structure record"
            )
        untracked_database_records = structure_paths - pdb_source_paths
        if untracked_database_records:
            results["errors"].append(
                f"{len(untracked_database_records)} database PDB path(s) are not "
                "part of the source inventory"
            )
        results["checks_passed"] += 1

        # Preserve these explicit biological mappings from the Phase 5C report.
        bn_structures = [
            structure for structure in structures if structure.tf_id == 9
        ]
        if bn_structures and any(
            structure.template_homolog != "AtDOF5.8"
            or "AtDOF58_489cf" not in structure.pdb_file_path
            for structure in bn_structures
        ):
            results["errors"].append(
                "Documented BnCDF1-to-AtDOF5.8 homolog mapping is inconsistent"
            )

        mt31_structures = [
            structure for structure in structures if structure.tf_id == 31
        ]
        mt32_structures = [
            structure for structure in structures if structure.tf_id == 32
        ]
        if mt31_structures and not any(
            "MtNLP1_95155" in structure.model_identifier
            for structure in mt31_structures
        ):
            results["errors"].append(
                "Documented MtNLP1_95155 model is not associated with TF #31"
            )
        if any("MtNLP1_95155" in structure.model_identifier for structure in mt32_structures):
            results["errors"].append(
                "Documented MtNLP1_95155 model must not be assigned to TF #32"
            )

        all_tf_ids = {
            row[0]
            for row in session.query(ProteinStructure.tf_id).distinct().all()
        }
        unstructured_count = session.query(TranscriptionFactor).filter(
            ~TranscriptionFactor.id.in_(all_tf_ids)
        ).count()
        results["metrics"]["mean_plddt_available"] = len(plddt_values)
        results["metrics"]["unstructured_transcription_factors"] = unstructured_count
        results["manual_review_items"].append({
            "category": "Unmodeled curated records",
            "tf_name": f"{unstructured_count} TF record(s)",
            "reason": (
                "No structure record is currently linked to these transcription "
                "factors; this is informational and is not an error."
            ),
        })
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
    print("PHYTOSTRESS TF ATLAS — ALPHAFOLD STRUCTURE VALIDATION")
    results = run_alphafold_validation()
    print(f"Validation status: {results['status']}")
    print("Informational metrics:")
    for name, value in results["metrics"].items():
        print(f"  {name}: {value}")
    for item in results["manual_review_items"]:
        print(f"INFO [{item['category']}]: {item['reason']}")
    for warning in results["warnings"]:
        print(f"WARNING: {warning}")
    for error in results["errors"]:
        print(f"ERROR: {error}")
    if not results["errors"]:
        print("AlphaFold structure integrity checks passed.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
