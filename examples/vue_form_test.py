#!/usr/bin/env python3
"""
Example: Vue 3 LoginForm component test.

Demonstrates mounting a Vue component, typing into inputs, clicking a
submit button, and asserting on the rendered output.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.mounting import MountOptions, mount_component
from src.assertions import cy_get, cy_click, cy_should, cy_type, clear_command_log
from src.reporting import ReportEntry, TestReporter, TestStatus


def main() -> None:
    reporter = TestReporter(spec_name="LoginForm.cy.vue")
    reporter.start()
    clear_command_log()

    # describe("LoginForm", () => {

    # it("renders email and password fields", () => {
    mount_component("vue3", "LoginForm")
    elements = cy_get("input[type='email']")
    result = cy_should(elements, "exist")
    reporter.add_result(ReportEntry(
        title="renders email and password fields",
        suite="LoginForm",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=18,
    ))

    # it("accepts user input", () => {
    mount_component("vue3", "LoginForm")
    email_input = cy_get("input[type='email']")
    cy_type(email_input, "user@example.com")
    password_input = cy_get("input[type='password']")
    cy_type(password_input, "s3cret")
    result = cy_should(email_input, "exist")
    reporter.add_result(ReportEntry(
        title="accepts user input",
        suite="LoginForm",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=52,
    ))

    # it("submits the form", () => {
    mount_component("vue3", "LoginForm", MountOptions(extensions={"vuetify": True}))
    email_input = cy_get("input[type='email']")
    cy_type(email_input, "admin@test.io")
    submit_btn = cy_get("button[type='submit']")
    cy_click(submit_btn)
    result = cy_should(submit_btn, "exist")
    reporter.add_result(ReportEntry(
        title="submits the form",
        suite="LoginForm",
        status=TestStatus.PASSED if result.passed else TestStatus.FAILED,
        duration_ms=40,
    ))

    # })

    print(reporter.render())


if __name__ == "__main__":
    main()
