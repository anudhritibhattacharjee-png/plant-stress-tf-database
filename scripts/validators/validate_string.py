#!/usr/bin/env python3
"""Read-only integrity validation for STRING/FunCoup interaction records."""

import argparse
import math
import os
import sqlite3
import sys
from pathlib import Path
from typing import Dict, List, Optional, Union

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy.engine import make_url

from backend.app.config import settings

DB_PATH = Path(make_url(settings.DATABASE_URL).database).resolve()
STRING_ARCHIVE = PROJECT_ROOT / "STRING database information-20261008T053421Z-1-001"
CYTOSCAPE_ARCHIVE = PROJECT_ROOT / "Cytoscape protein interactions-20261008T053406Z-1-001"


def _count_files(directory: Path) -> int:
    return sum(1 for path in directory.rglob("*") if path.is_file()) if directory.is_dir() else 0


def _score_in_range(score: object) -> bool:
    return (
        isinstance(score, (int, float))
        and math.isfinite(score)
        and 0.0 <= score <= 1.0
    )


def run_validation(db_path: Optional[Union[str, Path]] = None) -> bool:
    """Validate focal TFs, partner fields, scores, FKs, and referenced images."""
    database_path = Path(db_path).resolve() if db_path else DB_PATH
    if not database_path.is_file():
        print(f"ERROR: Database file not found: {database_path}")
        return False

    connection = None
    errors: List[str] = []
    try:
        connection = sqlite3.connect(database_path.as_uri() + "?mode=ro", uri=True)
        connection.row_factory = sqlite3.Row
        tables = {
            row["name"]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' "
                "AND name NOT LIKE 'sqlite_%'"
            )
        }
        required_tables = {"protein_interactions", "transcription_factors"}
        missing_tables = required_tables - tables
        if missing_tables:
            print(f"ERROR: Required table(s) missing: {', '.join(sorted(missing_tables))}")
            return False

        table_counts = {
            table: connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
            for table in sorted(tables)
        }
        interactions = connection.execute(
            """
            SELECT id, tf_id, partner_name, combined_score,
                   experimental_score, database_score, textmining_score,
                   coexpression_score, source_database, source_file,
                   string_image_path, cytoscape_image_path
            FROM protein_interactions
            """
        ).fetchall()
        if not interactions:
            errors.append("No protein interaction records are present to validate.")

        foreign_key_errors = connection.execute("PRAGMA foreign_key_check").fetchall()
        for violation in foreign_key_errors:
            errors.append(
                f"Foreign-key violation in {violation[0]} row {violation[1]} "
                f"referencing {violation[2]}"
            )

        source_counts: Dict[str, int] = {}
        scores: List[float] = []
        image_reference_count = 0
        missing_images = []
        tf_ids = {
            row[0]
            for row in connection.execute("SELECT id FROM transcription_factors")
        }

        for row in interactions:
            record_id = row["id"]
            if row["tf_id"] not in tf_ids:
                errors.append(
                    f"Interaction #{record_id} references missing focal TF #{row['tf_id']}"
                )
            if not row["partner_name"] or not row["partner_name"].strip():
                errors.append(f"Interaction #{record_id} has no partner name")
            if not row["source_database"] or not row["source_database"].strip():
                errors.append(f"Interaction #{record_id} has no source database")
            else:
                source_counts[row["source_database"]] = (
                    source_counts.get(row["source_database"], 0) + 1
                )

            combined_score = row["combined_score"]
            if not _score_in_range(combined_score):
                errors.append(
                    f"Interaction #{record_id} has combined_score outside [0, 1]: "
                    f"{combined_score}"
                )
            else:
                scores.append(combined_score)

            for score_column in (
                "experimental_score",
                "database_score",
                "textmining_score",
                "coexpression_score",
            ):
                score = row[score_column]
                if score is not None and not _score_in_range(score):
                    errors.append(
                        f"Interaction #{record_id} has {score_column} outside [0, 1]: "
                        f"{score}"
                    )

            for column in ("string_image_path", "cytoscape_image_path"):
                relative_path = row[column]
                if relative_path:
                    image_reference_count += 1
                    image_path = (PROJECT_ROOT / relative_path).resolve()
                    if not image_path.is_file():
                        missing_images.append((record_id, column, image_path))

        for record_id, column, path in missing_images:
            errors.append(
                f"Interaction #{record_id} references missing {column}: {path}"
            )

        print("STRING/FunCoup interaction validation (read-only)")
        print(f"Database: {database_path}")
        print(f"Interaction records: {len(interactions)}")
        print(f"Focal transcription factors: {len({row['tf_id'] for row in interactions})}")
        print(f"Source database breakdown: {source_counts}")
        print(
            "Combined confidence score range: "
            f"{min(scores) if scores else 'n/a'} – {max(scores) if scores else 'n/a'}"
        )
        print(f"Linked image paths checked: {image_reference_count}")
        print(f"Missing image files: {len(missing_images)}")
        print("Database table counts (informational):")
        for table, count in table_counts.items():
            print(f"  {table:<32} {count}")
        print(
            "Source archive files (informational): "
            f"STRING={_count_files(STRING_ARCHIVE)}, "
            f"Cytoscape={_count_files(CYTOSCAPE_ARCHIVE)}"
        )

        if errors:
            print(f"VALIDATION FAILED ({len(errors)} error(s))")
            for error in errors:
                print(f"  ERROR: {error}")
            return False

        print("All interaction integrity checks passed.")
        return True
    except (sqlite3.Error, OSError, ValueError) as exc:
        print(f"ERROR: Validation could not complete: {exc}")
        return False
    finally:
        if connection is not None:
            connection.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--database",
        type=Path,
        default=DB_PATH,
        help="SQLite database to inspect (opened read-only)",
    )
    args = parser.parse_args()
    return 0 if run_validation(args.database) else 1


if __name__ == "__main__":
    sys.exit(main())
