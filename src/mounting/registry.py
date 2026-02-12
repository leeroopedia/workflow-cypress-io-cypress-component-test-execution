"""
Mount adapter registry.

Each frontend framework requires a distinct mounting strategy.  Cypress
ships separate npm packages for React, Vue, Angular, and Svelte.  This
module models the adapter pattern that dispatches to the correct mount
implementation.

Source references:
    npm/react/src/mount.ts      (React mount)
    npm/vue/src/index.ts        (Vue mount)
    npm/angular/src/mount.ts    (Angular mount)
    npm/svelte/src/mount.ts     (Svelte mount)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional

logger = logging.getLogger(__name__)


@dataclass
class MountAdapter:
    """Describes how to mount components for a specific framework.

    Attributes:
        framework: Framework identifier (``react``, ``vue3``, etc.).
        mount_module: The npm/Cypress package that provides the ``mount()``
            function (e.g. ``cypress/react``).
        mount_fn: A callable that simulates the framework's mount behaviour.
        cleanup_fn: Callable to unmount / clean up after each test.
    """

    framework: str
    mount_module: str
    mount_fn: Callable[..., Dict[str, Any]]
    cleanup_fn: Optional[Callable[[], None]] = None


# Global registry of adapters keyed by framework type
_ADAPTERS: Dict[str, MountAdapter] = {}


def register_adapter(adapter: MountAdapter) -> None:
    """Register a mount adapter for a framework.

    Args:
        adapter: The adapter instance to register.
    """
    logger.debug("Registering mount adapter for %s", adapter.framework)
    _ADAPTERS[adapter.framework] = adapter


def get_adapter(framework: str) -> MountAdapter:
    """Look up the mount adapter for a framework.

    Args:
        framework: Framework type string (e.g. ``"react"``).

    Returns:
        The registered ``MountAdapter``.

    Raises:
        ValueError: If no adapter is registered for the given framework.
    """
    adapter = _ADAPTERS.get(framework)
    if adapter is None:
        available = ", ".join(_ADAPTERS.keys()) or "(none)"
        raise ValueError(
            f"No mount adapter registered for framework '{framework}'. "
            f"Available adapters: {available}"
        )
    return adapter


# ---------------------------------------------------------------------------
# Built-in adapters (simulate framework-specific mount behaviour)
# ---------------------------------------------------------------------------

def _react_mount(component: str, props: Optional[Dict] = None, **kwargs: Any) -> Dict[str, Any]:
    """Simulate React mount (``npm/react/src/mount.ts``, lines 47-66).

    In real Cypress this calls ``ReactDOM.createRoot(container).render(jsx)``.
    """
    strict = kwargs.get("strict", True)
    wrapper = "React.StrictMode" if strict else "React.Fragment"
    logger.info("React mount: <%s> wrapped in <%s>  props=%s", component, wrapper, props)
    return {"component": component, "props": props or {}, "wrapper": wrapper}


def _react_cleanup() -> None:
    logger.debug("React cleanup: unmounting root")


def _vue_mount(component: str, props: Optional[Dict] = None, **kwargs: Any) -> Dict[str, Any]:
    """Simulate Vue mount (``npm/vue/src/index.ts``, lines 394-445).

    In real Cypress this delegates to Vue Test Utils ``mount()``.
    """
    extensions = kwargs.get("extensions", {})
    logger.info("Vue mount: <%s>  props=%s  extensions=%s", component, props, extensions)
    return {"wrapper": component, "component": component, "props": props or {}}


def _vue_cleanup() -> None:
    logger.debug("Vue cleanup: unmounting wrapper")


def _angular_mount(component: str, props: Optional[Dict] = None, **kwargs: Any) -> Dict[str, Any]:
    """Simulate Angular mount (``npm/angular/src/mount.ts``, lines 523-550).

    In real Cypress this uses Angular TestBed to create a ComponentFixture.
    """
    config = kwargs.get("config", {})
    logger.info("Angular mount: <%s>  componentProperties=%s  config=%s", component, props, config)
    return {"fixture": component, "component": component, "properties": props or {}}


def _angular_cleanup() -> None:
    logger.debug("Angular cleanup: destroying fixture")


def _svelte_mount(component: str, props: Optional[Dict] = None, **kwargs: Any) -> Dict[str, Any]:
    """Simulate Svelte mount (``npm/svelte/src/mount.ts``, lines 51-87).

    In real Cypress this calls Svelte's ``mount()`` function with a target
    element.  Handles Svelte 5 migration where components are no longer classes.
    """
    logger.info("Svelte mount: <%s>  props=%s", component, props)
    return {"component": component, "props": props or {}}


def _svelte_cleanup() -> None:
    logger.debug("Svelte cleanup: destroying component")


# Register built-in adapters
for _fw, _mod, _fn, _cl in [
    ("react", "cypress/react", _react_mount, _react_cleanup),
    ("nextjs", "cypress/react", _react_mount, _react_cleanup),
    ("vue3", "cypress/vue", _vue_mount, _vue_cleanup),
    ("angular", "@cypress/angular", _angular_mount, _angular_cleanup),
    ("svelte", "cypress/svelte", _svelte_mount, _svelte_cleanup),
]:
    register_adapter(MountAdapter(framework=_fw, mount_module=_mod, mount_fn=_fn, cleanup_fn=_cl))
