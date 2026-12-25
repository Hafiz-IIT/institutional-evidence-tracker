from __future__ import annotations
import hashlib
import hmac
import json
from institutional_evidence_tracker import InstitutionalCase

def build_packet(case: InstitutionalCase) -> dict:
    evidence = [{
        "evidence_id": item.evidence_id,
        "description": item.description,
        "provenance": item.provenance,
        "submitted_by": item.submitted_by,
        "verified": item.verified,
        "verified_by": item.verified_by,
    } for item in sorted(case.evidence.values(), key=lambda item: item.evidence_id)]
    payload = {
        "case_id": case.case_id,
        "decision_owner": case.decision_owner,
        "required_evidence_ids": sorted(case.required_evidence_ids),
        "evidence": evidence,
        "blocking_dependencies": sorted(case.blocking_dependencies),
        "status": case.status().value,
        "next_action": case.next_action(),
        "audit": list(case.audit),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    payload["sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return payload


def verify_packet(packet: dict) -> bool:
    """Verify packet integrity against its canonical SHA-256 digest.

    This detects accidental or malicious modification of the exported payload;
    it is not a digital signature and does not authenticate the packet author.
    """
    if not isinstance(packet, dict):
        return False
    supplied = packet.get("sha256")
    if not isinstance(supplied, str) or len(supplied) != 64:
        return False
    payload = {key: value for key, value in packet.items() if key != "sha256"}
    try:
        canonical = json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            allow_nan=False,
        )
    except (TypeError, ValueError):
        return False
    expected = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return hmac.compare_digest(expected, supplied)


def canonical_packet_bytes(packet: dict) -> bytes:
    """Return canonical UTF-8 bytes for archival, hashing or external signing."""
    if not isinstance(packet, dict):
        raise TypeError("packet must be a mapping")
    payload = {key: value for key, value in packet.items() if key != "sha256"}
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
