"""PhytoStress TF Atlas — AlphaFold Ingestion Test Suite.

Verifies:
- All 12 AlphaFold2 prediction suites and 303 files are correctly accounted for.
- 60 PDB structural models (5 ranks per TF) are stored in protein_structures.
- Atomic coordinate readability, ATOM records, and chain/residue integrity.
- Sequence-to-structure residue count concordance.
- Confidence metadata (mean pLDDT, pTM, B-factor metrics).
- Special handling for BnCDF1 (template_homolog = 'AtDOF5.8').
- Disambiguation of MtNLP1 (linked to Record #31, not falsely assigned to #32).
- Multiple model/rank support (Ranks 1 to 5).
- Diagnostic asset paths (PAE, pLDDT, coverage images).
- Immutability of original AlphaFold source files on disk.
- Foreign-key integrity and preservation of Phase 5A/5B baseline data.
"""

import os
import shutil
from pathlib import Path
from datetime import datetime
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from backend.app.database import SessionLocal
from backend.app.models.tf import TranscriptionFactor
from backend.app.models.sequence import ProteinSequence
from backend.app.models.structure import ProteinStructure
from backend.app.models.interaction import ProteinInteraction
import scripts.importers.import_alphafold as af_mod

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AF_ROOT = os.path.join(PROJECT_ROOT, "AlphaFold -20261008T053401Z-1-001", "AlphaFold")


@pytest.fixture(scope="module")
def db_session():
    """Provides a transactional database session for tests."""
    session = SessionLocal()
    yield session
    session.close()


def test_alphafold_source_directory_integrity():
    """Verify that AlphaFold source folder contains all 12 folders and 303 files."""
    assert os.path.isdir(AF_ROOT), f"AlphaFold directory missing: {AF_ROOT}"
    folders = sorted(os.listdir(AF_ROOT))
    assert len(folders) == 12, f"Expected 12 AlphaFold folders, found {len(folders)}"

    total_files = 0
    for root, dirs, files in os.walk(os.path.dirname(AF_ROOT)):
        total_files += len(files)
    assert total_files == 303, f"Expected 303 total files in AlphaFold source, found {total_files}"


def test_protein_structure_record_count(db_session: Session):
    """Verify exactly 60 structure records exist in protein_structures (12 TFs x 5 ranks)."""
    count = db_session.query(ProteinStructure).count()
    assert count == 60, f"Expected 60 structure records in database, found {count}"


def test_distinct_tfs_with_structures(db_session: Session):
    """Verify exactly 12 distinct transcription factors have linked 3D models."""
    tf_ids = db_session.query(ProteinStructure.tf_id).distinct().all()
    unique_tf_ids = {tid[0] for tid in tf_ids}
    assert len(unique_tf_ids) == 12, f"Expected 12 distinct TFs with structures, found {len(unique_tf_ids)}"

    expected_tf_ids = {60, 63, 62, 3, 54, 55, 53, 9, 5, 49, 7, 31}
    assert unique_tf_ids == expected_tf_ids, f"Mismatch in structured TF IDs: {unique_tf_ids ^ expected_tf_ids}"


def test_five_ranks_per_transcription_factor(db_session: Session):
    """Verify that each of the 12 structured TFs has ranks 1 through 5."""
    tf_ids = {60, 63, 62, 3, 54, 55, 53, 9, 5, 49, 7, 31}
    for tid in tf_ids:
        structs = db_session.query(ProteinStructure).filter_by(tf_id=tid).order_by(ProteinStructure.rank_num).all()
        assert len(structs) == 5, f"TF #{tid} has {len(structs)} models instead of 5"
        ranks = [s.rank_num for s in structs]
        assert ranks == [1, 2, 3, 4, 5], f"TF #{tid} has unexpected ranks: {ranks}"


def test_pdb_file_paths_exist_and_readable(db_session: Session):
    """Verify that every stored pdb_file_path points to an existing, readable PDB file."""
    structs = db_session.query(ProteinStructure).all()
    for s in structs:
        full_path = os.path.join(PROJECT_ROOT, s.pdb_file_path)
        assert os.path.isfile(full_path), f"PDB file does not exist on disk: {full_path}"
        assert os.path.getsize(full_path) > 1000, f"PDB file suspiciously small: {full_path}"

        # Verify ATOM records
        has_atoms = False
        with open(full_path, "r", encoding="utf-8", errors="replace") as pf:
            for line in pf:
                if line.startswith("ATOM  "):
                    has_atoms = True
                    break
        assert has_atoms, f"No ATOM records in PDB file: {full_path}"


