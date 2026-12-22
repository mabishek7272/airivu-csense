"""The one list of detection types the platform exposes to people.

Before this existed, the CRM Detections filter, the Developer console rule form, the
backend rule validators and the alert wording each carried their own copy, and they had
drifted apart (the CRM offered `kitchen.ppe` and `vehicle.plate`, which nothing emits).
Every consumer now reads from here - the two APIs serve it as `detection-types`.

`pipeline` is the pipeline that produces the event, for display. It is advisory: a
detection type without a pipeline assigned to a camera simply never fires.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DetectionType:
    code: str
    label: str
    pipeline: str


DETECTION_TYPES: tuple[DetectionType, ...] = (
    DetectionType("fall.detected", "Fall detected", "Fall detection"),
    DetectionType("fire.smoke", "Fire and smoke", "Fire Smoke"),
    DetectionType("face.watchlist", "Watchlist person detected", "Face recognition"),
    DetectionType("face.unknown", "Unknown person (face not recognised)", "Face recognition"),
    DetectionType("zone.intrusion", "Person in restricted zone", "Person detection"),
    DetectionType("knife.detected", "Knife detected", "Knife detection"),
    DetectionType("mobile.detected", "Phone detected", "Phone detection"),
)

# Codes the pipeline can still evaluate for rules created earlier, but which no pipeline
# is wired to produce yet. Accepted by the API so existing rules keep loading; not offered
# in either console.
LEGACY_TYPE_CODES: tuple[str, ...] = (
    "ppe.violation", "loitering", "crowd.density", "vehicle.unauthorised",
)

TYPE_CODES: tuple[str, ...] = tuple(t.code for t in DETECTION_TYPES) + LEGACY_TYPE_CODES
TYPE_LABELS: dict[str, str] = {t.code: t.label for t in DETECTION_TYPES}


def detection_types_payload() -> list[dict[str, str]]:
    return [{"code": t.code, "label": t.label, "pipeline": t.pipeline} for t in DETECTION_TYPES]
