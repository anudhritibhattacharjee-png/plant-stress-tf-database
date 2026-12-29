import shutil
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from backend.app.database import engine as application_engine
from scripts.validators import validate_alphafold, validate_data, validate_fasta, validate_string

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ACTIVE_DATABASE_PATH = PROJECT_ROOT / "phytostress.db"


def _copy_database(source: Path, destination: Path) -> None:
    shutil.copy2(source, destination)


def test_all_validators_pass_against_isolated_database():
    assert validate_data.validate_database()["status"] == "PASSED"
    assert validate_fasta.run_fasta_validation()["status"] == "PASSED"
    assert validate_alphafold.run_alphafold_validation()["status"] == "PASSED"
    assert validate_string.run_validation(application_engine.url.database)


@pytest.mark.parametrize(
    ("validator", "table", "column", "sql_expression", "error_text"),
    [
        (
            validate_data,
            "protein_sequences",
            "tf_id",
            "-1",
            "Foreign-key violation",
        ),
        (
            validate_fasta,
            "protein_sequences",
            "sequence_length",
            "sequence_length + 1",
            "length metadata",
        ),
        (
            validate_alphafold,
            "protein_structures",
            "mean_plddt",
            "101",
            "out-of-range mean_plddt",
        ),
    ],
)
def test_orm_validators_detect_corruption_in_isolated_copy(
    tmp_path, monkeypatch, validator, table, column, sql_expression, error_text
):
    database_path = tmp_path / "corrupt-validation-copy.db"
    _copy_database(ACTIVE_DATABASE_PATH, database_path)

    raw_engine = create_engine(
        URL.create("sqlite", database=str(database_path)),
        connect_args={"check_same_thread": False},
    )
    try:
        with raw_engine.begin() as connection:
            connection.exec_driver_sql(
                f"UPDATE {table} SET {column} = {sql_expression} "
                f"WHERE id = (SELECT MIN(id) FROM {table})"
            )

        monkeypatch.setattr(
            validator,
            "SessionLocal",
            sessionmaker(autocommit=False, autoflush=False, bind=raw_engine),
        )
        if validator is validate_data:
            result = validator.validate_database()
            errors = result["errors"]
        elif validator is validate_fasta:
            result = validator.run_fasta_validation()
            errors = result["errors"]
        else:
            result = validator.run_alphafold_validation()
            errors = result["errors"]
        assert any(error_text in error for error in errors)
    finally:
        raw_engine.dispose()


def test_string_validator_detects_invalid_score_in_isolated_copy(tmp_path):
    database_path = tmp_path / "corrupt-interaction-copy.db"
    _copy_database(ACTIVE_DATABASE_PATH, database_path)
    raw_engine = create_engine(
        URL.create("sqlite", database=str(database_path)),
        connect_args={"check_same_thread": False},
    )
    try:
        with raw_engine.begin() as connection:
            connection.exec_driver_sql(
                "UPDATE protein_interactions SET combined_score = 'not-a-score' "
                "WHERE id = (SELECT MIN(id) FROM protein_interactions)"
            )
        assert not validate_string.run_validation(database_path)
    finally:
        raw_engine.dispose()
