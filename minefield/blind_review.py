"""Derive a blind-review packet from a full Evidence Packet.

Reduces one obvious source of reviewer contamination (proposer confidence,
verdict, recommended numbering, final disposition, persuasive narrative).
Does not mathematically guarantee independence.
"""

from __future__ import annotations

import copy
import hashlib
import json
from typing import Any

# Fields stripped or quarantined from the blind packet.
STRIP_REVIEW_KEYS = (
    "proposer_confidence",
    "proposer_verdict",
)
STRIP_CLAIM_KEYS = (
    "disposition",
)
# Entire optional narrative bags if present
STRIP_TOP_LEVEL = (
    "proposer_narrative",
    "recommended_trap_number",
    "adjudicator_conclusion",
    "persuasive_summary",
    "final_disposition",
)
# Anchoring keys removed wherever they occur, at any depth, and checked again
# by assert_no_leak().
FORBIDDEN_ANYWHERE = (
    "proposer_confidence",
    "proposer_verdict",
    "proposer_narrative",
    "recommended_trap_number",
    "adjudicator_conclusion",
    "persuasive_summary",
    "final_disposition",
    "final_verdict",
)


def _strip_recursive(obj: Any) -> None:
    if isinstance(obj, dict):
        for key in FORBIDDEN_ANYWHERE:
            obj.pop(key, None)
        for value in obj.values():
            _strip_recursive(value)
    elif isinstance(obj, list):
        for value in obj:
            _strip_recursive(value)


def _find_forbidden(obj: Any, path: str = "packet") -> list[str]:
    hits: list[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            here = f"{path}.{key}"
            if key in FORBIDDEN_ANYWHERE:
                hits.append(f"{here} leaked")
            hits.extend(_find_forbidden(value, here))
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            hits.extend(_find_forbidden(value, f"{path}[{i}]"))
    return hits


def _canonical_json(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def sha256_obj(obj: Any) -> str:
    return hashlib.sha256(_canonical_json(obj)).hexdigest()


def derive_blind_packet(full: dict[str, Any]) -> dict[str, Any]:
    """Return blind packet + hashes metadata wrapper.

    Blind body retains hypothesis, identities, artifacts, execution facts,
    controls, expected disproof, unresolved questions.
    """
    if not isinstance(full, dict):
        raise TypeError("full packet must be a dict")

    full_hash = sha256_obj(full)
    blind = copy.deepcopy(full)

    for key in STRIP_TOP_LEVEL:
        blind.pop(key, None)

    review = blind.get("review")
    if isinstance(review, dict):
        for key in STRIP_REVIEW_KEYS:
            review.pop(key, None)
        # Keep role names and independence status; strip confidence/verdict.
        # Do not include adjudicator conclusion fields if present.
        review.pop("adjudicator_conclusion", None)
        review.pop("final_verdict", None)

    claim = blind.get("claim")
    if isinstance(claim, dict):
        for key in STRIP_CLAIM_KEYS:
            claim.pop(key, None)
        # Keep claim_boundary, evidence_status, unresolved_conditions
        claim.pop("recommended_trap_number", None)
        claim.pop("persuasive_summary", None)

    # Quarantine any nested narrative fields
    for path_key in ("notes", "narrative", "summary"):
        blind.pop(path_key, None)
    _strip_recursive(blind)

    blind_hash = sha256_obj(blind)
    return {
        "schema_version": "1.0",
        "kind": "blind_review_packet",
        "full_packet_sha256": full_hash,
        "blind_packet_sha256": blind_hash,
        "independence_note": (
            "This packet strips proposer confidence/verdict and final "
            "disposition to reduce anchoring. It does not guarantee "
            "independent review."
        ),
        "packet": blind,
    }


def assert_no_leak(blind_wrapper: dict[str, Any]) -> list[str]:
    """Return list of leak descriptions (empty if clean).

    Checks claim.disposition and every forbidden anchoring key at any depth of
    the packet body, and the raw wrapper text for the most direct of them.
    """
    leaks: list[str] = []
    packet = blind_wrapper.get("packet") or {}
    claim = packet.get("claim") if isinstance(packet, dict) else None
    if isinstance(claim, dict) and "disposition" in claim:
        leaks.append("claim.disposition leaked")
    leaks.extend(_find_forbidden(packet))
    raw = json.dumps(blind_wrapper, sort_keys=True)
    if not leaks:
        for key in ("proposer_confidence", "proposer_verdict", "recommended_trap_number"):
            if f'"{key}"' in raw:
                leaks.append(f"{key} string present in blind wrapper")
    return leaks
