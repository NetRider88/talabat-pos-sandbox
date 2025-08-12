# Talabat POS Sandbox

A minimal FastAPI-based sandbox for new integrators to validate Talabat POS Middleware (POSMW) configurations against required pre-production checks before booking time with an engineer.

- Title: Talabat POS Sandbox
- Branding: Talabat look and feel
- Flow: Configure → Run mandatory test suite → When all pass → Show booking link for production validation

## Quickstart

```bash
# Create and activate venv (macOS)
python3 -m venv .venv
source .venv/bin/activate

# Install
pip install -r requirements.txt

# Run
uvicorn app.main:app --reload --port 8080

# Open UI
open http://localhost:8080
```

## Configuration
Provide the following via the UI or a `.env` file:
- POSMW Base URL (Sandbox)
- Client ID
- Client Secret
- Branch ID
- Shared Secret / Signing key (if applicable)

You can also set environment variables in a `.env` file:
```
POSMW_BASE_URL=
POSMW_CLIENT_ID=
set-in-env
set-in-env
POSMW_SHARED_SECRET=
set-in-env
```

## Tests (summary)
The suite performs mandatory checks referencing Talabat POSMW docs:
- Authentication token retrieval
- Merchant/branch metadata fetch
- Menu retrieval and basic schema validation
- Orders webhook verification (echo simulation)
- Order lifecycle endpoints (create test order, status updates if supported)
- Health/heartbeat endpoint (if available)

All must pass for the booking link to be revealed.

## Project Structure
```
app/
  main.py            # FastAPI app, routes
  deps.py            # Settings, shared clients
  api_client.py      # Thin POSMW client
  testsuite.py       # Orchestrates mandatory tests
  models.py          # Pydantic models
  templates/
    index.html       # Talabat-branded UI
static/
  styles.css
requirements.txt
README.md
```

## Notes
- This tool simulates and validates against public docs. On success, integrators can proceed to book a production validation slot. 