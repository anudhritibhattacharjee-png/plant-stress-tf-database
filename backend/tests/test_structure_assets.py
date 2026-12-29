"""Focused security, schema, and allowlisted asset-delivery tests for Phase 10.8A1."""

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from backend.app.config import DEFAULT_ALPHAFOLD_ASSET_ROOT, PROJECT_ROOT, Settings
from backend.app.database import Base, get_db
from backend.app.main import create_app
from backend.app.models import Plant, ProteinStructure, TFFamily, TranscriptionFactor
from backend.app.routers.structures import get_alphafold_asset_root
from backend.app.schemas.structures import ProteinStructureOut

PRIVATE_PATH_FIELDS = {
    "pdb_file_path",
    "pae_image_path",
    "plddt_image_path",
    "coverage_image_path",
}

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


@pytest.fixture
def seeded_client():
    """FastAPI TestClient backed by the copied test seed database."""
    app_settings = Settings(
        _env_file=None,
        ENVIRONMENT="development",
        DEBUG=True,
        DATABASE_URL=os.environ["DATABASE_URL"],
        RATE_LIMIT_REQUESTS=1000,
    )
    app = create_app(app_settings)
    with TestClient(app) as client:
        yield client


@pytest.fixture
def isolated_structure_env(tmp_path):
    """Isolated SQLite DB and temporary AlphaFold asset root for security tests."""
    db_path = tmp_path / "structure-security-test.db"
    engine = create_engine(
        URL.create("sqlite", database=str(db_path)),
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = session_factory()

    asset_root = tmp_path / "alphafold_assets"
    suite_dir = asset_root / "TEST_SUITE"
    suite_dir.mkdir(parents=True)

    pdb_file = suite_dir / "model_rank_001.pdb"
    pdb_file.write_text("ATOM      1  N   MET A   1       1.000   2.000   3.000  1.00 88.50           N\nEND\n", encoding="utf-8")

    pae_file = suite_dir / "model_pae.png"
    pae_file.write_bytes(PNG_SIGNATURE + b"fake-pae-png")

    plddt_file = suite_dir / "model_plddt.png"
    plddt_file.write_bytes(PNG_SIGNATURE + b"fake-plddt-png")

    coverage_file = suite_dir / "model_coverage.png"
    coverage_file.write_bytes(PNG_SIGNATURE + b"fake-coverage-png")

    family = TFFamily(name="DOF")
    plant = Plant(display_name="Arabidopsis thaliana", common_name="Arabidopsis")
    session.add_all([family, plant])
    session.flush()

    tf = TranscriptionFactor(
        tf_name="TestTF",
        family_id=family.id,
        plant_id=plant.id,
    )
    session.add(tf)
    session.flush()

    def override_db():
        try:
            yield session
        finally:
            pass

    app_settings = Settings(
        _env_file=None,
        ENVIRONMENT="development",
        DEBUG=True,
        DATABASE_URL="sqlite:///:memory:",
        ALPHAFOLD_ASSET_ROOT=asset_root,
        RATE_LIMIT_REQUESTS=1000,
    )
    app = create_app(app_settings)
    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_alphafold_asset_root] = lambda: asset_root

    try:
        with TestClient(app) as client:
            yield {
                "client": client,
                "session": session,
                "tf": tf,
                "asset_root": asset_root,
                "suite_dir": suite_dir,
                "tmp_path": tmp_path,
            }
    finally:
        session.close()
        engine.dispose()


def _create_structure(
    session,
    tf_id: int,
    *,
    model_identifier: str = "TEST_SUITE",
    rank_num: int = 1,
    pdb_file_path: str = "TEST_SUITE/model_rank_001.pdb",
    pae_image_path: str | None = "TEST_SUITE/model_pae.png",
    plddt_image_path: str | None = "TEST_SUITE/model_plddt.png",
    coverage_image_path: str | None = "TEST_SUITE/model_coverage.png",
    validation_status: str = "Computed",
    notes: str | None = "Rank 1 model; pTM=0.61; test suite",
) -> ProteinStructure:
    record = ProteinStructure(
        tf_id=tf_id,
        model_identifier=model_identifier,
        structure_type="AlphaFold2",
        rank_num=rank_num,
        pdb_file_path=pdb_file_path,
        pae_image_path=pae_image_path,
        plddt_image_path=plddt_image_path,
        coverage_image_path=coverage_image_path,
        mean_plddt=75.0,
        validation_status=validation_status,
        notes=notes,
    )
    session.add(record)
    session.commit()
    session.refresh(record)
    return record


