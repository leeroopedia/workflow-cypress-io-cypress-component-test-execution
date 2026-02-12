"""Framework and bundler detection for component testing."""

from .detect import detect_framework
from .frameworks import CT_FRAMEWORKS, FrameworkDefinition, is_dependency_installed

__all__ = [
    "detect_framework",
    "CT_FRAMEWORKS",
    "FrameworkDefinition",
    "is_dependency_installed",
]
