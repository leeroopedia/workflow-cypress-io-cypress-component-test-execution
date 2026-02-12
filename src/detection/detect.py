"""
Framework and bundler auto-detection.

Mirrors ``detectFramework`` from
``packages/scaffold-config/src/detect.ts`` (lines 35-82).

Detection strategy:
1. Check **template** frameworks first (e.g. Next.js, Angular) -- these
   ship with a single pre-determined bundler so detection is unambiguous.
2. Fall back to **library** frameworks (React, Vue, Svelte) and infer the
   bundler from the project's installed packages.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from .frameworks import (
    CT_FRAMEWORKS,
    FrameworkDefinition,
    is_dependency_installed,
)

logger = logging.getLogger(__name__)

BUNDLER_PACKAGES = {
    "vite": "vite",
    "webpack": "webpack",
}


@dataclass
class DetectionResult:
    """Outcome of framework/bundler auto-detection."""

    framework: Optional[FrameworkDefinition] = None
    bundler: Optional[str] = None

    @property
    def detected(self) -> bool:
        return self.framework is not None


def _detect_bundler(project_path: Path) -> Optional[str]:
    """Infer the bundler by checking which bundler package is installed."""
    for bundler_name, package_name in BUNDLER_PACKAGES.items():
        pkg_dir = project_path / "node_modules" / package_name
        if pkg_dir.exists():
            logger.debug("Detected bundler: %s (via %s)", bundler_name, pkg_dir)
            return bundler_name
    return None


def detect_framework(
    project_path: str | Path,
    frameworks: Optional[List[FrameworkDefinition]] = None,
) -> DetectionResult:
    """Auto-detect the frontend framework and bundler for a project.

    Args:
        project_path: Root directory of the project to analyze.
        frameworks: Framework definitions to check.  Defaults to
            ``CT_FRAMEWORKS``.

    Returns:
        A ``DetectionResult`` with the matched framework and bundler, or
        ``None`` values if nothing could be detected.
    """
    project_path = Path(project_path)
    frameworks = frameworks or CT_FRAMEWORKS

    logger.info("Detecting framework in %s", project_path)

    # --- Pass 1: template frameworks (category == 'template') ---
    templates = [f for f in frameworks if f.category == "template"]
    for fw in templates:
        all_satisfied = True
        for dep in fw.detectors:
            satisfied, _ver = is_dependency_installed(dep, project_path)
            if not satisfied:
                all_satisfied = False
                break
        if all_satisfied:
            bundler = fw.supported_bundlers[0]  # templates have a fixed bundler
            logger.info("Detected template framework: %s (bundler=%s)", fw.name, bundler)
            return DetectionResult(framework=fw, bundler=bundler)

    # --- Pass 2: library frameworks ---
    libraries = [f for f in frameworks if f.category == "library"]
    for fw in libraries:
        all_satisfied = True
        for dep in fw.detectors:
            satisfied, _ver = is_dependency_installed(dep, project_path)
            if not satisfied:
                all_satisfied = False
                break
        if all_satisfied:
            bundler = _detect_bundler(project_path)
            if bundler and bundler in fw.supported_bundlers:
                logger.info("Detected library framework: %s (bundler=%s)", fw.name, bundler)
                return DetectionResult(framework=fw, bundler=bundler)
            elif fw.supported_bundlers:
                # Default to first supported bundler
                bundler = fw.supported_bundlers[0]
                logger.info(
                    "Detected library framework: %s (default bundler=%s)",
                    fw.name, bundler,
                )
                return DetectionResult(framework=fw, bundler=bundler)

    logger.warning("No supported component framework detected in %s", project_path)
    return DetectionResult()