def test_alphafold_asset_root_config_resolves_from_project_root(monkeypatch):
    for var in ("ENVIRONMENT", "DEBUG", "DATABASE_URL", "CORS_ORIGINS", "ALPHAFOLD_ASSET_ROOT"):
        monkeypatch.delenv(var, raising=False)

    default_settings = Settings(_env_file=None)
    assert default_settings.ALPHAFOLD_ASSET_ROOT == DEFAULT_ALPHAFOLD_ASSET_ROOT
    assert default_settings.ALPHAFOLD_ASSET_ROOT.is_dir()

    relative_settings = Settings(
        _env_file=None,
        ALPHAFOLD_ASSET_ROOT="AlphaFold -20261008T053401Z-1-001/AlphaFold",
    )
    assert relative_settings.ALPHAFOLD_ASSET_ROOT == (
        PROJECT_ROOT / "AlphaFold -20261008T053401Z-1-001" / "AlphaFold"
    ).resolve()

    with pytest.raises(ValidationError, match="ALPHAFOLD_ASSET_ROOT"):
        Settings(_env_file=None, ALPHAFOLD_ASSET_ROOT="   ")


def test_valid_structure_pdb_delivery(seeded_client: TestClient):
    structure_res = seeded_client.get("/api/structures/1")
    assert structure_res.status_code == 200
    payload = structure_res.json()
    assert payload["pdb_url"] == "/api/structures/1/assets/pdb"

    asset_res = seeded_client.get(payload["pdb_url"])
    assert asset_res.status_code == 200
    assert asset_res.headers["content-type"].startswith("chemical/x-pdb")
    assert asset_res.headers["x-content-type-options"] == "nosniff"
    disposition = asset_res.headers["content-disposition"]
    assert "AHL10_f311a_unrelaxed_rank_001_alphafold2_ptm_model_1_seed_000.pdb" in disposition
    assert "AlphaFold -20261008T053401Z-1-001" not in disposition
    assert "ATOM  " in asset_res.text


@pytest.mark.parametrize(
    ("url_field", "expected_url"),
    [
        ("pae_image_url", "/api/structures/1/assets/pae"),
        ("plddt_image_url", "/api/structures/1/assets/plddt"),
        ("coverage_image_url", "/api/structures/1/assets/coverage"),
    ],
)
def test_valid_plot_image_delivery(
    seeded_client: TestClient,
    url_field: str,
    expected_url: str,
):
    structure_res = seeded_client.get("/api/structures/1")
    assert structure_res.status_code == 200
    payload = structure_res.json()
    assert payload[url_field] == expected_url

    plot_res = seeded_client.get(payload[url_field])
    assert plot_res.status_code == 200
    assert plot_res.headers["content-type"] == "image/png"
    assert plot_res.headers["x-content-type-options"] == "nosniff"
    assert plot_res.headers["content-disposition"].startswith("inline;")
    assert plot_res.content.startswith(PNG_SIGNATURE)


def test_missing_asset_handling(isolated_structure_env):
    env = isolated_structure_env
    client = env["client"]

    # 1. Missing optional plot column in DB -> URL is null and endpoint returns 404
    struct_no_pae = _create_structure(
        env["session"],
        env["tf"].id,
        pae_image_path=None,
    )
    meta_res = client.get(f"/api/structures/{struct_no_pae.id}")
    assert meta_res.status_code == 200
    assert meta_res.json()["pae_image_url"] is None
    assert client.get(f"/api/structures/{struct_no_pae.id}/assets/pae").status_code == 404

    # 2. DB path points to a non-existent file within the asset root -> 404
    struct_missing_file = _create_structure(
        env["session"],
        env["tf"].id,
        rank_num=2,
        pdb_file_path="TEST_SUITE/does_not_exist.pdb",
    )
    assert client.get(f"/api/structures/{struct_missing_file.id}/assets/pdb").status_code == 404

    # 3. Unknown structure ID -> 404
    assert client.get("/api/structures/99999/assets/pdb").status_code == 404

    # 4. Path points to a directory rather than a regular file -> 404
    (env["suite_dir"] / "folder.pdb").mkdir()
    struct_dir = _create_structure(
        env["session"],
        env["tf"].id,
        rank_num=3,
        pdb_file_path="TEST_SUITE/folder.pdb",
    )
    assert client.get(f"/api/structures/{struct_dir.id}/assets/pdb").status_code == 404


