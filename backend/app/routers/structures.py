from dataclasses import dataclass
import math
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Path as FastAPIPath, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.app.config import settings
from backend.app.database import get_db
from backend.app.models.structure import ProteinStructure
from backend.app.routers.dependencies import get_pagination
from backend.app.schemas.pagination import PaginatedResponse
from backend.app.schemas.structures import ProteinStructureOut

router = APIRouter(prefix="/structures", tags=["Protein Structures (AlphaFold)"])

ALPHAFOLD_DB_PREFIX = "AlphaFold -20261008T053401Z-1-001/AlphaFold/"


@dataclass(frozen=True)
class StructureAssetSpec:
    column_name: str
    allowed_extension: str
    media_type: str
    content_disposition: str


ALLOWED_STRUCTURE_ASSETS: dict[str, StructureAssetSpec] = {
    "pdb": StructureAssetSpec(
        column_name="pdb_file_path",
        allowed_extension=".pdb",
        media_type="chemical/x-pdb",
        content_disposition="attachment",
    ),
    "pae": StructureAssetSpec(
        column_name="pae_image_path",
        allowed_extension=".png",
        media_type="image/png",
        content_disposition="inline",
    ),
    "plddt": StructureAssetSpec(
        column_name="plddt_image_path",
        allowed_extension=".png",
        media_type="image/png",
        content_disposition="inline",
    ),
    "coverage": StructureAssetSpec(
        column_name="coverage_image_path",
        allowed_extension=".png",
        media_type="image/png",
        content_disposition="inline",
    ),
}


def get_alphafold_asset_root() -> Path:
    """Return the configured AlphaFold structure asset root directory."""
    return settings.ALPHAFOLD_ASSET_ROOT


def _resolve_safe_asset_path(
    raw_asset_path: str,
    allowed_extension: str,
    asset_root: Path,
) -> Path:
    """Validate and resolve a database-stored asset path within the approved root."""
    if "\x00" in raw_asset_path:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to the requested structure asset is not permitted",
        )

    cleaned = raw_asset_path.strip()
    if not cleaned or "\\" in cleaned:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to the requested structure asset is not permitted",
        )

    win_path = PureWindowsPath(cleaned)
    posix_path = PurePosixPath(cleaned)
    if (
        cleaned.startswith(("/", "\\"))
        or win_path.is_absolute()
        or bool(win_path.drive)
        or posix_path.is_absolute()
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to the requested structure asset is not permitted",
        )

    raw_parts = cleaned.split("/")
    if any(part in {"", ".", ".."} for part in raw_parts):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to the requested structure asset is not permitted",
        )

    if cleaned.startswith(ALPHAFOLD_DB_PREFIX):
        relative_str = cleaned[len(ALPHAFOLD_DB_PREFIX):]
    else:
        relative_str = cleaned

    relative_parts = [part for part in relative_str.split("/") if part]
    if not relative_parts or any(part in {".", ".."} for part in relative_parts):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to the requested structure asset is not permitted",
        )

    if Path(relative_parts[-1]).suffix.lower() != allowed_extension.lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported structure asset file extension",
        )

    try:
        resolved_root = asset_root.resolve(strict=True)
    except OSError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requested structure asset is not available",
        ) from error

    candidate = resolved_root.joinpath(*relative_parts)

    try:
        non_strict_resolved = candidate.resolve(strict=False)
    except (OSError, RuntimeError) as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to the requested structure asset is not permitted",
        ) from error

    if not non_strict_resolved.is_relative_to(resolved_root) or non_strict_resolved == resolved_root:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to the requested structure asset is not permitted",
        )

    try:
        resolved_file = candidate.resolve(strict=True)
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requested structure asset is not available",
        ) from error
    except (OSError, RuntimeError) as error:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to the requested structure asset is not permitted",
        ) from error

    if not resolved_file.is_relative_to(resolved_root) or resolved_file == resolved_root:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access to the requested structure asset is not permitted",
        )

    if resolved_file.suffix.lower() != allowed_extension.lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported structure asset file extension",
        )

    if not resolved_file.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requested structure asset is not available",
        )

    return resolved_file


@router.get("", response_model=PaginatedResponse[ProteinStructureOut], summary="List AlphaFold 3D Structures")
def list_structures(
    tf_id: Optional[int] = Query(None, description="Filter structures by Transcription Factor ID"),
    rank_num: Optional[int] = Query(None, description="Filter by model rank (1 to 5)"),
    model_identifier: Optional[str] = Query(None, description="Filter by model identifier"),
    pagination: tuple = Depends(get_pagination),
    db: Session = Depends(get_db)
):
    """
    Retrieves paginated AlphaFold 3D structural models with pLDDT confidence metrics.
    """
    page, page_size = pagination
    query = db.query(ProteinStructure)

    if tf_id:
        query = query.filter(ProteinStructure.tf_id == tf_id)

    if rank_num is not None:
        query = query.filter(ProteinStructure.rank_num == rank_num)

    if model_identifier:
        query = query.filter(ProteinStructure.model_identifier.ilike(f"%{model_identifier.strip()}%"))

    total = query.count()
    items = query.order_by(ProteinStructure.tf_id, ProteinStructure.rank_num).offset((page - 1) * page_size).limit(page_size).all()
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{structure_id}", response_model=ProteinStructureOut, summary="Get Single AlphaFold Structure by ID")
def get_structure(structure_id: int, db: Session = Depends(get_db)):
    """
    Retrieves safe public metadata and allowlisted asset URLs for a specific AlphaFold structure model.
    """
    struct = db.query(ProteinStructure).filter(ProteinStructure.id == structure_id).first()
    if not struct:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Protein structure with id {structure_id} not found"
        )
    return struct


@router.get(
    "/{structure_id}/assets/{asset_type}",
    summary="Serve Allowlisted AlphaFold Structure Asset",
    responses={
        400: {"description": "Unsupported asset type or file extension"},
        403: {"description": "Disallowed asset path"},
        404: {"description": "Structure or asset not found"},
    },
)
def get_structure_asset(
    structure_id: int = FastAPIPath(..., ge=1, description="Protein structure record ID"),
    asset_type: str = FastAPIPath(..., min_length=1, description="Allowlisted asset type (pdb, pae, plddt, coverage)"),
    db: Session = Depends(get_db),
    asset_root: Path = Depends(get_alphafold_asset_root),
):
    """
    Serves an explicitly allowlisted PDB coordinate file or diagnostic PNG plot for a protein structure.
    """
    if (
        "\x00" in asset_type
        or "/" in asset_type
        or "\\" in asset_type
        or ".." in asset_type
        or ":" in asset_type
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid structure asset type",
        )

    spec = ALLOWED_STRUCTURE_ASSETS.get(asset_type)
    if spec is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported structure asset type",
        )

    struct = db.query(ProteinStructure).filter(ProteinStructure.id == structure_id).first()
    if not struct:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Protein structure with id {structure_id} not found",
        )

    raw_asset_path = getattr(struct, spec.column_name, None)
    if not isinstance(raw_asset_path, str) or not raw_asset_path.strip():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requested structure asset is not available",
        )

    resolved_file = _resolve_safe_asset_path(
        raw_asset_path=raw_asset_path,
        allowed_extension=spec.allowed_extension,
        asset_root=asset_root,
    )

    return FileResponse(
        path=resolved_file,
        media_type=spec.media_type,
        filename=resolved_file.name,
        content_disposition_type=spec.content_disposition,
        headers={"X-Content-Type-Options": "nosniff"},
    )
