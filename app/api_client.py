from __future__ import annotations

from typing import Dict, Any

import httpx


class POSMWClient:
    def __init__(self, base_url: str, client_id: str, client_secret: str):
        self.base_url = base_url.rstrip("/")
        self.client_id = client_id
        self.client_secret = client_secret
        self._token: str | None = None

    async def _request(self, method: str, url: str, **kwargs) -> httpx.Response:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.request(method, url, **kwargs)
            response.raise_for_status()
            return response

    async def obtain_token(self) -> str:
        token_url = f"{self.base_url}/oauth/token"
        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }
        resp = await self._request("POST", token_url, data=data)
        token = resp.json().get("access_token")
        if not token:
            raise httpx.HTTPError("Missing access_token in response")
        self._token = token
        return token

    def _auth_headers(self) -> Dict[str, str]:
        if not self._token:
            raise RuntimeError("Token not obtained yet")
        return {"Authorization": f"Bearer {self._token}", "Content-Type": "application/json"}

    async def get_branch(self, branch_id: str) -> Dict[str, Any]:
        url = f"{self.base_url}/posmw/branches/{branch_id}"
        resp = await self._request("GET", url, headers=self._auth_headers())
        return resp.json()

    async def get_menu(self, branch_id: str) -> Dict[str, Any]:
        url = f"{self.base_url}/posmw/branches/{branch_id}/menu"
        resp = await self._request("GET", url, headers=self._auth_headers())
        return resp.json()

    async def get_branch_status(self, branch_id: str) -> Dict[str, Any]:
        url = f"{self.base_url}/posmw/branches/{branch_id}/status"
        resp = await self._request("GET", url, headers=self._auth_headers())
        return resp.json()

    async def accept_order(self, order_id: str) -> Dict[str, Any]:
        url = f"{self.base_url}/posmw/orders/{order_id}/accept"
        resp = await self._request("POST", url, headers=self._auth_headers(), json={})
        return resp.json() if resp.content else {"ok": True}

    async def update_order_status(self, order_id: str, status_value: str) -> Dict[str, Any]:
        url = f"{self.base_url}/posmw/orders/{order_id}/status"
        payload = {"status": status_value}
        resp = await self._request("POST", url, headers=self._auth_headers(), json=payload)
        return resp.json() if resp.content else payload

    async def mark_order_delivered(self, order_id: str) -> Dict[str, Any]:
        url = f"{self.base_url}/posmw/orders/{order_id}/delivered"
        resp = await self._request("POST", url, headers=self._auth_headers(), json={})
        return resp.json() if resp.content else {"delivered": True}

    async def health(self) -> Dict[str, Any]:
        url = f"{self.base_url}/health"
        resp = await self._request("GET", url)
        return resp.json() 