def test_missing_asset_root_returns_404_without_path_leak(isolated_structure_env, tmp_path):
    env = isolated_structure_env
    struct = _create_structure(env["session"], env["tf"].id)
    missing_root = tmp_path / "nonexistent_root"
    env["client"].app.dependency_overrides[get_alphafold_asset_root] = lambda: missing_root

    response = env["client"].get(f"/api/structures/{struct.id}/assets/pdb")
    assert response.status_code == 404
    assert str(missing_root) not in response.text
    assert "nonexistent_root" not in response.text


@pytest.mark.parametrize("bad_id", ["abc", "0", "-1", "1.5", "null"])
def test_invalid_structure_identifiers_rejected(seeded_client: TestClient, bad_id: str):
    response = seeded_client.get(f"/api/structures/{bad_id}/assets/pdb")
    assert response.status_code == 422


@pytest.mark.parametrize(
    "bad_asset_type",
    ["scores", "config.json", "log.txt", "a3m", "PDB", "pdb.exe", "pae.png"],
)
def test_non_allowlisted_asset_type_rejected(seeded_client: TestClient, bad_asset_type: str):
    response = seeded_client.get(f"/api/structures/1/assets/{bad_asset_type}")
    assert response.status_code == 400
    assert response.json()["detail"] == "Unsupported structure asset type"


def test_unsupported_file_extensions_in_database_rejected(isolated_structure_env):
    env = isolated_structure_env
    (env["suite_dir"] / "scores.json").write_text('{"ptm": 0.5}', encoding="utf-8")
    (env["suite_dir"] / "notes.txt").write_text("notes", encoding="utf-8")

    struct = _create_structure(
        env["session"],
        env["tf"].id,
        pdb_file_path="TEST_SUITE/scores.json",
        pae_image_path="TEST_SUITE/notes.txt",
        plddt_image_path="TEST_SUITE/model_rank_001.pdb",
    )

    assert env["client"].get(f"/api/structures/{struct.id}/assets/pdb").status_code == 400
    assert env["client"].get(f"/api/structures/{struct.id}/assets/pae").status_code == 400
    assert env["client"].get(f"/api/structures/{struct.id}/assets/plddt").status_code == 400


@pytest.mark.parametrize(
    "url_payload",
    [
        "..%2F..%2Fphytostress.db",
        "..%5C..%5Cphytostress.db",
        "../../phytostress.db",
        "pdb/../../phytostress.db",
    ],
)
def test_url_path_traversal_attempts_blocked(seeded_client: TestClient, url_payload: str):
    response = seeded_client.get(f"/api/structures/1/assets/{url_payload}")
    assert response.status_code in (400, 403, 404, 422)
    assert b"SQLite format 3" not in response.content
    assert str(PROJECT_ROOT) not in response.text


@pytest.mark.parametrize(
    "db_traversal_path",
    [
        "../outside_secret.pdb",
        "TEST_SUITE/../../outside_secret.pdb",
        "AlphaFold -20261008T053401Z-1-001/AlphaFold/../../outside_secret.pdb",
        "..\\outside_secret.pdb",
        "TEST_SUITE/./model_rank_001.pdb",
        "TEST_SUITE//model_rank_001.pdb",
    ],
)
def test_db_path_traversal_attempts_blocked(isolated_structure_env, db_traversal_path: str):
    env = isolated_structure_env
    outside_secret = env["tmp_path"] / "outside_secret.pdb"
    outside_secret.write_text("SECRET_OUTSIDE_ROOT", encoding="utf-8")

    struct = _create_structure(
        env["session"],
        env["tf"].id,
        pdb_file_path=db_traversal_path,
    )
    response = env["client"].get(f"/api/structures/{struct.id}/assets/pdb")
    assert response.status_code == 403
    assert "SECRET_OUTSIDE_ROOT" not in response.text
    assert "outside_secret.pdb" not in response.text


