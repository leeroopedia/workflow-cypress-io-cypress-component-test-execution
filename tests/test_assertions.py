"""Tests for assertion command models."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.assertions.commands import (
    DOMElement,
    cy_get,
    cy_click,
    cy_should,
    cy_type,
    clear_command_log,
    get_command_log,
)


def test_cy_get_returns_elements():
    """cy.get should return a list of DOMElement objects."""
    clear_command_log()
    elements = cy_get(".my-class")
    assert len(elements) == 1
    assert elements[0].selector == ".my-class"


def test_cy_click_returns_subject():
    """cy.click should return the same elements for chaining."""
    el = DOMElement(tag="button", selector="[data-cy='btn']")
    result = cy_click([el])
    assert result == [el]


def test_cy_should_exist():
    """cy.should('exist') on non-empty list should pass."""
    el = DOMElement(tag="div", selector="#app")
    result = cy_should([el], "exist")
    assert result.passed


def test_cy_should_have_text():
    """cy.should('have.text', ...) should compare element text."""
    el = DOMElement(tag="span", selector=".label", text="Hello")
    result = cy_should([el], "have.text", "Hello")
    assert result.passed

    result = cy_should([el], "have.text", "Goodbye")
    assert not result.passed


def test_cy_should_be_visible():
    """cy.should('be.visible') should check the visible attribute."""
    el = DOMElement(tag="div", selector="#panel", visible=True)
    result = cy_should(el, "be.visible")
    assert result.passed


def test_command_log_tracks_entries():
    """Command log should record all executed commands."""
    clear_command_log()
    cy_get("#foo")
    cy_get("#bar")
    log = get_command_log()
    assert len(log) == 2
    assert log[0].command == "get"
    assert log[1].selector == "#bar"


if __name__ == "__main__":
    test_cy_get_returns_elements()
    test_cy_click_returns_subject()
    test_cy_should_exist()
    test_cy_should_have_text()
    test_cy_should_be_visible()
    test_command_log_tracks_entries()
    print("All assertion tests passed.")
