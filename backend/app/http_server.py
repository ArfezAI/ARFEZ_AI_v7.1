"""ARFEZ AI v7.1 — Zero-dependency Stage 1 HTTP JSON API Server (Python 3.11 stdlib).

Run locally:
    python3 -m backend.app.http_server --port 8000
"""
from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Tuple
from urllib.parse import parse_qs, urlparse

from backend.app.contracts import ContractValidationError
from backend.app.db.config import DatabaseUnavailableError
from backend.app.security import (
    MAX_REQUEST_BODY_BYTES,
    SecurityConfig,
    SlidingWindowRateLimiter,
    authenticate_and_authorize,
    load_security_config,
)
from backend.app.services import ArfezStage1Service


def dispatch_request(
    service: ArfezStage1Service,
    method: str,
    path: str,
    body: Dict[str, Any] | None = None,
    query: Dict[str, list[str]] | None = None,
    *,
    authorization_header: str | None = None,
    security_config: SecurityConfig | None = None,
) -> Tuple[int, Dict[str, Any]]:
    payload = body or {}
    qs = query or {}
    if method == "GET":
        try:
            if path == "/api/health":
                health = service.get_health()
                return (200 if health.get("status") == "OK" else 503), health
            if path == "/api/config/locks":
                return 200, service.get_locks_and_config()
            if path == "/api/governance/agents":
                return 200, service.get_governance_agents()
            if path == "/api/governance/manifest":
                return 200, service.get_prompt_manifest_verification()
            if path == "/api/gates/paper-status":
                return 200, service.get_paper_gate_status()
            if path == "/api/rotation/status":
                return 200, service.get_rotation_status()
            if path == "/api/data/providers":
                return 200, service.get_data_providers_status()
            if path == "/api/portfolio":
                return 200, service.get_portfolio()
            if path == "/api/portfolio/reconciliation":
                return 200, service.get_portfolio_reconciliation()
            if path == "/api/paper/gate":
                return 200, service.get_paper_gate_evaluation()
            if path == "/api/ops/halt":
                return 200, service.get_ops_halt_status()
            if path == "/api/agents/reports":
                a_id = qs.get("agent_id", [None])[0]
                wf = qs.get("workflow_mode", [None])[0]
                return 200, service.list_agent_reports(agent_id=a_id, workflow_mode=wf)
            if path.startswith("/api/agents/reports/"):
                rep_id = path[len("/api/agents/reports/"):].strip()
                if not rep_id or "/" in rep_id:
                    return 400, {"error": "BAD_REQUEST", "detail": "Invalid report_id"}
                rep = service.get_agent_report(rep_id)
                if rep is None:
                    return 404, {"error": "NOT_FOUND", "report_id": rep_id}
                return 200, rep
            return 404, {"error": "NOT_FOUND", "path": path}
        except DatabaseUnavailableError as exc:
            return 503, {"error": "DATABASE_UNAVAILABLE", "service_state": "DEGRADED_HALT", "detail": str(exc)}

    if method == "POST":
        try:
            if path == "/api/data/canonical/validate":
                return 200, service.validate_canonical_snapshot(payload)
            if path == "/api/data/canonical/save":
                return 200, service.save_canonical_snapshot(payload)
            if path == "/api/data/pit-check":
                packet = payload.get("packet", payload)
                stale_hours = float(payload.get("stale_threshold_hours", 24.0))
                return 200, service.run_pit_check(packet, stale_threshold_hours=stale_hours)
            if path == "/api/data/sanity":
                return 200, service.evaluate_bar_sanity(payload)
            if path == "/api/data/assemble":
                return 200, service.assemble_canonical_snapshot(payload)
            if path == "/api/scanner/buy":
                return 200, service.run_buy_scan(payload)
            if path == "/api/pipeline/run-cycle":
                return 200, service.run_unified_cycle(payload)
            if path == "/api/portfolio/positions":
                return 200, service.open_position_manual(payload)
            if path == "/api/portfolio/forecasts":
                return 200, service.record_forecast(payload)
            if path == "/api/portfolio/order-intents":
                return 200, service.register_order_intent(payload)
            if path == "/api/portfolio/fills":
                return 200, service.apply_fill_event(payload)
            if path == "/api/risk/var-es":
                return 200, service.evaluate_var_es(payload)
            if path == "/api/risk/kill-switch":
                return 200, service.evaluate_kill_switch(payload)
            if path == "/api/evaluation/forecasts":
                return 200, service.evaluate_forecasts_vs_realized(payload)
            if path == "/api/evaluation/walk-forward":
                return 200, service.run_walk_forward_check(payload)
            if path == "/api/paper/signals":
                return 200, service.record_paper_signal(payload)
            if path == "/api/agents/dispatch":
                return 200, service.build_agent_dispatch_packet(payload)
            if path == "/api/agents/reports":
                return 200, service.archive_agent_report(payload)
            if path == "/api/gates/paper-status":
                return 200, service.get_paper_gate_status(str(payload.get("kill_switch_state", "NORMAL")))
            if path == "/api/ops/halt/clear":
                sec_cfg = security_config if security_config is not None else load_security_config()
                if not sec_cfg.admin_token:
                    return 503, {
                        "error": "ADMIN_TOKEN_NOT_CONFIGURED",
                        "detail": "ARFEZ_ADMIN_TOKEN must be configured on the server (fail-closed).",
                    }
                try:
                    return 200, service.clear_ops_halt_with_auth(
                        payload,
                        authorization_header=authorization_header,
                        security_config=sec_cfg,
                    )
                except PermissionError as exc:
                    msg = str(exc)
                    if "Missing or malformed" in msg:
                        return 401, {"error": "UNAUTHORIZED", "detail": "Missing or malformed Authorization: Bearer token"}
                    if "manual_approval_confirmed" in msg:
                        return 400, {"error": "MANUAL_APPROVAL_REQUIRED", "detail": "manual_approval_confirmed must be boolean true"}
                    return 403, {"error": "FORBIDDEN", "detail": "Invalid or insufficient-privilege bearer token (ADMIN required)"}
        except DatabaseUnavailableError as exc:
            return 503, {"error": "DATABASE_UNAVAILABLE", "service_state": "DEGRADED_HALT", "detail": str(exc)}
        except ContractValidationError as exc:
            return 422, {"error": "CONTRACT_VALIDATION_ERROR", "detail": str(exc)}
        except KeyError as exc:
            return 400, {"error": "MISSING_OR_UNKNOWN_KEY", "detail": str(exc)}
        except (TypeError, ValueError) as exc:
            return 400, {"error": "BAD_REQUEST", "detail": str(exc)}
        return 404, {"error": "NOT_FOUND", "path": path}

    return 405, {"error": "METHOD_NOT_ALLOWED", "method": method}


