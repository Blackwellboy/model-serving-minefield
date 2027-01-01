"""Minimal read-only MCP stdio server backed by the generated registry."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .context_lookup import lookup_context
from .coverage import build_coverage
from .diagnosis_contract import CONDITION_FIELDS
from .guided_experiments import specifications
from .log_inspector import inspect_logs
from .matching import diagnose
from .registry import load_registry
from .scan import scan
from .static_inspector import inspect_files
from .unified import diagnose_environment

TOOLS = {
    "diagnose_environment": "Unified diagnosis across a symptom, explicit files, and an optional live endpoint; considers the full canonical registry.",
    "search_symptom": "Return diagnosis-contract candidates from symptom and explicit conditions.",
    "get_trap": "Return one canonical trap record.",
    "get_stack_checks": "Return declared-context traps and checks for a serving stack.",
    "get_model_risks": "Return declared model-family matches without treating absence as safety.",
    "get_coverage_summary": "Return overlapping diagnostic coverage by modality.",
    "list_menu": "Return the Minefield menu: every action, what it touches (nothing, named files, "
                 "or N endpoint requests), its inputs, and the CLI argv / slash command that runs it.",
    "interpret_doctor_report": "Separate doctor problem/clean/inconclusive/unavailable scope.",
    "build_reproduction_plan": "Return bounded experiment specifications for trap IDs.",
    "prepare_issue_report": "Prepare a scrubbed Markdown issue draft from supplied text.",
    "inspect_config": "Inspect explicit files within configured allowed roots.",
    "inspect_logs": "Inspect explicit logs within configured allowed roots.",
    "scan_files": "Scan configs, launch scripts, model folders, chat templates, logs and eval "
                  "results within configured allowed roots; returns possible traps, never verdicts.",
}
MAX_REQUEST_BYTES = 1024 * 1024
MAX_TEXT_ARGUMENT = 256 * 1024
CONDITION_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {
        field: {"type": ["string", "integer"]}
        for field in CONDITION_FIELDS
    },
}

TOOL_SCHEMAS: dict[str, dict[str, Any]] = {
    "diagnose_environment": {"properties": {
        "symptom": {"type": "string"},
        "paths": {"type": "array", "maxItems": 50, "items": {"type": "string"}},
        "base_url": {"type": "string"},
        "stack": {"type": "string"},
        "model": {"type": "string"},
        "version": {"type": "string"},
        "hf_repo": {"type": "string"},
        "hf_revision": {"type": "string", "maxLength": 200},
        "probe_ids": {"type": "array", "maxItems": 100, "items": {"type": "string"}},
        "server_max_tokens": {"type": "integer"},
        "benchmark_target_tokens": {"type": "integer"},
        "benchmark_prompt_text": {"type": "string", "maxLength": 8192},
        "thinking_budget_marker_ids": {"type": "string", "maxLength": 64},
        "mode": {"type": "string"},
        "max_requests": {"type": "integer"},
        "limit": {"type": "integer"},
    }},
    "search_symptom": {"properties": {
        "symptom": {"type": "string"}, "stack": {"type": "string"},
        "model": {"type": "string"}, "version": {"type": "string"},
        "evidence_status": {"type": "string"},
        "conditions": CONDITION_SCHEMA,
        "direct_probe_trap_ids": {
            "type": "array", "maxItems": 50, "items": {"type": ["string", "integer"]},
        },
        "direct_probe_results": {
            "type": "object",
            "maxProperties": 50,
            "additionalProperties": {
                "type": "string",
                "enum": ["confirmed", "refuted", "inconclusive"],
            },
        },
        "mechanism_probe_trap_ids": {
            "type": "array", "maxItems": 50, "items": {"type": ["string", "integer"]},
        },
    }},
    "get_trap": {"required": ["id"], "properties": {"id": {"type": ["string", "integer"]}}},
    "get_stack_checks": {"required": ["stack"], "properties": {"stack": {"type": "string"}}},
    "get_model_risks": {"required": ["model"], "properties": {"model": {"type": "string"}}},
    "get_coverage_summary": {"properties": {}},
    "list_menu": {"properties": {}},
    "interpret_doctor_report": {"required": ["report"], "properties": {"report": {"type": "object"}}},
    "build_reproduction_plan": {"required": ["trap_ids"], "properties": {
        "trap_ids": {"type": "array", "maxItems": 50, "items": {"type": ["string", "integer"]}},
    }},
    "prepare_issue_report": {"required": ["evidence"], "properties": {
        "evidence": {"type": "string", "maxLength": MAX_TEXT_ARGUMENT},
    }},
    "inspect_config": {"required": ["paths"], "properties": {
        "paths": {"type": "array", "maxItems": 50, "items": {"type": "string"}},
    }},
    "inspect_logs": {"required": ["paths"], "properties": {
        "paths": {"type": "array", "maxItems": 50, "items": {"type": "string"}},
    }},
    "scan_files": {"required": ["paths"], "properties": {
        "paths": {"type": "array", "maxItems": 50, "items": {"type": "string"}},
    }},
}


def _schema_for(name: str) -> dict[str, Any]:
    schema = TOOL_SCHEMAS[name]
    return {"type": "object", "additionalProperties": False, **schema}


def _validate_args(name: str, args: Any) -> dict[str, Any]:
    if name not in TOOL_SCHEMAS:
        raise ValueError(f"unknown tool: {name}")
    if not isinstance(args, dict):
        raise ValueError("tool arguments must be an object")
    schema = TOOL_SCHEMAS[name]
    unknown = sorted(set(args) - set(schema["properties"]))
    if unknown:
        raise ValueError("unknown arguments: " + ", ".join(unknown))
    missing = [key for key in schema.get("required", []) if key not in args]
    if missing:
        raise ValueError("missing required arguments: " + ", ".join(missing))
    for key, value in args.items():
        rule = schema["properties"][key]
        kinds = rule["type"] if isinstance(rule["type"], list) else [rule["type"]]
        valid = (
            ("string" in kinds and isinstance(value, str))
            or ("integer" in kinds and isinstance(value, int) and not isinstance(value, bool))
            or ("array" in kinds and isinstance(value, list))
            or ("object" in kinds and isinstance(value, dict))
        )
        if not valid:
            raise ValueError(f"{key} has the wrong type")
        if isinstance(value, str) and len(value) > rule.get("maxLength", MAX_TEXT_ARGUMENT):
            raise ValueError(f"{key} exceeds the size limit")
        if isinstance(value, list):
            if len(value) > rule.get("maxItems", 50):
                raise ValueError(f"{key} has too many items")
            item_types = rule.get("items", {}).get("type", [])
            if isinstance(item_types, str):
                item_types = [item_types]
            if any(not (
                ("string" in item_types and isinstance(item, str))
                or ("integer" in item_types and isinstance(item, int) and not isinstance(item, bool))
            ) for item in value):
                raise ValueError(f"{key} contains an item with the wrong type")
        if key == "conditions":
            unknown_conditions = sorted(set(value) - set(CONDITION_FIELDS))
            if unknown_conditions:
                raise ValueError(
                    "unknown condition fields: " + ", ".join(unknown_conditions)
                )
            if any(
                not isinstance(item, (str, int)) or isinstance(item, bool)
                for item in value.values()
            ):
                raise ValueError("condition values must be strings or integers")
        if key == "direct_probe_results":
            if len(value) > rule["maxProperties"]:
                raise ValueError("direct_probe_results has too many items")
            if any(
                not isinstance(trap_id, str)
                or outcome not in {"confirmed", "refuted", "inconclusive"}
                for trap_id, outcome in value.items()
            ):
                raise ValueError("direct_probe_results contains an invalid result")
    if "mode" in args and args["mode"] not in {"lite", "doctor"}:
        raise ValueError("mode must be lite or doctor")
    if "max_requests" in args and args["max_requests"] < 0:
        raise ValueError("max_requests must be >= 0")
    if "limit" in args and args["limit"] < 1:
        raise ValueError("limit must be >= 1")
    return args


def _configured_roots() -> list[str]:
    raw = os.environ.get("MINEFIELD_ALLOWED_ROOTS", "")
    return [str(Path(item).resolve(strict=True)) for item in raw.split(os.pathsep) if item]


def _result(value: Any) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": json.dumps(value, indent=2, sort_keys=True)}]}


def call_tool(
    name: str,
    args: dict[str, Any],
    registry: dict[str, Any],
    *,
    allowed_roots: list[str] | None = None,
) -> Any:
    args = _validate_args(name, args)
    if name == "diagnose_environment":
        paths = list(args.get("paths") or [])
        if not (str(args.get("symptom") or "").strip() or paths or args.get("base_url")):
            raise ValueError("diagnose_environment requires symptom, paths, or base_url")
        if paths:
            if not allowed_roots:
                raise ValueError(
                    "diagnose_environment file scanning is disabled until MINEFIELD_ALLOWED_ROOTS is configured"
                )
            roots = [Path(root).resolve() for root in allowed_roots]
            for raw in paths:
                candidate = Path(raw)
                if candidate.is_symlink():
                    raise ValueError(f"symlink input is refused: {raw}")
                resolved = candidate.resolve(strict=True)
                if not any(resolved == root or root in resolved.parents for root in roots):
                    raise ValueError(f"path is outside allowed roots: {raw}")
        return diagnose_environment(
            registry,
            str(args.get("symptom") or ""),
            paths=paths,
            base_url=args.get("base_url"),
            stack=args.get("stack"),
            model=args.get("model"),
            version=args.get("version"),
            hf_repo=args.get("hf_repo"),
            hf_revision=args.get("hf_revision", "main"),
            probe_ids=args.get("probe_ids"),
            server_max_tokens=args.get("server_max_tokens"),
            benchmark_target_tokens=args.get("benchmark_target_tokens"),
            benchmark_prompt_text=args.get("benchmark_prompt_text"),
            thinking_budget_marker_ids=args.get("thinking_budget_marker_ids"),
            mode=args.get("mode", "lite"),
            max_requests=args.get("max_requests"),
            limit=int(args.get("limit", 5)),
            allowed_roots=allowed_roots if paths else None,
        )
    if name == "search_symptom":
        return diagnose(
            registry, args.get("symptom", ""), stack=args.get("stack"),
            model=args.get("model"), version=args.get("version"),
            conditions=args.get("conditions"),
            direct_probe_trap_ids=args.get("direct_probe_trap_ids"),
            direct_probe_results=args.get("direct_probe_results"),
            mechanism_probe_trap_ids=args.get("mechanism_probe_trap_ids"),
            evidence_status=args.get("evidence_status"),
        )
    if name == "get_trap":
        return next((entry for entry in registry["entries"] if entry["id"] == str(args["id"]).zfill(2)), None)
    if name == "get_stack_checks":
        return lookup_context(
            registry, args["stack"], field="affected_stacks", limit=20
        )
    if name == "get_model_risks":
        return {
            "matches": lookup_context(
                registry, args["model"], field="affected_models", limit=20
            ),
            "warning": "These are declared-context matches, not diagnoses. Absence from the registry is not evidence of safety.",
        }
    if name == "get_coverage_summary":
        return build_coverage(registry)["summary"]
    if name == "list_menu":
        from .menu import as_dict

        return as_dict()
    if name == "interpret_doctor_report":
        report = args.get("report", {})
        if not isinstance(report, dict):
            raise ValueError("report must be a Doctor JSON object")
        raw_findings = report.get("findings")
        findings = [item for item in raw_findings if isinstance(item, dict)] \
            if isinstance(raw_findings, list) else []
        executed: set[str] = set()
        for item in findings:
            ids = item.get("traps")
            if ids is None and item.get("trap_id") is not None:
                ids = [item.get("trap_id")]  # legacy single-id shape
            if isinstance(ids, (str, int)):
                ids = [ids]
            for value in ids or []:
                if value is not None and str(value).isdigit():
                    executed.add(str(value).zfill(2))
        return {
            "problems": [item for item in findings if item.get("level") == "PROBLEM"],
            "checked_clean": [item for item in findings if item.get("level") == "OK"],
            "inconclusive": [item for item in findings if item.get("level") == "INCONCLUSIVE"],
            "could_not_check": [item for item in findings if item.get("level") == "UNKNOWN"],
            "coverage": report.get("coverage", {}),
            "executed_trap_ids": sorted(executed, key=int),
            "diagnosis_level": "INCONCLUSIVE",
            "warning": (
                "CLEAN applies only to executed checks. Unimplemented, absent, "
                "or failed interpretation scope remains unknown."
            ),
        }
    if name == "build_reproduction_plan":
        wanted = {str(item).zfill(2) for item in args.get("trap_ids", [])}
        return [item for item in specifications(registry) if item["trap_id"] in wanted]
    if name == "prepare_issue_report":
        text = str(args.get("evidence", ""))
        from .redaction import redact_document
        clean, redactions = redact_document(text)
        return {"markdown": "# Minefield report\n\n" + clean, "redactions": redactions}
    if name == "inspect_config":
        if not allowed_roots:
            raise ValueError("inspect_config is disabled until MINEFIELD_ALLOWED_ROOTS is configured")
        return inspect_files(args["paths"], allowed_roots)
    if name == "inspect_logs":
        if not allowed_roots:
            raise ValueError("inspect_logs is disabled until MINEFIELD_ALLOWED_ROOTS is configured")
        return inspect_logs(args["paths"], allowed_roots)
    if name == "scan_files":
        if not allowed_roots:
            raise ValueError("scan_files is disabled until MINEFIELD_ALLOWED_ROOTS is configured")
        roots = [Path(root).resolve() for root in allowed_roots]
        for raw in args["paths"]:
            candidate = Path(raw)
            if candidate.is_symlink():
                raise ValueError(f"symlink input is refused: {raw}")
            resolved = candidate.resolve(strict=True)
            if not any(resolved == root or root in resolved.parents for root in roots):
                raise ValueError(f"path is outside allowed roots: {raw}")
        return scan(args["paths"], allowed_roots)
    raise ValueError(f"unknown tool: {name}")


def serve(
    stdin: Any = sys.stdin,
    stdout: Any = sys.stdout,
    *,
    allowed_roots: list[str] | None = None,
) -> int:
    registry = load_registry()
    roots = _configured_roots() if allowed_roots is None else allowed_roots
    for line in stdin:
        request: Any = None
        try:
            if len(line.encode("utf-8")) > MAX_REQUEST_BYTES:
                raise ValueError("request exceeds the size limit")
            request = json.loads(line)
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                raise ValueError("request must be a JSON-RPC 2.0 object")
            method = request.get("method")
            if method == "initialize":
                value = {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "model-serving-minefield", "version": __version__},
                }
            elif method == "tools/list":
                value = {"tools": [{
                    "name": name,
                    "description": description,
                    "inputSchema": _schema_for(name),
                } for name, description in TOOLS.items()]}
            elif method == "tools/call":
                params = request.get("params", {})
                if not isinstance(params, dict):
                    raise ValueError("params must be an object")
                value = _result(call_tool(
                    params["name"], params.get("arguments", {}), registry,
                    allowed_roots=roots,
                ))
            elif method == "notifications/initialized":
                continue
            else:
                raise ValueError(f"unsupported method: {method}")
            response = {"jsonrpc": "2.0", "id": request.get("id"), "result": value}
        except Exception as exc:
            response = {
                "jsonrpc": "2.0",
                "id": request.get("id") if isinstance(request, dict) else None,
                "error": {"code": -32602, "message": str(exc)},
            }
        stdout.write(json.dumps(response, separators=(",", ":")) + "\n")
        stdout.flush()
    return 0


def main() -> int:
    return serve()


if __name__ == "__main__":
    raise SystemExit(main())
