"""Detection types for the rule form - see detection_catalog."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.deps import current_platform_context
from csense_shared.pipeline.detection_catalog import detection_types_payload
from csense_shared.security.tenant_context import PlatformContext

router = APIRouter(prefix="/api/v1/admin/detection-types", tags=["admin-detection-types"])


class DetectionTypeOut(BaseModel):
    code: str
    label: str
    pipeline: str


@router.get("", response_model=list[DetectionTypeOut])
async def list_detection_types(
    context: PlatformContext = Depends(current_platform_context),
) -> list[dict[str, str]]:
    return detection_types_payload()
