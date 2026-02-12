"""Tests for the mount adapter registry and mount orchestration."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.mounting import MountOptions, MountResult, mount_component
from src.mounting.registry import get_adapter


def test_react_adapter_registered():
    """React adapter should be available by default."""
    adapter = get_adapter("react")
    assert adapter.mount_module == "cypress/react"


def test_vue_adapter_registered():
    """Vue adapter should be available by default."""
    adapter = get_adapter("vue3")
    assert adapter.mount_module == "cypress/vue"


def test_mount_react_component():
    """Mounting a React component should return a valid MountResult."""
    result = mount_component(
        "react", "MyButton",
        MountOptions(props={"label": "Hello"}, strict=True),
    )
    assert isinstance(result, MountResult)
    assert result.component == "MyButton"
    assert result.framework == "react"
    assert result.mount_data.get("wrapper") == "React.StrictMode"


def test_mount_angular_component():
    """Mounting an Angular component should use the Angular adapter."""
    result = mount_component(
        "angular", "AppComponent",
        MountOptions(props={"title": "Test App"}),
    )
    assert result.framework == "angular"
    assert result.mount_data.get("fixture") == "AppComponent"


def test_unknown_framework_raises():
    """Attempting to mount with an unregistered framework should raise."""
    try:
        mount_component("ember", "SomeComponent")
        assert False, "Expected ValueError"
    except ValueError:
        pass


if __name__ == "__main__":
    test_react_adapter_registered()
    test_vue_adapter_registered()
    test_mount_react_component()
    test_mount_angular_component()
    test_unknown_framework_raises()
    print("All mounting tests passed.")
