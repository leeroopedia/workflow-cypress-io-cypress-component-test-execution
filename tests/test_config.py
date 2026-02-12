"""Tests for configuration loading and resolution."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config.options import (
    ComponentTestConfig,
    resolve_config,
    DEFAULT_SPEC_PATTERN,
    DEFAULT_VIEWPORT_WIDTH,
    DEFAULT_VIEWPORT_HEIGHT,
    DEFAULT_SLOW_TEST_THRESHOLD_MS,
)


def test_defaults():
    """Resolved config with no inputs should use built-in defaults."""
    config = resolve_config()
    assert config.spec_pattern == DEFAULT_SPEC_PATTERN
    assert config.viewport.width == DEFAULT_VIEWPORT_WIDTH
    assert config.viewport.height == DEFAULT_VIEWPORT_HEIGHT
    assert config.slow_test_threshold_ms == DEFAULT_SLOW_TEST_THRESHOLD_MS
    assert config.dev_server.bundler == "vite"


def test_overrides_take_precedence():
    """CLI overrides should beat config file values."""
    raw = {"viewport": {"width": 800, "height": 600}}
    overrides = {"viewport_width": 1024}
    config = resolve_config(raw, overrides)
    assert config.viewport.width == 1024   # override wins
    assert config.viewport.height == 600   # raw wins over default


def test_framework_override():
    """Framework specified via overrides should appear in resolved config."""
    config = resolve_config(overrides={"framework": "angular"})
    assert config.dev_server.framework == "angular"


if __name__ == "__main__":
    test_defaults()
    test_overrides_take_precedence()
    test_framework_override()
    print("All config tests passed.")