def make_handler(
    service: ArfezStage1Service,
    security_config: SecurityConfig | None = None,
    rate_limiter: SlidingWindowRateLimiter | None = None,
):
    sec_cfg = security_config or load_security_config()
    limiter = rate_limiter or SlidingWindowRateLimiter(sec_cfg.rate_limit_per_min)

    class ArfezHandler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, data: Dict[str, Any], extra_headers: Dict[str, str] | None = None) -> None:
            raw = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            allowed_origin = sec_cfg.resolve_cors_origin(self.headers.get("Origin"))
            if allowed_origin:
                self.send_header("Access-Control-Allow-Origin", allowed_origin)
                self.send_header("Vary", "Origin")
                self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            if extra_headers:
                for hk, hv in extra_headers.items():
                    self.send_header(hk, hv)
            self.end_headers()
            self.wfile.write(raw)

        def _guard(self, method: str, path: str) -> bool:
            client_ip = self.client_address[0] if self.client_address else "unknown"
            allowed_rate, retry_after = limiter.allow(client_ip)
            if not allowed_rate:
                self._send_json(
                    429,
                    {"error": "RATE_LIMIT_EXCEEDED", "detail": "Too many requests; slow down."},
                    extra_headers={"Retry-After": str(retry_after)},
                )
                return False
            allowed_auth, status_code, err_code, detail = authenticate_and_authorize(
                sec_cfg,
                method,
                path,
                self.headers.get("Authorization"),
            )
            if not allowed_auth:
                hdrs = {"WWW-Authenticate": "Bearer"} if status_code == 401 else None
                self._send_json(status_code, {"error": err_code, "detail": detail}, extra_headers=hdrs)
                return False
            return True

        def do_OPTIONS(self) -> None:  # noqa: N802
            req_origin = self.headers.get("Origin")
            if req_origin and not sec_cfg.resolve_cors_origin(req_origin):
                self._send_json(403, {"error": "CORS_ORIGIN_DENIED", "detail": "Origin is not allowlisted."})
                return
            self._send_json(200, {"ok": True})

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if not self._guard("GET", parsed.path):
                return
            code, data = dispatch_request(service, "GET", parsed.path, query=parse_qs(parsed.query))
            self._send_json(code, data)

        def do_POST(self) -> None:  # noqa: N802
            parsed_path = urlparse(self.path).path
            if not self._guard("POST", parsed_path):
                return
            try:
                length = int(self.headers.get("Content-Length", "0") or "0")
            except ValueError:
                self._send_json(400, {"error": "INVALID_CONTENT_LENGTH", "detail": "Content-Length must be an integer"})
                return
            if length < 0 or length > MAX_REQUEST_BODY_BYTES:
                self._send_json(413, {"error": "PAYLOAD_TOO_LARGE", "detail": f"Max request size is {MAX_REQUEST_BODY_BYTES} bytes"})
                return
            raw_body = self.rfile.read(length) if length > 0 else b"{}"
            try:
                body = json.loads(raw_body.decode("utf-8"))
                if not isinstance(body, dict):
                    raise ValueError("JSON body must be an object")
            except ValueError as exc:
                self._send_json(400, {"error": "INVALID_JSON", "detail": str(exc)})
                return
            code, data = dispatch_request(
                service,
                "POST",
                parsed_path,
                body,
                authorization_header=self.headers.get("Authorization"),
                security_config=sec_cfg,
            )
            self._send_json(code, data)

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

    return ArfezHandler


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    *,
    env: str | None = None,
    database_url: str | None = None,
    sqlite_db_path: str | None = None,
    security_config: SecurityConfig | None = None,
) -> ThreadingHTTPServer:
    service = ArfezStage1Service(env=env, database_url=database_url, sqlite_db_path=sqlite_db_path)
    sec_cfg = security_config or load_security_config(env=env)
    return ThreadingHTTPServer((host, port), make_handler(service, security_config=sec_cfg))


def main() -> None:
    parser = argparse.ArgumentParser(description="ARFEZ AI v7.1 Stage 1 HTTP API")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = create_server(args.host, args.port)
    print(f"ARFEZ Stage 1 API listening on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
