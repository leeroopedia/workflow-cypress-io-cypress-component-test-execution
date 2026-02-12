"""
Supported framework definitions for Cypress component testing.

Mirrors the ``CT_FRAMEWORKS`` array in
``packages/scaffold-config/src/frameworks.ts`` (lines 116-225) and the
``isDependencyInstalled`` helper (lines 48-92).

Each framework entry describes:
- How to detect the framework in a project (dependency names + minimum versions)
- Which bundlers are supported
- Which mount module Cypress uses for that framework
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


@dataclass
class DependencySpec:
    """A single npm dependency requirement."""

    package: str
    min_version: str
    description: str = ""


@dataclass
class FrameworkDefinition:
    """Metadata for a component-testing-capable frontend framework.

    Fields mirror the shape of objects in the ``CT_FRAMEWORKS`` array from
    Cypress's scaffold-config package.
    """

    name: str
    framework_type: str          # e.g. "react", "vue3", "angular"
    category: str                # "library" or "template"
    mount_module: str            # e.g. "cypress/react"
    supported_bundlers: List[str]
    support_status: str          # "full" or "alpha"
    detectors: List[DependencySpec] = field(default_factory=list)
    glob_pattern: str = "**/*.cy.{js,jsx,ts,tsx}"


# ---------------------------------------------------------------------------
# Framework registry (from CT_FRAMEWORKS, packages/scaffold-config/src/frameworks.ts)
# ---------------------------------------------------------------------------

CT_FRAMEWORKS: List[FrameworkDefinition] = [
    FrameworkDefinition(
        name="Next.js",
        framework_type="nextjs",
        category="template",
        mount_module="cypress/react",
        supported_bundlers=["webpack"],
        support_status="full",
        detectors=[
            DependencySpec(package="next", min_version=">=11.0.0", description="Next.js framework"),
            DependencySpec(package="react", min_version=">=16.0.0", description="React runtime"),
        ],
    ),
    FrameworkDefinition(
        name="React",
        framework_type="react",
        category="library",
        mount_module="cypress/react",
        supported_bundlers=["webpack", "vite"],
        support_status="full",
        detectors=[
            DependencySpec(package="react", min_version=">=16.0.0", description="React runtime"),
            DependencySpec(package="react-dom", min_version=">=16.0.0", description="React DOM renderer"),
        ],
    ),
    FrameworkDefinition(
        name="Vue 3",
        framework_type="vue3",
        category="library",
        mount_module="cypress/vue",
        supported_bundlers=["webpack", "vite"],
        support_status="full",
        detectors=[
            DependencySpec(package="vue", min_version=">=3.0.0", description="Vue 3 runtime"),
        ],
    ),
    FrameworkDefinition(
        name="Angular",
        framework_type="angular",
        category="template",
        mount_module="@cypress/angular",
        supported_bundlers=["webpack"],
        support_status="full",
        detectors=[
            DependencySpec(package="@angular/core", min_version=">=13.0.0", description="Angular core"),
        ],
    ),
    FrameworkDefinition(
        name="Svelte",
        framework_type="svelte",
        category="library",
        mount_module="cypress/svelte",
        supported_bundlers=["webpack", "vite"],
        support_status="alpha",
        detectors=[
            DependencySpec(package="svelte", min_version=">=3.0.0", description="Svelte compiler"),
        ],
    ),
]


def _read_package_json(project_path: Path) -> Dict:
    """Read and parse the project's ``package.json``."""
    pkg_path = project_path / "package.json"
    if not pkg_path.exists():
        logger.warning("No package.json found at %s", pkg_path)
        return {}
    with open(pkg_path) as fh:
        return json.load(fh)


def _parse_version(version_str: str) -> Tuple[int, ...]:
    """Extract numeric version tuple from a version string like ``^18.2.0``."""
    cleaned = version_str.lstrip("^~>=<! ")
    parts = cleaned.split(".")
    result = []
    for p in parts:
        digits = ""
        for ch in p:
            if ch.isdigit():
                digits += ch
            else:
                break
        result.append(int(digits) if digits else 0)
    return tuple(result)


def is_dependency_installed(
    dep: DependencySpec,
    project_path: Path,
) -> Tuple[bool, Optional[str]]:
    """Check whether a dependency is present and satisfies the minimum version.

    Mirrors ``isDependencyInstalled`` from
    ``packages/scaffold-config/src/frameworks.ts`` (lines 48-92).

    The function first looks in ``node_modules/<package>/package.json`` for an
    installed version, then falls back to the version range declared in the
    project's ``package.json``.

    Args:
        dep: The dependency requirement to check.
        project_path: Root of the project being analyzed.

    Returns:
        A tuple of (satisfied, detected_version).
    """
    # Try node_modules first
    installed_pkg = project_path / "node_modules" / dep.package / "package.json"
    if installed_pkg.exists():
        try:
            with open(installed_pkg) as fh:
                installed_version = json.load(fh).get("version", "0.0.0")
            min_tuple = _parse_version(dep.min_version)
            installed_tuple = _parse_version(installed_version)
            satisfied = installed_tuple >= min_tuple
            logger.debug(
                "Dependency %s: installed=%s, required=%s, satisfied=%s",
                dep.package, installed_version, dep.min_version, satisfied,
            )
            return satisfied, installed_version
        except (json.JSONDecodeError, ValueError) as exc:
            logger.warning("Failed to parse version for %s: %s", dep.package, exc)

    # Fall back to package.json declared dependencies
    pkg = _read_package_json(project_path)
    all_deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
    declared = all_deps.get(dep.package)
    if declared:
        logger.debug("Dependency %s declared as %s (not installed)", dep.package, declared)
        return True, declared  # trust declared range

    logger.debug("Dependency %s not found in %s", dep.package, project_path)
    return False, None