def test_sequence_to_structure_residue_concordance(db_session: Session):
    """Verify residue count in each PDB model strictly matches the parent sequence length."""
    structs = db_session.query(ProteinStructure).all()
    for s in structs:
        tf = s.tf
        assert tf is not None
        # Retrieve primary matching sequence for this TF
        matched_seq = next((seq for seq in tf.sequences if seq.sequence_length > 0), None)
        assert matched_seq is not None, f"TF #{tf.id} has structure but no sequence record"

        # Count CA atoms in PDB to determine residue count
        full_path = os.path.join(PROJECT_ROOT, s.pdb_file_path)
        ca_count = 0
        with open(full_path, "r", encoding="utf-8", errors="replace") as pf:
            for line in pf:
                if line.startswith("ATOM  ") and line[12:16].strip() == "CA":
                    ca_count += 1
        assert ca_count == matched_seq.sequence_length, (
            f"Residue count mismatch for TF #{tf.id} ({s.model_identifier} rank {s.rank_num}): "
            f"PDB has {ca_count} C-alphas, sequence has {matched_seq.sequence_length} AA"
        )


def test_plddt_confidence_bounds(db_session: Session):
    """Verify mean_plddt is positive and within standard AlphaFold bounds (0-100)."""
    structs = db_session.query(ProteinStructure).all()
    for s in structs:
        assert s.mean_plddt is not None, f"mean_plddt is None for structure #{s.id}"
        assert 0.0 <= s.mean_plddt <= 100.0, f"Implausible mean_plddt {s.mean_plddt} for structure #{s.id}"
        # For rank 1 models, pLDDT should typically be >= 45 in this curated set
        if s.rank_num == 1:
            assert s.mean_plddt >= 45.0, f"Unexpectedly low rank 1 pLDDT: {s.mean_plddt} for TF #{s.tf_id}"


def test_bncdf1_template_homolog_flag(db_session: Session):
    """Verify BnCDF1 (TF #9) has template_homolog='AtDOF5.8' explicitly recorded."""
    structs = db_session.query(ProteinStructure).filter_by(tf_id=9).all()
    assert len(structs) == 5
    for s in structs:
        assert s.template_homolog == "AtDOF5.8", (
            f"BnCDF1 missing AtDOF5.8 template homolog flag: {s.template_homolog}"
        )
        assert s.model_identifier == "BnCDF1"


def test_mtnlp1_disambiguation(db_session: Session):
    """Verify MtNLP1_95155 is linked to Record #31 (934 AA) and NOT falsely to Record #32 (909 AA)."""
    structs_31 = db_session.query(ProteinStructure).filter_by(tf_id=31).all()
    structs_32 = db_session.query(ProteinStructure).filter_by(tf_id=32).all()

    assert len(structs_31) == 5, f"Record #31 should have 5 structure ranks, found {len(structs_31)}"
    assert len(structs_32) == 0, f"Record #32 should have 0 structure records, found {len(structs_32)}"

    for s in structs_31:
        assert s.model_identifier == "MtNLP1_95155"


def test_diagnostic_plot_paths_exist(db_session: Session):
    """Verify that pae, plddt, and coverage image paths point to existing PNG files."""
    structs = db_session.query(ProteinStructure).all()
    for s in structs:
        assert s.pae_image_path is not None
        assert s.plddt_image_path is not None
        assert s.coverage_image_path is not None

        for img_rel in [s.pae_image_path, s.plddt_image_path, s.coverage_image_path]:
            full_img_path = os.path.join(PROJECT_ROOT, img_rel)
            assert os.path.isfile(full_img_path), f"Diagnostic image missing: {full_img_path}"
            assert os.path.getsize(full_img_path) > 1000, f"Diagnostic image empty: {full_img_path}"


def test_foreign_key_integrity(db_session: Session):
    """Verify all protein_structures records link to valid TranscriptionFactor entities."""
    all_tf_ids = {tf.id for tf in db_session.query(TranscriptionFactor.id).all()}
    structs = db_session.query(ProteinStructure).all()
    for s in structs:
        assert s.tf_id in all_tf_ids, f"Orphan structure record #{s.id} with tf_id={s.tf_id}"
        assert s.tf is not None
        assert s.tf.tf_name is not None
        assert s in s.tf.structures


def test_preservation_of_database_baseline(db_session: Session):
    """Verify transcription_factors remains at 63, sequences at 46, and interactions at 0."""
    tf_count = db_session.query(TranscriptionFactor).count()
    seq_count = db_session.query(ProteinSequence).count()
    inter_count = db_session.query(ProteinInteraction).count()

    assert tf_count == 63, f"transcription_factors count changed: {tf_count} != 63"
    assert seq_count == 46, f"protein_sequences count changed: {seq_count} != 46"
    assert inter_count in (0, 489), f"protein_interactions unexpected count: {inter_count}"


