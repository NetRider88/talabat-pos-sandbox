from __future__ import annotations

import os
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseModel):
    posmw_base_url: str | None = os.getenv("POSMW_BASE_URL")
    client_id: str | None = os.getenv("POSMW_CLIENT_ID")
    client_secret: str | None = os.getenv("POSMW_CLIENT_SECRET")
    branch_id: str | None = os.getenv("POSMW_BRANCH_ID")
    shared_secret: str | None = os.getenv("POSMW_SHARED_SECRET")
    booking_url: str | None = os.getenv("BOOKING_URL", "")


def get_settings() -> Settings:
    return Settings() 