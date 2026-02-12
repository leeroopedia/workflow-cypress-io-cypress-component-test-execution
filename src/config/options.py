"""
Configuration options for Cypress component testing.

Mirrors the option definitions in Cypress's ``packages/config/src/options.ts``.
Component testing uses different defaults from E2E testing -- for example a
smaller viewport (500x500 instead of 1000x660) and a faster slow-test
threshold (250 ms instead of 10 000 ms).

Source reference:
    packages/config/src/options.ts  (lines 169-175, 423-426, 486-494, 550-554)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Default values (from Cypress source)
# ---------------------------------------------------------------------------

DEFAULT_SPEC_PATTERN = "**/*.cy.{js,jsx,ts,tsx}"
DEFAULT_INDEX_HTML = "cypress/support/component-index.html"
DEFAULT_DEV_SERVER_ROUTE = "/__cypress/src"
DEFAULT_VIEWPORT_WIDTH = 500
DEFAULT_VIEWPORT_HEIGHT = 500
DEFAULT_SLOW_TEST_THRESHOLD_MS = 250


@dataclass
class ViewportConfig:
    """Viewport dimensions used when rendering components under test."""

    width: int = DEFAULT_VIEWPORT_WIDTH
    height: int = DEFAULT_VIEWPORT_HEIGHT


@dataclass
class DevServerConfig:
    """Dev-server settings controlling how components are compiled and served."""

    bundler: str = "vite"
    framework: Optional[str] = None
    public_path_route: str = DEFAULT_DEV_SERVER_ROUTE


@dataclass
class ReportingConfig:
    """Options governing how test results are collected and displayed."""

    format: str = "spec"
    screenshot_on_failure: bool = True
    record_to_cloud: bool = False


@dataclass
class ComponentTestConfig:
    """Fully-resolved configuration for a component test run.

    This mirrors the resolved config object produced by Cypress's internal
    ``setupFullConfigWithDefaults`` function (packages/config/src/project/utils.ts).
    """

    spec_pattern: str = DEFAULT_SPEC_PATTERN
    index_html_file: str = DEFAULT_INDEX_HTML
    slow_test_threshold_ms: int = DEFAULT_SLOW_TEST_THRESHOLD_MS
    viewport: ViewportConfig = field(default_factory=ViewportConfig)
    dev_server: DevServerConfig = field(default_factory=DevServerConfig)
    reporting: ReportingConfig = field(default_factory=ReportingConfig)


def load_config(config_path: Path) -> Dict[str, Any]:
    """Load a YAML configuration file and return its contents as a dict.

    Args:
        config_path: Path to a YAML config file.

    Returns:
        Parsed YAML content as a dictionary.

    Raises:
        FileNotFoundError: If *config_path* does not exist.
        yaml.YAMLError: If the file contains invalid YAML.
    """
    logger.info("Loading configuration from %s", config_path)
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    with open(config_path, "r") as fh:
        return yaml.safe_load(fh)


def resolve_config(
    raw: Optional[Dict[str, Any]] = None,
    overrides: Optional[Dict[str, Any]] = None,
) -> ComponentTestConfig:
    """Merge raw config values with defaults to produce a resolved config.

    Resolution order (highest priority last):
        1. Built-in defaults (``ComponentTestConfig`` field defaults)
        2. Values from the config file (*raw*)
        3. CLI / programmatic *overrides*

    This mirrors Cypress's three-layer resolution:
    ``defaults → config file → CLI flags``.

    Args:
        raw: Dictionary loaded from a config file (may be ``None``).
        overrides: Ad-hoc overrides (e.g. from CLI arguments).

    Returns:
        A fully-resolved ``ComponentTestConfig`` instance.
    """
    raw = raw or {}
    overrides = overrides or {}

    component_raw = raw.get("component", {})
    viewport_raw = raw.get("viewport", {})
    ds_raw = raw.get("dev_server", {})
    report_raw = raw.get("reporting", {})

    viewport = ViewportConfig(
        width=overrides.get("viewport_width", viewport_raw.get("width", DEFAULT_VIEWPORT_WIDTH)),
        height=overrides.get("viewport_height", viewport_raw.get("height", DEFAULT_VIEWPORT_HEIGHT)),
    )

    dev_server = DevServerConfig(
        bundler=overrides.get("bundler", ds_raw.get("bundler", "vite")),
        framework=overrides.get("framework", ds_raw.get("framework")),
        public_path_route=ds_raw.get("public_path_route", DEFAULT_DEV_SERVER_ROUTE),
    )

    reporting = ReportingConfig(
        format=overrides.get("reporter", report_raw.get("format", "spec")),
        screenshot_on_failure=report_raw.get("screenshot_on_failure", True),
        record_to_cloud=report_raw.get("record_to_cloud", False),
    )

    config = ComponentTestConfig(
        spec_pattern=overrides.get(
            "spec_pattern",
            component_raw.get("spec_pattern", DEFAULT_SPEC_PATTERN),
        ),
        index_html_file=component_raw.get("index_html_file", DEFAULT_INDEX_HTML),
        slow_test_threshold_ms=raw.get("thresholds", {}).get(
            "slow_test_ms", DEFAULT_SLOW_TEST_THRESHOLD_MS
        ),
        viewport=viewport,
        dev_server=dev_server,
        reporting=reporting,
    )

    logger.info("Resolved config: spec_pattern=%s, bundler=%s, framework=%s",
                config.spec_pattern, config.dev_server.bundler, config.dev_server.framework)
    return config
