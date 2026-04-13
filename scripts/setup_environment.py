#!/usr/bin/env python3
"""Provision the local environment for fuck-report-skill.

Run from the skill root:
    python3 scripts/setup_environment.py
"""

from __future__ import annotations

import importlib.util
import argparse
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class PythonPackage:
    package: str
    import_name: str


PYTHON_PACKAGES = [
    PythonPackage("python-docx", "docx"),
    PythonPackage("pdf2image", "pdf2image"),
    PythonPackage("pillow", "PIL"),
    PythonPackage("matplotlib", "matplotlib"),
    PythonPackage("numpy", "numpy"),
    PythonPackage("pandas", "pandas"),
    PythonPackage("scipy", "scipy"),
    PythonPackage("seaborn", "seaborn"),
    PythonPackage("pyyaml", "yaml"),
    PythonPackage("openpyxl", "openpyxl"),
    PythonPackage("xlrd", "xlrd"),
    PythonPackage("lxml", "lxml"),
    PythonPackage("pypdf", "pypdf"),
    PythonPackage("pdfplumber", "pdfplumber"),
    PythonPackage("reportlab", "reportlab"),
]

REQUIRED_TOOLS = {
    "soffice": {
        "darwin": ["brew", "install", "--cask", "libreoffice"],
        "linux": ["sudo", "apt-get", "install", "-y", "libreoffice"],
    },
    "pdftoppm": {
        "darwin": ["brew", "install", "poppler"],
        "linux": ["sudo", "apt-get", "install", "-y", "poppler-utils"],
    },
}

OPTIONAL_TOOLS = {
    "magick": {
        "darwin": ["brew", "install", "imagemagick"],
        "linux": ["sudo", "apt-get", "install", "-y", "imagemagick"],
    },
    "fc-match": {
        "darwin": ["brew", "install", "fontconfig"],
        "linux": ["sudo", "apt-get", "install", "-y", "fontconfig"],
    },
}


def run(cmd: list[str], *, check: bool = False) -> subprocess.CompletedProcess[str]:
    print("+ " + " ".join(cmd))
    return subprocess.run(cmd, check=check, text=True)


def run_any(commands: list[list[str]]) -> bool:
    for command in commands:
        result = run(command, check=False)
        if result.returncode == 0:
            return True
    return False


def importable(import_name: str) -> bool:
    return importlib.util.find_spec(import_name) is not None


def install_python_packages(*, check_only: bool = False) -> None:
    missing = [pkg.package for pkg in PYTHON_PACKAGES if not importable(pkg.import_name)]
    if not missing:
        print("Python packages: OK")
        return
    print("Missing Python packages: " + ", ".join(missing))
    if check_only:
        return

    uv = shutil.which("uv")
    commands: list[list[str]] = []
    if uv:
        commands.append([uv, "pip", "install", "--python", sys.executable, *missing])
    commands.extend(
        [
            [sys.executable, "-m", "pip", "install", "--user", "--break-system-packages", *missing],
            [sys.executable, "-m", "pip", "install", "--user", *missing],
            [sys.executable, "-m", "pip", "install", *missing],
        ]
    )
    if not run_any(commands):
        raise RuntimeError("Failed to install required Python packages.")


def install_tool(tool: str, command_by_os: dict[str, list[str]], *, check_only: bool = False) -> None:
    if shutil.which(tool):
        return
    print(f"Missing system tool: {tool}")
    if check_only:
        return
    os_name = platform.system().lower()
    command = command_by_os.get("darwin" if os_name == "darwin" else "linux")
    if not command:
        print(f"Missing {tool}; no installer configured for {platform.system()}.")
        return
    if command[0] == "brew" and not shutil.which("brew"):
        print(f"Missing {tool}; Homebrew is not available for automatic install.")
        return
    if command[0] == "sudo" and not shutil.which("sudo"):
        print(f"Missing {tool}; sudo is not available for automatic install.")
        return
    run(command, check=False)


def install_system_tools(*, check_only: bool = False) -> None:
    for tool, command_by_os in {**REQUIRED_TOOLS, **OPTIONAL_TOOLS}.items():
        install_tool(tool, command_by_os, check_only=check_only)


def detect_cjk_font() -> bool:
    candidates = [
        "PingFang SC",
        "Songti SC",
        "Hiragino Sans GB",
        "Source Han Sans SC",
        "Source Han Serif SC",
        "Noto Sans CJK SC",
        "Noto Serif CJK SC",
        "SimSun",
        "Microsoft YaHei",
    ]
    fc_match = shutil.which("fc-match")
    if fc_match:
        for candidate in candidates:
            result = subprocess.run(
                [fc_match, candidate, "--format=%{family[0]}"],
                check=False,
                capture_output=True,
                text=True,
            )
            value = result.stdout.strip()
            if value and "lastresort" not in value.lower() and "unknown" not in value.lower():
                print(f"CJK font: {value}")
                return True
    if platform.system().lower() == "darwin":
        for family in candidates:
            result = subprocess.run(
                ["system_profiler", "SPFontsDataType"],
                check=False,
                capture_output=True,
                text=True,
            )
            if family in result.stdout:
                print(f"CJK font: {family}")
                return True
    print("CJK font: not confirmed. Install a Chinese-capable font before rendering Chinese figures or DOCX.")
    return False


def final_check() -> int:
    importlib.invalidate_caches()
    failed: list[str] = []
    for pkg in PYTHON_PACKAGES:
        if not importable(pkg.import_name):
            failed.append(f"python:{pkg.package}")
    for tool in REQUIRED_TOOLS:
        if not shutil.which(tool):
            failed.append(f"tool:{tool}")

    if failed:
        print("Environment setup incomplete:")
        for item in failed:
            print(f"- {item}")
        return 1

    detect_cjk_font()
    print("Environment setup complete.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Install and check dependencies for fuck-report-skill.")
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Report missing dependencies without installing anything.",
    )
    args = parser.parse_args()

    os.environ.setdefault("PIP_DISABLE_PIP_VERSION_CHECK", "1")
    install_python_packages(check_only=args.check_only)
    install_system_tools(check_only=args.check_only)
    return final_check()


if __name__ == "__main__":
    raise SystemExit(main())
