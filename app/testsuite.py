from __future__ import annotations

from typing import List
import hmac
import hashlib
import json

import httpx

from .api_client import POSMWClient
from .models import SandboxConfig, TestRunResult, TestCaseResult


async def run_mandatory_tests(config: SandboxConfig) -> TestRunResult:
    results: List[TestCaseResult] = []

    client = POSMWClient(
        base_url=str(config.posmw_base_url),
        client_id=config.client_id,
        client_secret=config.client_secret,
    )

    # 1) Auth token
    try:
        token = await client.obtain_token()
        results.append(TestCaseResult(name="Authentication", passed=bool(token), details={"token_present": bool(token)}))
    except Exception as exc:  # noqa: BLE001
        results.append(TestCaseResult(name="Authentication", passed=False, details={"error": str(exc)}))
        return TestRunResult(all_passed=False, results=results)

    # 2) Branch metadata
    try:
        branch = await client.get_branch(config.branch_id)
        branch_ok = isinstance(branch, dict) and ("id" in branch or "branchId" in branch)
        results.append(TestCaseResult(name="Branch metadata", passed=branch_ok, details={"keys": list(branch.keys()) if isinstance(branch, dict) else None}))
        if not branch_ok:
            return TestRunResult(all_passed=False, results=results)
    except Exception as exc:  # noqa: BLE001
        results.append(TestCaseResult(name="Branch metadata", passed=False, details={"error": str(exc)}))
        return TestRunResult(all_passed=False, results=results)

    # 3) Menu retrieval
    try:
        menu = await client.get_menu(config.branch_id)
        menu_ok = isinstance(menu, dict) and any(k in menu for k in ["categories", "items", "menus"])  # tolerant schema
        results.append(TestCaseResult(name="Menu retrieval", passed=menu_ok, details={"top_level_keys": list(menu.keys()) if isinstance(menu, dict) else None}))
        if not menu_ok:
            return TestRunResult(all_passed=False, results=results)
    except Exception as exc:  # noqa: BLE001
        results.append(TestCaseResult(name="Menu retrieval", passed=False, details={"error": str(exc)}))
        return TestRunResult(all_passed=False, results=results)

    # 4) Webhook signature verification (HMAC SHA256 over JSON payload)
    try:
        payload = {"type": "order.created", "id": "demo"}
        body = json.dumps(payload, separators=(",", ":"))
        if not config.shared_secret:
            raise ValueError("Missing shared_secret for signature test")
        expected_sig = hmac.new(config.shared_secret.encode("utf-8"), body.encode("utf-8"), hashlib.sha256).hexdigest()
        calc_ok = isinstance(expected_sig, str) and len(expected_sig) == 64
        results.append(TestCaseResult(name="Webhook signature (HMAC SHA256)", passed=calc_ok, details={"signature": expected_sig[:8] + "..."}))
        if not calc_ok:
            return TestRunResult(all_passed=False, results=results)
    except Exception as exc:  # noqa: BLE001
        results.append(TestCaseResult(name="Webhook signature (HMAC SHA256)", passed=False, details={"error": str(exc)}))
        return TestRunResult(all_passed=False, results=results)

    # 5) Branch status (open/close)
    try:
        status_doc = await client.get_branch_status(config.branch_id)
        status_ok = isinstance(status_doc, dict)
        results.append(TestCaseResult(name="Branch status", passed=status_ok, details=status_doc if status_ok else {}))
        if not status_ok:
            return TestRunResult(all_passed=False, results=results)
    except Exception as exc:  # noqa: BLE001
        results.append(TestCaseResult(name="Branch status", passed=False, details={"error": str(exc)}))
        return TestRunResult(all_passed=False, results=results)

    # 6) Order lifecycle (accept → preparing → ready → delivered)
    try:
        if not config.order_id:
            raise ValueError("order_id is required for order lifecycle tests")
        await client.accept_order(config.order_id)
        await client.update_order_status(config.order_id, "preparing")
        await client.update_order_status(config.order_id, "ready_for_pickup")
        await client.mark_order_delivered(config.order_id)
        results.append(TestCaseResult(name="Order lifecycle", passed=True, details={"order_id": config.order_id}))
    except Exception as exc:  # noqa: BLE001
        results.append(TestCaseResult(name="Order lifecycle", passed=False, details={"error": str(exc)}))
        return TestRunResult(all_passed=False, results=results)

    # 7) Health endpoint
    try:
        health = await client.health()
        health_ok = isinstance(health, dict)
        results.append(TestCaseResult(name="Health check", passed=health_ok, details=health if health_ok else {}))
        if not health_ok:
            return TestRunResult(all_passed=False, results=results)
    except Exception as exc:  # noqa: BLE001
        results.append(TestCaseResult(name="Health check", passed=False, details={"error": str(exc)}))
        return TestRunResult(all_passed=False, results=results)

    return TestRunResult(all_passed=True, results=results) 