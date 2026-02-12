#!/usr/bin/env python3
"""
Detect the frontend framework and bundler in a project.

This standalone script runs the framework detection step of the workflow
against a real project directory.

Usage:
    python scripts/detect_framework.py /path/to/my-react-app
    python scripts/detect_framework.py .
    python scripts/detect_framework.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT))

from src.detection import CT_FRAMEWORKS, detect_framework, is_dependency_installed
from src.detection.frameworks import DependencySpec

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("detect")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "project_path",
        type=Path,
        help="Root directory of the project to analyze",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable debug-level logging",
    )
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    project = args.project_path.resolve()
    if not project.is_dir():
        logger.error("Directory does not exist: %s", project)
        return 1

    print(f"\nAnalyzing project: {project}\n")

    # Show all supported frameworks
    print("Supported frameworks:")
    for fw in CT_FRAMEWORKS:
        bundlers = ", ".join(fw.supported_bundlers)
        print(f"  - {fw.name:12s}  mount: {fw.mount_module:20s}  bundlers: {bundlers}  status: {fw.support_status}")

    print()

    # Run detection
    result = detect_framework(project)

    if result.detected:
        print(f"Detected framework:  {result.framework.name}")
        print(f"Framework type:      {result.framework.framework_type}")
        print(f"Mount module:        {result.framework.mount_module}")
        print(f"Bundler:             {result.bundler}")
        print(f"Support status:      {result.framework.support_status}")
    else:
        print("No supported component framework detected.")
        print("\nChecking individual dependencies:")
        for dep_name in ["react", "vue", "@angular/core", "svelte", "next", "vite", "webpack"]:
            dep = DependencySpec(package=dep_name, min_version=">=0.0.0")
            satisfied, version = is_dependency_installed(dep, project)
            status = f"v{version}" if satisfied and version else "not found"
            print(f"  {dep_name:25s}  {status}")

    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
