"""ARFEZ AI v7.1 — Production FastAPI OpenAPI Entry Point.

Shares the exact same business logic and contracts as http_server.py.
Run when FastAPI/uvicorn are installed:
    uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
"""
from __future__ import annotations

from typing import Any, Dict

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.contracts import ContractValidationError
from backend.app.db.config import DatabaseUnavailableError
from backend.app.security import (
    SlidingWindowRateLimiter,
    authenticate_and_authorize,
    load_security_config,
)
from backend.app.services import ArfezStage1Service

security_config = load_security_config()
rate_limiter = SlidingWindowRateLimiter(security_config.rate_limit_per_min)

app = FastAPI(
    title="ARFEZ AI v7.1 API",
    version="0.9.1-closure-k1-k6",
    description="Modular backend wrapping canonical arfez_repo/ core modules. LIVE_EXECUTION_ALLOWED=false.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(security_config.allowed_origins),
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

service = ArfezStage1Service()


@app.middleware("http")
async def arfez_security_middleware(request: Request, call_next: Any) -> Any:
    client_ip = request.client.host if request.client else "unknown"
    allowed_rate, retry_after = rate_limiter.allow(client_ip)
    if not allowed_rate:
        return JSONResponse(
            status_code=429,
            content={"error": "RATE_LIMIT_EXCEEDED", "detail": "Too many requests; slow down."},
            headers={"Retry-After": str(retry_after)},
        )
    allowed_auth, status_code, err_code, detail = authenticate_and_authorize(
        security_config,
        request.method,
        request.url.path,
        request.headers.get("authorization"),
    )
    if not allowed_auth:
        hdrs = {"WWW-Authenticate": "Bearer"} if status_code == 401 else None
        return JSONResponse(status_code=status_code, content={"error": err_code, "detail": detail}, headers=hdrs)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.exception_handler(DatabaseUnavailableError)
async def database_unavailable_handler(_request: Any, exc: DatabaseUnavailableError) -> JSONResponse:
    return JSONResponse(
        status_code=503,
        content={"error": "DATABASE_UNAVAILABLE", "service_state": "DEGRADED_HALT", "detail": str(exc)},
    )


@app.get("/api/health")
def health() -> Any:
    payload = service.get_health()
    if payload.get("status") != "OK":
        return JSONResponse(status_code=503, content=payload)
    return payload


@app.get("/api/config/locks")
def config_locks() -> Dict[str, Any]:
    return service.get_locks_and_config()


@app.get("/api/governance/agents")
def governance_agents() -> Dict[str, Any]:
    return service.get_governance_agents()


@app.get("/api/governance/manifest")
def governance_manifest() -> Dict[str, Any]:
    return service.get_prompt_manifest_verification()


@app.get("/api/gates/paper-status")
def paper_status() -> Dict[str, Any]:
    return service.get_paper_gate_status()


@app.get("/api/rotation/status")
def rotation_status() -> Dict[str, Any]:
    return service.get_rotation_status()


@app.post("/api/data/canonical/validate")
def canonical_validate(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.validate_canonical_snapshot(payload)
    except ContractValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.post("/api/data/canonical/save")
def canonical_save(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.save_canonical_snapshot(payload)
    except ContractValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/data/pit-check")
def pit_check(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    packet = payload.get("packet", payload)
    stale_hours = float(payload.get("stale_threshold_hours", 24.0))
    return service.run_pit_check(packet, stale_threshold_hours=stale_hours)


@app.get("/api/data/providers")
def data_providers() -> Dict[str, Any]:
    return service.get_data_providers_status()


@app.post("/api/data/sanity")
def data_sanity(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.evaluate_bar_sanity(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/data/assemble")
def data_assemble(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.assemble_canonical_snapshot(payload)
    except ContractValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/scanner/buy")
def scanner_buy(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.run_buy_scan(payload)
    except ContractValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/pipeline/run-cycle")
def pipeline_run_cycle(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.run_unified_cycle(payload)
    except ContractValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/portfolio")
def portfolio_summary() -> Dict[str, Any]:
    return service.get_portfolio()


@app.get("/api/portfolio/reconciliation")
def portfolio_reconciliation() -> Dict[str, Any]:
    return service.get_portfolio_reconciliation()


@app.post("/api/portfolio/positions")
def portfolio_open_position(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.open_position_manual(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/portfolio/forecasts")
def portfolio_record_forecast(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.record_forecast(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/portfolio/order-intents")
def portfolio_order_intent(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.register_order_intent(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/portfolio/fills")
def portfolio_apply_fill(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.apply_fill_event(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/risk/var-es")
def risk_var_es(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.evaluate_var_es(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/risk/kill-switch")
def risk_kill_switch(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.evaluate_kill_switch(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/evaluation/forecasts")
def evaluation_forecasts(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.evaluate_forecasts_vs_realized(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/evaluation/walk-forward")
def evaluation_walk_forward(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.run_walk_forward_check(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/paper/signals")
def paper_record_signal(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.record_paper_signal(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/paper/gate")
def paper_gate_evaluation() -> Dict[str, Any]:
    return service.get_paper_gate_evaluation()


@app.post("/api/agents/dispatch")
def agent_dispatch_packet(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.build_agent_dispatch_packet(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/api/agents/reports")
def agent_archive_report(payload: Dict[str, Any] = Body(...)) -> Dict[str, Any]:
    try:
        return service.archive_agent_report(payload)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/agents/reports")
def agent_list_reports(agent_id: str | None = None, workflow_mode: str | None = None) -> Dict[str, Any]:
    return service.list_agent_reports(agent_id=agent_id, workflow_mode=workflow_mode)


@app.get("/api/agents/reports/{report_id}")
def agent_get_report(report_id: str) -> Dict[str, Any]:
    rep = service.get_agent_report(report_id)
    if rep is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return rep


@app.get("/api/ops/halt")
def ops_halt_status() -> Dict[str, Any]:
    return service.get_ops_halt_status()


@app.post("/api/ops/halt/clear")
def ops_halt_clear(request: Request, payload: Dict[str, Any] = Body(...)) -> Any:
    if not security_config.admin_token:
        return JSONResponse(
            status_code=503,
            content={
                "error": "ADMIN_TOKEN_NOT_CONFIGURED",
                "detail": "ARFEZ_ADMIN_TOKEN must be configured on the server (fail-closed).",
            },
        )
    try:
        return service.clear_ops_halt_with_auth(
            payload,
            authorization_header=request.headers.get("authorization"),
            security_config=security_config,
        )
    except PermissionError as exc:
        msg = str(exc)
        if "Missing or malformed" in msg:
            return JSONResponse(
                status_code=401,
                content={"error": "UNAUTHORIZED", "detail": "Missing or malformed Authorization: Bearer token"},
                headers={"WWW-Authenticate": "Bearer"},
            )
        if "manual_approval_confirmed" in msg:
            return JSONResponse(
                status_code=400,
                content={"error": "MANUAL_APPROVAL_REQUIRED", "detail": "manual_approval_confirmed must be boolean true"},
            )
        return JSONResponse(
            status_code=403,
            content={"error": "FORBIDDEN", "detail": "Invalid or insufficient-privilege bearer token (ADMIN required)"},
        )
    except (KeyError, TypeError, ValueError) as exc:
        return JSONResponse(status_code=400, content={"error": "BAD_REQUEST", "detail": str(exc)})
