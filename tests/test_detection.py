"""Tests for framework detection logic."""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.detection.detect import detect_framework, DetectionResult
from src.detection.frameworks import CT_FRAMEWORKS, is_dependency_installed, DependencySpec


def test_detect_react_with_vite():
    """Should detect React + Vite when both are installed."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project = Path(tmpdir)

        # Create fake node_modules with package.json files
        for pkg, version in [("react", "18.2.0"), ("react-dom", "18.2.0"), ("vite", "5.0.0")]:
            pkg_dir = project / "node_modules" / pkg
            pkg_dir.mkdir(parents=True)
            (pkg_dir / "package.json").write_text(json.dumps({"name": pkg, "version": version}))

        result = detect_framework(project)
        assert result.detected
        assert result.framework.framework_type == "react"
        assert result.bundler == "vite"


def test_detect_nextjs():
    """Should detect Next.js as a template framework with webpack bundler."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project = Path(tmpdir)
        for pkg, version in [("next", "14.0.0"), ("react", "18.2.0"), ("react-dom", "18.2.0")]:
            pkg_dir = project / "node_modules" / pkg
            pkg_dir.mkdir(parents=True)
            (pkg_dir / "package.json").write_text(json.dumps({"name": pkg, "version": version}))

        result = detect_framework(project)
        assert result.detected
        assert result.framework.framework_type == "nextjs"
        assert result.bundler == "webpack"


def test_no_framework():
    """Should return empty detection for a project with no frameworks."""
    with tempfile.TemporaryDirectory() as tmpdir:
        result = detect_framework(tmpdir)
        assert not result.detected
        assert result.framework is None


def test_is_dependency_installed():
    """Should check installed version against minimum requirement."""
    with tempfile.TemporaryDirectory() as tmpdir:
        project = Path(tmpdir)
        pkg_dir = project / "node_modules" / "react"
        pkg_dir.mkdir(parents=True)
        (pkg_dir / "package.json").write_text(json.dumps({"name": "react", "version": "18.2.0"}))

        dep = DependencySpec(package="react", min_version=">=16.0.0")
        satisfied, version = is_dependency_installed(dep, project)
        assert satisfied
        assert version == "18.2.0"


if __name__ == "__main__":
    test_detect_react_with_vite()
    test_detect_nextjs()
    test_no_framework()
    test_is_dependency_installed()
    print("All detection tests passed.")
