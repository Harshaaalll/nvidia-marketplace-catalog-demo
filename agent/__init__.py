"""The demo agent: a catalog API and an MCP server over the built catalog.

The agent shares two small modules with the pipeline (`rf_catalog.basis`, `rf_catalog.summary_facts`).
The pipeline package lives in `<repo>/src`. That folder is put on the import path here, so the MCP server
starts from any working folder with only the repo root on PYTHONPATH, even when the repo was not pip-installed.
"""
import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