@pytest.mark.parametrize(
    "url_absolute_payload",
    [
        "%2Fetc%2Fpasswd",
        "C%3A%2FWindows%2Fwin.ini",
        "C%3A%5CWindows%5Cwin.ini",
    ],
)
def test_url_absolute_path_injection_blocked(seeded_client: TestClient, url_absolute_payload: str):
    response = seeded_client.get(f"/api/structures/1/assets/{url_absolute_payload}")
    assert response.status_code in (400, 403, 404)
    assert "win.ini" not in response.text
    assert "passwd" not in response.text


def test_db_absolute_path_injection_blocked(isolated_structure_env):
    env = isolated_structure_env
    outside_pdb = env["tmp_path"] / "absolute_outside.pdb"
    outside_pdb.write_text("ABSOLUTE_OUTSIDE_SECRET", encoding="utf-8")

    for abs_path in (
        str(outside_pdb),
        outside_pdb.as_posix(),
        "/etc/passwd.pdb",
        "C:/Windows/win.pdb",
        "C:\\Windows\\win.pdb",
        "\\\\server\\share\\secret.pdb",
    ):
        struct = _create_structure(
            env["session"],
            env["tf"].id,
            pdb_file_path=abs_path,
        )
        response = env["client"].get(f"/api/structures/{struct.id}/assets/pdb")
        assert response.status_code == 403
        assert "ABSOLUTE_OUTSIDE_SECRET" not in response.text
        assert "absolute_outside" not in response.text


def test_os_symlink_escape_blocked_where_supported(isolated_structure_env):
    env = isolated_structure_env
    outside_file = env["tmp_path"] / "outside_symlink_target.pdb"
    outside_file.write_text("SYMLINK_ESCAPE_SECRET", encoding="utf-8")
    symlink_path = env["suite_dir"] / "escape_link.pdb"

    try:
        os.symlink(outside_file, symlink_path)
    except OSError as error:
        pytest.skip(f"OS symlinks unavailable in this environment: {error}")

    struct = _create_structure(
        env["session"],
        env["tf"].id,
        pdb_file_path="TEST_SUITE/escape_link.pdb",
    )
    response = env["client"].get(f"/api/structures/{struct.id}/assets/pdb")
    assert response.status_code == 403
    assert "SYMLINK_ESCAPE_SECRET" not in response.text


def test_resolved_symlink_escape_containment_enforced(isolated_structure_env, monkeypatch):
    env = isolated_structure_env
    outside_file = env["tmp_path"] / "escaped_target.pdb"
    outside_file.write_text("ESCAPED_TARGET_SECRET", encoding="utf-8")

    struct = _create_structure(
        env["session"],
        env["tf"].id,
        pdb_file_path="TEST_SUITE/model_rank_001.pdb",
    )

    real_resolve = Path.resolve
    expected_candidate = env["asset_root"].resolve() / "TEST_SUITE" / "model_rank_001.pdb"

    def fake_resolve(self: Path, strict: bool = False) -> Path:
        if self == expected_candidate:
            return outside_file.resolve(strict=strict)
        return real_resolve(self, strict=strict)

    monkeypatch.setattr(Path, "resolve", fake_resolve)

    response = env["client"].get(f"/api/structures/{struct.id}/assets/pdb")
    assert response.status_code == 403
    assert "ESCAPED_TARGET_SECRET" not in response.text


