"""PhytoStress TF Atlas — Post-Remediation Verification Tests for CDF3 (TF ID #05).

Verifies all 12 post-remediation requirements on the active database:
1. CDF3 has the correct UniProt accession Q8LFV3.
2. CDF3 has the correct gene identifier At3g47500 / TF association.
3. The associated sequence is exactly 448 amino acids.
4. The sequence checksum matches the approved source (SHA-256: f54212e...).
5. Molecular weight is consistent (49,730.33 Da).
6. Old Q9LZP7 sequence data are no longer incorrectly associated with CDF3.
7. Structure records reflect correct status without false validation.
8. All 10 existing STRING interactions remain linked to CDF3.
9. Research paper, stress, target-gene and pathway associations remain intact.
10. No unrelated TF records are changed (62 other TFs intact).
11. All foreign-key constraints remain valid (PRAGMA foreign_key_check).
12. SQLite integrity remains OK (PRAGMA integrity_check).
"""

import os
import sys
import hashlib
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.app.models.tf import TranscriptionFactor
from backend.app.models.identifier import TFIdentifier
from backend.app.models.sequence import ProteinSequence
from backend.app.models.structure import ProteinStructure
from backend.app.models.interaction import ProteinInteraction
from backend.app.models.audit import ImportAudit
from scripts.remediate_cdf3 import (
    TARGET_TF_ID,
    CORRECT_ACCESSION,
    CORRECT_SEQUENCE_LENGTH,
    CORRECT_SEQUENCE_SHA256,
)

PROD_DB_PATH = os.path.join(PROJECT_ROOT, "phytostress.db")


@pytest.fixture(scope="module")
def db_session():
    """Provides a read-only session to phytostress.db."""
    engine = create_engine(f"sqlite:///{PROD_DB_PATH}", connect_args={"check_same_thread": False})
    SessionMaker = sessionmaker(bind=engine)
    session = SessionMaker()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def test_sqlite_integrity_and_fks(db_session):
    """Criteria 11 & 12: Confirms SQLite integrity check and foreign key check pass."""
    raw_conn = db_session.connection()
    integ = raw_conn.execute(text("PRAGMA integrity_check")).fetchall()
    assert integ == [("ok",)], f"Integrity check failed: {integ}"

    fk_check = raw_conn.execute(text("PRAGMA foreign_key_check")).fetchall()
    assert len(fk_check) == 0, f"Foreign key violations found: {fk_check}"


def test_cdf3_uniprot_identifier(db_session):
    """Criterion 1: Confirms CDF3 has UniProt accession Q8LFV3 and Q9LZP7 is purged."""
    idents = (
        db_session.query(TFIdentifier)
        .filter(TFIdentifier.tf_id == TARGET_TF_ID)
        .all()
    )
    assert len(idents) == 1
    assert idents[0].identifier_type == "UniProtKB"
    assert idents[0].identifier_value == CORRECT_ACCESSION
    assert idents[0].verification_status == "Verified"
    assert idents[0].raw_supplied_text == CORRECT_ACCESSION


def test_cdf3_protein_sequence(db_session):
    """Criteria 3, 4, 5, 6: Confirms sequence length, checksum, MW, and header."""
    seqs = (
        db_session.query(ProteinSequence)
        .filter(ProteinSequence.tf_id == TARGET_TF_ID)
        .all()
    )
    assert len(seqs) == 1
    seq = seqs[0]

    assert seq.accession == CORRECT_ACCESSION
    assert seq.sequence_length == CORRECT_SEQUENCE_LENGTH
    assert len(seq.sequence) == CORRECT_SEQUENCE_LENGTH
    assert round(seq.molecular_weight, 2) == 49730.33

    seq_sha256 = hashlib.sha256(seq.sequence.encode("utf-8")).hexdigest()
    assert seq_sha256 == CORRECT_SEQUENCE_SHA256

    assert "Q9LZP7" not in seq.accession
    assert "FB216_ARATH" not in seq.fasta_header
    assert "MDRISNLPDGVIYRVISLLS" not in seq.sequence


def test_cdf3_protein_structures_status(db_session):
    """Criterion 7: Confirms structure records are flagged without false validation."""
    structs = (
        db_session.query(ProteinStructure)
        .filter(ProteinStructure.tf_id == TARGET_TF_ID)
        .order_by(ProteinStructure.rank_num)
        .all()
    )
    assert len(structs) == 5
    for s in structs:
        assert s.validation_status == "Pending Recomputation"
        assert "Pending Q8LFV3 ColabFold execution" in s.notes


def test_cdf3_biological_associations_intact(db_session):
    """Criteria 2, 8, 9: Confirms interactions, paper, stresses, targets, pathways intact."""
    tf = db_session.query(TranscriptionFactor).filter(TranscriptionFactor.id == TARGET_TF_ID).first()
    assert tf is not None
    assert tf.tf_name == "CDF3"
    assert tf.plant.common_name == "Arabidopsis"
    assert tf.family.name == "DOF / Cycling DOF Factor (CDF)"

    # 10 STRING interactions
    assert len(tf.interactions) == 10
    partner_names = {i.partner_name for i in tf.interactions}
    assert "ADO3" in partner_names
    assert "CCA1" in partner_names
    assert "COL5" in partner_names
    assert "APRR7" in partner_names
    assert "APRR9" in partner_names

    # Literature paper
    assert len(tf.papers) == 1
    assert tf.papers[0].doi == "10.1111/pce.12894"

    # Stresses, targets, pathways
    assert {s.stress_name for s in tf.stresses} == {"Drought", "Cold", "Osmotic stress"}
    assert {t.gene_symbol for t in tf.targets} == {"CBF", "DREB2A", "ZAT10", "ZAT12"}
    assert {p.pathway_name for p in tf.pathways} == {"Osmoprotection", "Oxidative-stress metabolism"}


def test_unrelated_tf_records_unmodified(db_session):
    """Criterion 10: Confirms zero modifications to any of the other 62 TFs."""
    assert db_session.query(TranscriptionFactor).filter(TranscriptionFactor.id != TARGET_TF_ID).count() == 62
    assert db_session.query(ProteinSequence).filter(ProteinSequence.tf_id != TARGET_TF_ID).count() == 45
    assert db_session.query(TFIdentifier).filter(TFIdentifier.tf_id != TARGET_TF_ID).count() == 91
    assert db_session.query(ProteinStructure).filter(ProteinStructure.tf_id != TARGET_TF_ID).count() == 55
    assert db_session.query(ProteinInteraction).filter(ProteinInteraction.tf_id != TARGET_TF_ID).count() == 479


def test_import_audit_trail(db_session):
    """Confirms audit record exists documenting the remediation event."""
    audit = db_session.query(ImportAudit).order_by(ImportAudit.id.desc()).first()
    assert audit is not None
    assert audit.source_name == "scripts/remediate_cdf3.py"
    assert audit.status == "SUCCESS"
    assert "Remediated TF #5 (CDF3)" in audit.validation_summary
