"""
Cypress command models for querying, interacting, and asserting.

These classes model the command semantics that Cypress provides in the
browser.  In the real implementation these are chainable jQuery-like
commands executed inside the browser context.

Source references:
    packages/driver/src/cy/commands/querying/querying.ts  (cy.get, lines 154-232)
    packages/driver/src/cy/commands/actions/click.ts      (cy.click, lines 258-286)
    packages/driver/src/cy/commands/asserting.ts          (cy.should, lines 63-228)
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Option dataclasses
# ---------------------------------------------------------------------------

@dataclass
class GetOptions:
    """Options for ``cy.get()``.

    Mirrors the ``GetOptions`` type from Cypress's driver.
    """

    timeout: int = 4000
    include_shadow_dom: bool = False
    within_subject: Optional[str] = None
    log: bool = True


@dataclass
class ClickOptions:
    """Options for ``cy.click()``.

    Mirrors ``ClickOptions`` from Cypress's driver.
    """

    timeout: int = 4000
    force: bool = False
    multiple: bool = False
    position: Optional[str] = None  # e.g. "topLeft", "center"
    x: Optional[int] = None
    y: Optional[int] = None
    log: bool = True


# ---------------------------------------------------------------------------
# Result types
# ---------------------------------------------------------------------------

@dataclass
class DOMElement:
    """Simplified representation of a DOM element yielded by a command."""

    tag: str
    selector: str
    text: str = ""
    attributes: Dict[str, str] = field(default_factory=dict)
    visible: bool = True


@dataclass
class AssertionResult:
    """Outcome of a ``cy.should()`` assertion."""

    passed: bool
    chainer: str
    expected: Any = None
    actual: Any = None
    message: str = ""


@dataclass
class CommandLogEntry:
    """An entry in the Cypress command log."""

    command: str
    selector: Optional[str] = None
    elements_count: int = 0
    assertion: Optional[str] = None
    passed: Optional[bool] = None


# ---------------------------------------------------------------------------
# Command implementations
# ---------------------------------------------------------------------------

def cy_get(
    selector: str,
    options: Optional[GetOptions] = None,
) -> List[DOMElement]:
    """Model ``cy.get(selector, options)``.

    In the real Cypress driver (``querying.ts`` lines 154-232) this:
    1. Validates that options is a plain object.
    2. Checks for alias references (``@aliasName``).
    3. Queries the DOM via ``cy.$$()`` (jQuery).
    4. Supports shadow DOM traversal when ``includeShadowDom`` is true.
    5. Retries automatically until timeout.

    Args:
        selector: CSS selector or ``@alias`` reference.
        options: Query options.

    Returns:
        A list of matched ``DOMElement`` objects.
    """
    options = options or GetOptions()

    if selector.startswith("@"):
        logger.info("cy.get: resolving alias '%s'", selector)
    else:
        logger.info("cy.get('%s')  timeout=%dms  shadowDom=%s",
                     selector, options.timeout, options.include_shadow_dom)

    # Simulate finding elements
    element = DOMElement(tag="div", selector=selector, text="(simulated)")
    result = [element]

    if options.log:
        _log_command(CommandLogEntry(
            command="get",
            selector=selector,
            elements_count=len(result),
        ))

    return result


def cy_click(
    elements: List[DOMElement],
    options: Optional[ClickOptions] = None,
) -> List[DOMElement]:
    """Model ``cy.click()``.

    In the real Cypress driver (``click.ts`` lines 258-286) this:
    1. Accepts the previous subject (DOM elements).
    2. Delegates to ``mouseAction()`` which coordinates move, mousedown,
       mouseup, and click events.
    3. Supports positional clicking (topLeft, center, coordinates).

    Args:
        elements: Subject elements from a previous command.
        options: Click behaviour options.

    Returns:
        The same elements (for further chaining).
    """
    options = options or ClickOptions()
    for el in elements:
        pos = options.position or "center"
        logger.info("cy.click on <%s %s>  position=%s  force=%s",
                     el.tag, el.selector, pos, options.force)

    if options.log:
        _log_command(CommandLogEntry(
            command="click",
            selector=elements[0].selector if elements else None,
            elements_count=len(elements),
        ))

    return elements


def cy_type(
    elements: List[DOMElement],
    text: str,
    delay: int = 10,
) -> List[DOMElement]:
    """Model ``cy.type(text)``.

    Simulates typing into an input element character by character.

    Args:
        elements: Subject elements (should be input/textarea).
        text: The text to type.
        delay: Delay in ms between keystrokes (default 10).

    Returns:
        The same elements (for chaining).
    """
    for el in elements:
        logger.info("cy.type('%s') into <%s %s>  delay=%dms",
                     text, el.tag, el.selector, delay)

    _log_command(CommandLogEntry(command="type", selector=elements[0].selector if elements else None))
    return elements


def cy_should(
    subject: Any,
    chainer: str,
    *args: Any,
    callback: Optional[Callable] = None,
) -> AssertionResult:
    """Model ``cy.should(chainers, ...args)``.

    In the real Cypress driver (``asserting.ts`` lines 63-228) this:
    1. Splits the chainer string by ``.`` (e.g. ``"be.visible"`` → ``["be", "visible"]``).
    2. Builds a Chai assertion chain via ``expect(subject).to.<chainer>``.
    3. Handles special cases: existence, length, DOM attachment.
    4. Supports callback functions for custom assertion logic.
    5. Retries the assertion until it passes or times out.

    Args:
        subject: The value or element(s) being asserted on.
        chainer: Dot-separated Chai assertion chain (e.g. ``"have.text"``).
        *args: Expected values for the assertion.
        callback: Optional callback for custom assertions.

    Returns:
        An ``AssertionResult`` indicating pass/fail.
    """
    if callback is not None:
        logger.info("cy.should(callback) on subject=%s", subject)
        try:
            callback(subject)
            return AssertionResult(passed=True, chainer="callback", message="Callback passed")
        except AssertionError as exc:
            return AssertionResult(passed=False, chainer="callback", message=str(exc))

    parts = chainer.split(".")
    logger.info("cy.should('%s', %s)  subject=%s", chainer, args, subject)

    # Simulate common assertion evaluation
    result = _evaluate_assertion(subject, parts, args)

    _log_command(CommandLogEntry(
        command="should",
        assertion=chainer,
        passed=result.passed,
    ))

    return result


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_command_log: List[CommandLogEntry] = []


def _log_command(entry: CommandLogEntry) -> None:
    """Append an entry to the simulated command log."""
    _command_log.append(entry)
    logger.debug("Command log: %s", entry)


def get_command_log() -> List[CommandLogEntry]:
    """Return the accumulated command log (useful for reporting)."""
    return list(_command_log)


def clear_command_log() -> None:
    """Reset the command log between tests."""
    _command_log.clear()


def _evaluate_assertion(
    subject: Any,
    parts: List[str],
    args: tuple,
) -> AssertionResult:
    """Evaluate a simplified Chai-style assertion chain."""
    chainer = ".".join(parts)

    # Common chainer evaluations
    if parts == ["be", "visible"]:
        visible = getattr(subject, "visible", True) if not isinstance(subject, list) else True
        return AssertionResult(passed=visible, chainer=chainer, actual=visible, expected=True)

    if parts == ["exist"]:
        exists = subject is not None and (not isinstance(subject, list) or len(subject) > 0)
        return AssertionResult(passed=exists, chainer=chainer, actual=exists, expected=True)

    if parts == ["have", "text"] and args:
        actual = getattr(subject, "text", str(subject)) if not isinstance(subject, list) else ""
        if isinstance(subject, list) and subject:
            actual = subject[0].text if hasattr(subject[0], "text") else str(subject[0])
        expected = args[0]
        return AssertionResult(
            passed=actual == expected,
            chainer=chainer,
            actual=actual,
            expected=expected,
            message=f"Expected text '{expected}', got '{actual}'",
        )

    if parts == ["have", "length"] and args:
        actual_len = len(subject) if hasattr(subject, "__len__") else 0
        expected_len = args[0]
        return AssertionResult(
            passed=actual_len == expected_len,
            chainer=chainer,
            actual=actual_len,
            expected=expected_len,
        )

    if parts == ["have", "class"] and args:
        classes = getattr(subject, "attributes", {}).get("class", "")
        if isinstance(subject, list) and subject:
            classes = getattr(subject[0], "attributes", {}).get("class", "")
        expected_class = args[0]
        return AssertionResult(
            passed=expected_class in classes,
            chainer=chainer,
            actual=classes,
            expected=expected_class,
        )

    # Default: assume pass for unrecognised chainers (simulation)
    logger.debug("Unrecognised chainer '%s' -- assuming pass (simulation)", chainer)
    return AssertionResult(passed=True, chainer=chainer, message="Simulated pass")