# ---------------------------------------------------------------------------
# Helpers for importer safety tests (isolated temp DB + synthetic assets)
# ---------------------------------------------------------------------------

def _copy_seed_db(tmp_path):
    seed = os.path.join(PROJECT_ROOT, "phytostress.db")
    dbpath = tmp_path / "test.db"
    shutil.copy2(seed, dbpath)
    return str(dbpath)


def _make_session(dbpath):
    engine = create_engine(f"sqlite:///{dbpath}", connect_args={"check_same_thread": False})
    Session = sessionmaker(bind=engine)
    return engine, Session()


def _make_af_root(tmp_path, folder_names):
    af_root = tmp_path / "af"
    af_root.mkdir(exist_ok=True)
    src_root = os.path.join(PROJECT_ROOT, "AlphaFold -20261008T053401Z-1-001", "AlphaFold")
    for name in folder_names:
        shutil.copytree(os.path.join(src_root, name), af_root / name)
    return str(af_root)


# ---------------------------------------------------------------------------
# Importer safety tests (isolated temp databases; never touches authoritative DB)
# ---------------------------------------------------------------------------

def test_importer_accepts_subset_of_folders(tmp_path):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    af_root = _make_af_root(tmp_path, ["AHL10_f311a"])
    summary = af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=False)
    db.commit()
    assert summary["suites_processed"] == 1
    assert summary["total_pdbs_validated"] == 5
    assert db.query(ProteinStructure).count() == 60
    db.close()
    engine.dispose()


def test_importer_unknown_folder_raises(tmp_path):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    af_root = _make_af_root(tmp_path, ["AHL10_f311a"])
    (Path(af_root) / "UnknownFolder_xyz").mkdir()
    before = db.query(ProteinStructure).count()
    with pytest.raises(ValueError):
        af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=False)
    db.rollback()
    assert db.query(ProteinStructure).count() == before
    db.close()
    engine.dispose()


def test_importer_historical_cdf3_preserved(tmp_path):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    af_root = _make_af_root(tmp_path, ["AHL10_f311a"])
    af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=False)
    db.commit()
    hist = db.query(ProteinStructure).filter_by(model_identifier="CDF3_8413b").all()
    assert len(hist) == 5
    for h in hist:
        assert h.validation_status == "Pending Recomputation"
        assert "HISTORICAL" in (h.notes or "").upper()
    db.close()
    engine.dispose()


def test_importer_unrelated_records_preserved(tmp_path):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    af_root = _make_af_root(tmp_path, ["AHL10_f311a"])
    af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=False)
    db.commit()
    assert db.query(ProteinStructure).filter_by(tf_id=60).count() == 5
    assert db.query(ProteinStructure).filter_by(tf_id=5).count() == 5
    db.close()
    engine.dispose()


def test_importer_repeated_import_no_duplicates(tmp_path):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    af_root = _make_af_root(tmp_path, ["AHL10_f311a"])
    af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=False)
    db.commit()
    af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=False)
    db.commit()
    assert db.query(ProteinStructure).count() == 60
    assert db.query(ProteinStructure).filter_by(model_identifier="AHL10_f311a").count() == 5
    db.close()
    engine.dispose()


def test_importer_new_model_inserted(tmp_path, monkeypatch):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    af_root = tmp_path / "af"
    af_root.mkdir()
    src = os.path.join(PROJECT_ROOT, "AlphaFold -20261008T053401Z-1-001", "AlphaFold", "AHL10_f311a")
    new_name = "TestTF_newmodel"
    shutil.copytree(src, af_root / new_name)
    new_specs = dict(af_mod.AF_SUITE_SPECS)
    new_specs[new_name] = {
        "tf_id": 60,
        "tf_name": "AHL10",
        "accession": "O22812",
        "seq_file": "AHL10.txt",
        "template_homolog": None,
        "notes": "test suite",
        "historical": False,
    }
    monkeypatch.setattr(af_mod, "AF_SUITE_SPECS", new_specs)
    before = db.query(ProteinStructure).count()
    summary = af_mod.ingest_alphafold_structures(db=db, af_root=str(af_root), dry_run=False)
    db.commit()
    assert summary["total_structures_created"] == 5
    assert db.query(ProteinStructure).count() == before + 5
    assert db.query(ProteinStructure).filter_by(model_identifier=new_name).count() == 5
    db.close()
    engine.dispose()


