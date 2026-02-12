#!/usr/bin/env python3
"""
Run the full Cypress Component Test Execution workflow.

Demonstrates the six-step pipeline end-to-end:
  1. Configure component testing
  2. Detect framework and bundler
  3. Start the component dev server
  4. Mount and render components
  5. Execute assertions and interactions
  6. Report results

Usage:
    python scripts/run_workflow.py
    python scripts/run_workflow.py --config config/default.yaml
    python scripts/run_workflow.py --project /path/to/project --framework react
    python scripts/run_workflow.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Ensure the repository root is on sys.path
_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT))

from src.config import load_config, resolve_config
from src.detection import detect_framework
from src.devserver import create_dev_server
from src.mounting import MountOptions, mount_component
from src.assertions import (
    AssertionResult,
    cy_click,
    cy_get,
    cy_should,
    cy_type,
    clear_command_log,
)
from src.reporting import ReportEntry, TestReporter, TestStatus

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("workflow")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config", type=Path, default=_REPO_ROOT / "config" / "default.yaml",
        help="Path to YAML configuration file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--project", type=Path, default=None,
        help="Path to the target project for framework detection",
    )
    parser.add_argument(
        "--framework", type=str, default=None,
        help="Override detected framework (react, vue3, angular, svelte)",
    )
    parser.add_argument(
        "--bundler", type=str, default=None,
        help="Override detected bundler (vite, webpack)",
    )
    parser.add_argument(
        "--spec", type=str, default="Button.cy.tsx",
        help="Spec file to simulate (default: Button.cy.tsx)",
    )
    args = parser.parse_args()

    # -----------------------------------------------------------------------
    # Step 1: Configure component testing
    # -----------------------------------------------------------------------
    logger.info("=" * 70)
    logger.info("STEP 1: Configure Component Testing")
    logger.info("=" * 70)

    raw_config = load_config(args.config)
    overrides = {}
    if args.framework:
        overrides["framework"] = args.framework
    if args.bundler:
        overrides["bundler"] = args.bundler

    config = resolve_config(raw_config, overrides)
    logger.info("Resolved viewport: %dx%d", config.viewport.width, config.viewport.height)
    logger.info("Spec pattern: %s", config.spec_pattern)
    logger.info("Slow-test threshold: %dms", config.slow_test_threshold_ms)

    # -----------------------------------------------------------------------
    # Step 2: Detect framework and bundler
    # -----------------------------------------------------------------------
    logger.info("")
    logger.info("=" * 70)
    logger.info("STEP 2: Detect Framework and Bundler")
    logger.info("=" * 70)

    framework_type = config.dev_server.framework
    bundler = config.dev_server.bundler

    if args.project:
        detection = detect_framework(args.project)
        if detection.detected:
            framework_type = detection.framework.framework_type
            bundler = detection.bundler or bundler
            logger.info("Auto-detected: %s with %s", detection.framework.name, bundler)
        else:
            logger.warning("No framework detected; falling back to config/CLI values")

    if not framework_type:
        framework_type = "react"
        logger.info("No framework specified; defaulting to '%s'", framework_type)
    else:
        logger.info("Using framework: %s, bundler: %s", framework_type, bundler)

    # -----------------------------------------------------------------------
    # Step 3: Start component dev server
    # -----------------------------------------------------------------------
    logger.info("")
    logger.info("=" * 70)
    logger.info("STEP 3: Start Component Dev Server")
    logger.info("=" * 70)

    project_dir = str(args.project or _REPO_ROOT)
    server = create_dev_server(
        framework=framework_type,
        bundler=bundler,
        project_path=project_dir,
        public_path_route=config.dev_server.public_path_route,
    )
    server.start()

    spec_info = server.serve_spec(args.spec)
    logger.info("Spec URL: %s", spec_info["url"])

    # -----------------------------------------------------------------------
    # Step 4: Mount and render components
    # -----------------------------------------------------------------------
    logger.info("")
    logger.info("=" * 70)
    logger.info("STEP 4: Mount and Render Components")
    logger.info("=" * 70)

    mount_opts = MountOptions(
        props={"label": "Click Me", "variant": "primary", "disabled": False},
        strict=True,
    )
    mount_result = mount_component(framework_type, "Button", mount_opts)
    logger.info("Component '%s' mounted via %s adapter", mount_result.component, mount_result.framework)

    # -----------------------------------------------------------------------
    # Step 5: Execute assertions and interactions
    # -----------------------------------------------------------------------
    logger.info("")
    logger.info("=" * 70)
    logger.info("STEP 5: Execute Assertions and Interactions")
    logger.info("=" * 70)

    reporter = TestReporter(spec_name=args.spec, format=config.reporting.format)
    reporter.start()
    clear_command_log()

    # --- Test: renders with correct text ---
    elements = cy_get("[data-testid='button']")
    result = cy_should(elements, "have.text", "Click Me")
    reporter.add_result(ReportEntry(
        title="renders with correct text",
        suite="Button Component",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=12.5,
        error=result.message if not result.passed else None,
    ))

    # --- Test: has primary variant class ---
    elements = cy_get(".btn")
    result = cy_should(elements, "have.class", "btn-primary")
    reporter.add_result(ReportEntry(
        title="applies primary variant class",
        suite="Button Component",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=8.3,
        error=result.message if not result.passed else None,
    ))

    # --- Test: handles click event ---
    elements = cy_get("[data-testid='button']")
    cy_click(elements)
    result = cy_should(elements, "exist")
    reporter.add_result(ReportEntry(
        title="handles click events",
        suite="Button Component",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=23.1,
    ))

    # --- Test: is visible ---
    elements = cy_get("[data-testid='button']")
    result = cy_should(elements, "be.visible")
    reporter.add_result(ReportEntry(
        title="is visible when rendered",
        suite="Button Component",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=5.7,
    ))

    # --- Test: accepts text input (input component) ---
    mount_component(framework_type, "TextInput", MountOptions(props={"placeholder": "Enter name"}))
    elements = cy_get("input[type='text']")
    cy_type(elements, "Cypress User")
    result = cy_should(elements, "have.text", "Cypress User")
    reporter.add_result(ReportEntry(
        title="accepts typed input",
        suite="TextInput Component",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=45.2,
    ))

    # -----------------------------------------------------------------------
    # Step 6: Review results
    # -----------------------------------------------------------------------
    logger.info("")
    logger.info("=" * 70)
    logger.info("STEP 6: Review Results")
    logger.info("=" * 70)

    report = reporter.render()
    print(report)

    # Clean up
    server.stop()

    exit_code = reporter.get_exit_code()
    logger.info("Workflow complete. Exit code: %d", exit_code)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
