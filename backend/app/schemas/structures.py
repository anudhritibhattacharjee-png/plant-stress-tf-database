from collections.abc import Mapping
from datetime import datetime
import re
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, model_validator

from backend.app.config import settings

_PTM_NOTE_PATTERN = re.compile(r"\bpTM\s*=\s*([0-9]+(?:\.[0-9]+)?)\b")

_ASSET_PATH_TO_URL_FIELDS: tuple[tuple[str, str, str], ...] = (
    ("pdb", "pdb_file_path", "pdb_url"),
    ("pae", "pae_image_path", "pae_image_url"),
    ("plddt", "plddt_image_path", "plddt_image_url"),
    ("coverage", "coverage_image_path", "coverage_image_url"),
)

_PRIVATE_PATH_FIELDS = frozenset(
    path_field for _, path_field, _ in _ASSET_PATH_TO_URL_FIELDS
)


def extract_ptm_from_notes(notes: Optional[str]) -> Optional[float]:
    """Parse an explicitly recorded pTM score from structure notes without fabrication."""
    if not isinstance(notes, str) or not notes:
        return None
    match = _PTM_NOTE_PATTERN.search(notes)
    if not match:
        return None
    value = float(match.group(1))
    if not 0.0 <= value <= 1.0:
        return None
    return value


def build_structure_asset_url(structure_id: int, asset_type: str) -> str:
    """Build the public allowlisted API URL for a structure asset."""
    prefix = settings.API_V1_PREFIX.rstrip("/")
    return f"{prefix}/structures/{structure_id}/assets/{asset_type}"


class ProteinStructureBase(BaseModel):
    tf_id: int
    model_identifier: str
    structure_type: str = "AlphaFold2"
    rank_num: int = 1
    pdb_file_path: str
    pae_image_path: Optional[str] = None
    plddt_image_path: Optional[str] = None
    coverage_image_path: Optional[str] = None
    mean_plddt: Optional[float] = None
    template_homolog: Optional[str] = None
    validation_status: str = "Computed"
    notes: Optional[str] = None


class ProteinStructureOut(BaseModel):
    id: int
    tf_id: int
    model_identifier: str
    structure_type: str
    rank_num: int
    mean_plddt: Optional[float] = None
    ptm: Optional[float] = None
    template_homolog: Optional[str] = None
    validation_status: str
    notes: Optional[str] = None
    created_at: Optional[datetime] = None
    pdb_url: Optional[str] = None
    pae_image_url: Optional[str] = None
    plddt_image_url: Optional[str] = None
    coverage_image_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="before")
    @classmethod
    def populate_public_fields(cls, data: Any) -> Any:
        if isinstance(data, Mapping):
            payload = {
                key: value
                for key, value in data.items()
                if key not in _PRIVATE_PATH_FIELDS
            }
            get_raw = data.get
        else:
            payload = {
                "id": getattr(data, "id", None),
                "tf_id": getattr(data, "tf_id", None),
                "model_identifier": getattr(data, "model_identifier", None),
                "structure_type": getattr(data, "structure_type", None),
                "rank_num": getattr(data, "rank_num", None),
                "mean_plddt": getattr(data, "mean_plddt", None),
                "template_homolog": getattr(data, "template_homolog", None),
                "validation_status": getattr(data, "validation_status", None),
                "notes": getattr(data, "notes", None),
                "created_at": getattr(data, "created_at", None),
            }
            raw_ptm = getattr(data, "ptm", None)
            if raw_ptm is not None:
                payload["ptm"] = raw_ptm
            for _, _, url_field in _ASSET_PATH_TO_URL_FIELDS:
                raw_url = getattr(data, url_field, None)
                if raw_url is not None:
                    payload[url_field] = raw_url
            get_raw = lambda field, default=None: getattr(data, field, default)

        if payload.get("ptm") is None:
            payload["ptm"] = extract_ptm_from_notes(payload.get("notes"))

        structure_id = payload.get("id")
        valid_id = isinstance(structure_id, int) and not isinstance(structure_id, bool) and structure_id > 0
        for asset_type, path_field, url_field in _ASSET_PATH_TO_URL_FIELDS:
            if url_field not in payload or payload[url_field] is None:
                raw_path = get_raw(path_field, None)
                if valid_id and isinstance(raw_path, str) and raw_path.strip():
                    payload[url_field] = build_structure_asset_url(structure_id, asset_type)
                else:
                    payload.setdefault(url_field, None)

        return payload
