from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    audit,
    auth,
    branding,
    detection_types,
    health,
    licensing,
    me,
    mfa,
    models,
    notifications,
    organizations,
    pipelines,
    support,
    tenant_cameras,
    tenant_edge_devices,
    tenant_pipeline_assignments,
    tenant_rules,
    tenant_sites,
    tenant_zones,
)
from csense_shared.config import get_settings
from csense_shared.db.postgres import create_engine, create_session_factory
from csense_shared.db.redis import create_redis_client
from csense_shared.errors import ApiError, api_error_handler, unhandled_exception_handler
from csense_shared.logging import configure_logging, get_logger
from csense_shared.middleware import CorrelationIdMiddleware, SecurityHeadersMiddleware
from csense_shared.notifications.bootstrap import build_registry
from csense_shared.storage.objects import create_client, ensure_buckets

settings = get_settings()
configure_logging("admin-api", settings.environment, settings.log_level)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.engine = create_engine(settings)
    app.state.session_factory = create_session_factory(app.state.engine)
    app.state.redis = create_redis_client(settings)
    app.state.settings = settings
    app.state.provider_registry = build_registry(settings)

    # Only needed for branding asset upload (logos/favicons) - not fatal if unavailable,
    # same non-fatal shape tenant_api's own object_store wiring already uses, since no
    # other admin_api endpoint touches object storage today.
    try:
        app.state.object_store = create_client(settings)
        ensure_buckets(app.state.object_store)
    except Exception:  # noqa: BLE001
        logger.exception("object_store_unavailable_branding_upload_disabled")
        app.state.object_store = None

    logger.info("admin_api_started")
    try:
        yield
    finally:
        await app.state.engine.dispose()
        await app.state.redis.aclose()
        logger.info("admin_api_stopped")


app = FastAPI(
    title="AIRIVU CSense — Admin API",
    version="0.1.0",
    lifespan=lifespan,
    # Separate OpenAPI surface per TRD §6.3 — platform-only, never merged with the
    # customer-facing document.
    openapi_url="/api/v1/admin/openapi.json",
    docs_url="/api/v1/admin/docs",
)

app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.developer_console_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Correlation-ID", "Idempotency-Key"],
)

app.add_exception_handler(ApiError, api_error_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

app.include_router(health.router)
app.include_router(audit.router)
app.include_router(auth.router)
app.include_router(organizations.router)
app.include_router(branding.router)
app.include_router(detection_types.router)
app.include_router(models.router)
app.include_router(pipelines.router)
app.include_router(notifications.router)
app.include_router(licensing.router)
app.include_router(mfa.router)
app.include_router(me.router)
app.include_router(support.router)
app.include_router(tenant_sites.router)
app.include_router(tenant_zones.router)
app.include_router(tenant_cameras.router)
app.include_router(tenant_edge_devices.router)
app.include_router(tenant_rules.router)
app.include_router(tenant_pipeline_assignments.router)
