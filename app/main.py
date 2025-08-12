from __future__ import annotations

import os
from typing import Dict, Any

from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .deps import get_settings
from .testsuite import run_mandatory_tests
from .models import SandboxConfig, TestRunResult

app = FastAPI(title="talabat pos sandbox")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(os.path.dirname(BASE_DIR), "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, settings = Depends(get_settings)):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "title": "talabat pos sandbox",
            "booking_url": settings.booking_url or "",
            "defaults": {
                "posmw_base_url": settings.posmw_base_url or "http://127.0.0.1:8080/mock",
                "client_id": settings.client_id or "demo-client",
                "client_secret": settings.client_secret or "demo-secret",
                "branch_id": settings.branch_id or "12345",
                "shared_secret": settings.shared_secret or "s3cr3t",
            },
        },
    )


@app.post("/api/run-tests", response_model=TestRunResult)
async def run_tests(config: SandboxConfig):
    try:
        result = await run_mandatory_tests(config)
        return result
    except HTTPException:
        raise
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))


@app.post("/api/webhook/echo")
async def webhook_echo(payload: Dict[str, Any]):
    return JSONResponse({"received": payload})


# --- Mock POSMW endpoints for local end-to-end demo ---
@app.post("/mock/oauth/token")
async def mock_token():
    return {"access_token": "mocktoken-abc123"}


@app.get("/mock/posmw/branches/{branch_id}")
async def mock_branch(branch_id: str):
    return {"id": branch_id, "name": "Mock Branch", "country": "AE"}


@app.get("/mock/posmw/branches/{branch_id}/menu")
async def mock_menu(branch_id: str):
    return {
        "categories": [
            {"id": "c1", "name": "Burgers"},
            {"id": "c2", "name": "Sides"}
        ],
        "items": [
            {"id": "i1", "name": "Cheeseburger", "price": 20.0, "categoryId": "c1"},
            {"id": "i2", "name": "Fries", "price": 8.0, "categoryId": "c2"}
        ]
    }


@app.get("/mock/posmw/branches/{branch_id}/status")
async def mock_branch_status(branch_id: str):
    return {"branchId": branch_id, "open": True, "delivery": True, "pickup": True}


@app.post("/mock/posmw/orders/{order_id}/accept")
async def mock_order_accept(order_id: str):
    return {"orderId": order_id, "accepted": True}


@app.post("/mock/posmw/orders/{order_id}/status")
async def mock_order_status(order_id: str, payload: Dict[str, Any]):
    return {"orderId": order_id, "status": payload.get("status")}


@app.post("/mock/posmw/orders/{order_id}/delivered")
async def mock_order_delivered(order_id: str):
    return {"orderId": order_id, "delivered": True}


@app.get("/mock/health")
async def mock_health():
    return {"status": "ok"} 