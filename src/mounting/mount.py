"""
Component mount orchestration.

Coordinates the actual mount lifecycle:
1. Clean up any previously-mounted component.
2. Locate the mount adapter for the detected framework.
3. Mount the component with provided props/options.
4. Return a ``MountResult`` that downstream assertions can act on.

Source references:
    npm/react/src/createMount.ts   (makeMountFn, lines 21-109)
    packages/driver/src/cy/commands/actions/mount.ts  (default stub, lines 3-9)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from .registry import get_adapter

logger = logging.getLogger(__name__)


@dataclass
class MountOptions:
    """Options controlling how a component is mounted.

    Attributes:
        props: Key-value pairs passed to the component.
        slots: Named slot content (Vue / Svelte).
        strict: Whether to wrap in StrictMode (React).
        log: Whether to create a Cypress command-log entry.
        extensions: Framework-specific extras (Vue plugins, Angular providers).
    """

    props: Dict[str, Any] = field(default_factory=dict)
    slots: Dict[str, str] = field(default_factory=dict)
    strict: bool = True
    log: bool = True
    extensions: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MountResult:
    """Value returned after successfully mounting a component.

    Attributes:
        component: Identifier or reference for the mounted component.
        framework: Which framework adapter was used.
        mount_data: Framework-specific data returned by the adapter.
    """

    component: str
    framework: str
    mount_data: Dict[str, Any] = field(default_factory=dict)


def mount_component(
    framework: str,
    component: str,
    options: Optional[MountOptions] = None,
) -> MountResult:
    """Mount a component using the appropriate framework adapter.

    This is the unified entry point that the test runner calls for every
    ``mount()`` invocation in a spec file.

    Args:
        framework: Framework type (e.g. ``"react"``, ``"vue3"``).
        component: Component name or import path.
        options: Mount options (props, slots, etc.).

    Returns:
        A ``MountResult`` describing the mounted component.

    Raises:
        ValueError: If no adapter is registered for *framework*.
    """
    options = options or MountOptions()
    adapter = get_adapter(framework)

    # Step 1: Clean up previous mount
    if adapter.cleanup_fn:
        logger.debug("Cleaning up previous mount for %s", framework)
        adapter.cleanup_fn()

    # Step 2: Execute mount
    logger.info("Mounting component '%s' with %s adapter", component, framework)
    mount_data = adapter.mount_fn(
        component,
        props=options.props,
        strict=options.strict,
        extensions=options.extensions,
    )

    result = MountResult(
        component=component,
        framework=framework,
        mount_data=mount_data,
    )

    if options.log:
        logger.info("Mount complete: %s", result)

    return result
