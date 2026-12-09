"""Compatibility entry point: compound audit work lives inside Stage 2."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name("integrate-stage-two-audit.py")),run_name="__main__")
