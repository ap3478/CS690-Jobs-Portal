"""Write the API's OpenAPI description to docs/openapi.json (backend handout 2b).

Importing the app does not connect to the database, so this needs no running services.
Run from the repository root: PYTHONPATH=src python scripts/export_openapi.py
"""
from __future__ import annotations

import json
from pathlib import Path

from jobsboard.api import app

out = Path(__file__).resolve().parent.parent / "docs" / "openapi.json"
out.write_text(json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n")
print(f"wrote {out.relative_to(out.parent.parent)}")
