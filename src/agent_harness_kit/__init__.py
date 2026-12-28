"""Agent Harness Kit: Safe, Non-Destructive Production Agent Harness Installer & Compiler."""

from agent_harness_kit.compiler import compile_repo_harness, run_doctor, write_parity_manifest
from agent_harness_kit.installer import detect_existing_harness, install_harness

__version__ = "1.1.0"

__all__ = [
    "__version__",
    "compile_repo_harness",
    "detect_existing_harness",
    "install_harness",
    "run_doctor",
    "write_parity_manifest",
]
