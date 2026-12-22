"""Detection types the tenant can filter and write rules for - see detection_catalog."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.deps import current_tenant_context
from csense_shared.pipeline.detection_catalog import detection_types_payload
from csense_shared.security.tenant_context import TenantContext

router = APIRouter(prefix="/api/v1/tenant/detection-types", tags=["detection-types"])


class DetectionTypeOut(BaseModel):
    code: str
    label: str
    pipeline: str


@router.get("", response_model=list[DetectionTypeOut])
async def list_detection_types(
    context: TenantContext = Depends(current_tenant_context),
) -> list[dict[str, str]]:
    return detection_types_payload()