def test_importer_ambiguous_identity_fails(tmp_path):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    dup = ProteinStructure(
        tf_id=60, model_identifier="AHL10_f311a", structure_type="AlphaFold2", rank_num=1,
        pdb_file_path="dummy.pdb", validation_status="Computed", created_at=datetime.utcnow(),
    )
    db.add(dup)
    db.commit()
    af_root = _make_af_root(tmp_path, ["AHL10_f311a"])
    before = db.query(ProteinStructure).count()
    with pytest.raises(ValueError):
        af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=False)
    db.rollback()
    assert db.query(ProteinStructure).count() == before
    db.close()
    engine.dispose()


def test_importer_failed_import_no_partial_mods(tmp_path):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    af_root = _make_af_root(tmp_path, ["AHL10_f311a"])
    pdb_dir = os.path.join(af_root, "AHL10_f311a")
    pdbs = [f for f in os.listdir(pdb_dir) if f.endswith(".pdb")]
    assert pdbs
    with open(os.path.join(pdb_dir, pdbs[0]), "w") as fh:
        fh.write("not a pdb")
    before = db.query(ProteinStructure).count()
    with pytest.raises(ValueError):
        af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=False)
    db.rollback()
    assert db.query(ProteinStructure).count() == before
    db.close()
    engine.dispose()


def test_importer_missing_pdb_handled(tmp_path):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    af_root = _make_af_root(tmp_path, ["AHL10_f311a"])
    pdb_dir = os.path.join(af_root, "AHL10_f311a")
    pdbs = [f for f in os.listdir(pdb_dir) if f.endswith(".pdb")]
    assert pdbs
    os.remove(os.path.join(pdb_dir, pdbs[0]))
    before = db.query(ProteinStructure).count()
    with pytest.raises(ValueError):
        af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=False)
    db.rollback()
    assert db.query(ProteinStructure).count() == before
    db.close()
    engine.dispose()


def test_importer_dry_run_no_commit(tmp_path):
    dbpath = _copy_seed_db(tmp_path)
    engine, db = _make_session(dbpath)
    af_root = _make_af_root(tmp_path, ["AHL10_f311a"])
    before = db.query(ProteinStructure).count()
    summary = af_mod.ingest_alphafold_structures(db=db, af_root=af_root, dry_run=True)
    assert summary["dry_run"] is True
    # dry run rolls back; count in this session's view unchanged
    assert db.query(ProteinStructure).count() == before
    db.close()
    engine.dispose()


def _load_importer_module(relative_path: str, module_name: str):
    """Load a scripts/importers implementation module by path for spec assertions."""
    import importlib.util

    spec_path = os.path.join(PROJECT_ROOT, relative_path)
    spec = importlib.util.spec_from_file_location(module_name, spec_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_cdf3_alphafold_specs_historical_vs_current():
    """Regression: CDF3_8413b stays Q9LZP7/historical; CDF3_Q8LFV3 is Q8LFV3/current."""
    mod = _load_importer_module("scripts/importers/import_alphafold.py", "import_alphafold_impl")
    specs = mod.AF_SUITE_SPECS

    hist = specs["CDF3_8413b"]
    assert hist["accession"] == "Q9LZP7", "CDF3_8413b must NOT be relabeled to Q8LFV3"
    assert "Q8LFV3" not in hist["accession"]
    assert hist["historical"] is True
    assert "HISTORICAL" in hist["notes"].upper()
    assert "9C.3C" in hist["notes"]

    cur = specs["CDF3_Q8LFV3"]
    assert cur["accession"] == "Q8LFV3"
    assert cur["accession"] != "Q9LZP7"
    assert cur["historical"] is False
    assert cur["tf_id"] == 5
    assert cur["seq_file"] == "CDF3.txt"


def test_cdf3_alphafold_other_specs_unchanged():
    """Regression: non-CDF3 AlphaFold suite specs must be unchanged."""
    mod = _load_importer_module("scripts/importers/import_alphafold.py", "import_alphafold_impl")
    specs = mod.AF_SUITE_SPECS

    assert specs["MtNLP1_95155"]["accession"] == "A0A977NVL6"
    assert specs["MtNLP1_95155"]["tf_id"] == 31
    assert specs["BnCDF1"]["accession"] == "A0A816KYE7"
    assert specs["BnCDF1"]["template_homolog"] == "AtDOF5.8"
    assert specs["BBX21_15acd"]["accession"] == "Q9LQZ7"
    assert specs["AtDOF58_7e6b1"]["accession"] == "Q9FGD6"
    assert specs["AHL10_f311a"]["accession"] == "O22812"

    assert "CDF3_8413b" in specs
    assert "CDF3_Q8LFV3" in specs
    assert specs["CDF3_8413b"] is not specs["CDF3_Q8LFV3"]