def test_no_filesystem_paths_exposed_in_structure_api_responses(seeded_client: TestClient):
    endpoints = [
        "/api/structures?page=1&page_size=100",
        "/api/structures/1",
        "/api/transcription-factors/60/structures",
        "/api/transcription-factors/5/structures",
        "/api/transcription-factors/60/full",
        "/api/transcription-factors/5/full",
    ]
    for endpoint in endpoints:
        response = seeded_client.get(endpoint)
        assert response.status_code == 200
        body = response.text
        assert "AlphaFold -20261008T053401Z-1-001" not in body
        assert str(PROJECT_ROOT) not in body
        for field_name in PRIVATE_PATH_FIELDS:
            assert field_name not in body


def test_ptm_serialization_and_cdf3_null_preservation(seeded_client: TestClient):
    # Computed record (ID 1, AHL10 rank 1) has explicit pTM=0.43 in notes
    ahl10_res = seeded_client.get("/api/structures/1")
    assert ahl10_res.status_code == 200
    ahl10_data = ahl10_res.json()
    assert ahl10_data["validation_status"] == "Computed"
    assert ahl10_data["ptm"] == pytest.approx(0.43)

    # TF #60 (AHL10) 5 ranks all expose exact pTM values and valid asset URLs
    tf60_res = seeded_client.get("/api/transcription-factors/60/structures")
    assert tf60_res.status_code == 200
    tf60_items = tf60_res.json()
    assert [item["ptm"] for item in tf60_items] == [0.43, 0.40, 0.40, 0.41, 0.42]

    # TF #5 (CDF3) remains Pending Recomputation with null pTM (not fabricated from JSON)
    cdf3_res = seeded_client.get("/api/transcription-factors/5/structures")
    assert cdf3_res.status_code == 200
    cdf3_items = cdf3_res.json()
    assert len(cdf3_items) == 5
    for item in cdf3_items:
        assert item["validation_status"] == "Pending Recomputation"
        assert "Q9LZP7" in item["notes"]
        assert item["ptm"] is None

    # Full dossier preserves the same structure schema
    cdf3_full = seeded_client.get("/api/transcription-factors/5/full")
    assert cdf3_full.status_code == 200
    full_structures = cdf3_full.json()["structures"]
    assert len(full_structures) == 5
    assert all(s["ptm"] is None for s in full_structures)
    assert all(s["validation_status"] == "Pending Recomputation" for s in full_structures)


def test_schema_does_not_fabricate_ptm_when_absent():
    model = ProteinStructureOut.model_validate(
        {
            "id": 10,
            "tf_id": 5,
            "model_identifier": "CDF3_8413b",
            "structure_type": "AlphaFold2",
            "rank_num": 1,
            "pdb_file_path": "AlphaFold -20261008T053401Z-1-001/AlphaFold/CDF3_8413b/rank1.pdb",
            "mean_plddt": 84.16,
            "validation_status": "Pending Recomputation",
            "notes": "HISTORICAL RECORD: Generated from mismatched Q9LZP7 sequence.",
        }
    )
    assert model.ptm is None
    assert model.pdb_url == "/api/structures/10/assets/pdb"
    assert model.pae_image_url is None


def test_existing_structure_api_compatibility(seeded_client: TestClient):
    res = seeded_client.get("/api/structures/1")
    assert res.status_code == 200
    data = res.json()

    expected_keys = {
        "id",
        "tf_id",
        "model_identifier",
        "structure_type",
        "rank_num",
        "mean_plddt",
        "ptm",
        "template_homolog",
        "validation_status",
        "notes",
        "created_at",
        "pdb_url",
        "pae_image_url",
        "plddt_image_url",
        "coverage_image_url",
    }
    assert expected_keys.issubset(data.keys())
    assert PRIVATE_PATH_FIELDS.isdisjoint(data.keys())
    assert data["id"] == 1
    assert data["tf_id"] == 60
    assert data["model_identifier"] == "AHL10_f311a"
    assert data["structure_type"] == "AlphaFold2"
    assert data["rank_num"] == 1
    assert data["mean_plddt"] == pytest.approx(59.77)
    assert data["ptm"] == pytest.approx(0.43)
    assert data["pdb_url"] == "/api/structures/1/assets/pdb"
    assert data["pae_image_url"] == "/api/structures/1/assets/pae"
    assert data["plddt_image_url"] == "/api/structures/1/assets/plddt"
    assert data["coverage_image_url"] == "/api/structures/1/assets/coverage"
