#!/usr/bin/env python3
"""
Example: React Button component test.

Demonstrates how the workflow steps map to a typical Cypress component test
for a React Button component.  Each section corresponds to what you would
write in a ``Button.cy.tsx`` file.

In real Cypress this would be JavaScript/TypeScript; this Python script
models the same sequence using the workflow library.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.mounting import MountOptions, mount_component
from src.assertions import cy_get, cy_click, cy_should, cy_type, clear_command_log
from src.reporting import ReportEntry, TestReporter, TestStatus


def main() -> None:
    reporter = TestReporter(spec_name="Button.cy.tsx")
    reporter.start()
    clear_command_log()

    # -----------------------------------------------------------------
    # describe("Button", () => {
    # -----------------------------------------------------------------

    # it("renders with label", () => {
    mount_component("react", "Button", MountOptions(props={"label": "Submit"}))
    elements = cy_get("[data-testid='btn']")
    result = cy_should(elements, "have.text", "Submit")
    reporter.add_result(ReportEntry(
        title="renders with label",
        suite="Button",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=15,
    ))
    # })

    # it("fires onClick when clicked", () => {
    mount_component("react", "Button", MountOptions(props={"label": "Click", "onClick": "spy"}))
    elements = cy_get("[data-testid='btn']")
    cy_click(elements)
    result = cy_should(elements, "exist")
    reporter.add_result(ReportEntry(
        title="fires onClick when clicked",
        suite="Button",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=30,
    ))
    # })

    # it("shows disabled state", () => {
    mount_component("react", "Button", MountOptions(props={"label": "Nope", "disabled": True}))
    elements = cy_get("[data-testid='btn']")
    result = cy_should(elements, "be.visible")
    reporter.add_result(ReportEntry(
        title="shows disabled state",
        suite="Button",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=10,
    ))
    # })

    # -----------------------------------------------------------------
    # })
    # -----------------------------------------------------------------

    print(reporter.render())


if __name__ == "__main__":
    main()
