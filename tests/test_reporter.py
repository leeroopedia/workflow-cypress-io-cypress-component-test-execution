"""Tests for the test reporter."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.reporting.reporter import ReportEntry, RunStats, TestReporter, TestStatus


def test_empty_reporter():
    """A reporter with no results should have zero stats."""
    reporter = TestReporter(spec_name="empty.cy.tsx")
    stats = reporter.compute_stats()
    assert stats.total == 0
    assert stats.success_rate == 0.0
    assert reporter.get_exit_code() == 0


def test_all_passing():
    """Exit code should be 0 when all tests pass."""
    reporter = TestReporter()
    reporter.add_result(ReportEntry(title="t1", status=TestStatus.PASSED, duration_ms=10))
    reporter.add_result(ReportEntry(title="t2", status=TestStatus.PASSED, duration_ms=20))
    stats = reporter.compute_stats()
    assert stats.passed == 2
    assert stats.failed == 0
    assert stats.success_rate == 100.0
    assert reporter.get_exit_code() == 0


def test_with_failures():
    """Exit code should equal number of failures."""
    reporter = TestReporter()
    reporter.add_result(ReportEntry(title="ok", status=TestStatus.PASSED, duration_ms=5))
    reporter.add_result(ReportEntry(title="bad", status=TestStatus.FAILED, duration_ms=5, error="oops"))
    reporter.add_result(ReportEntry(title="bad2", status=TestStatus.FAILED, duration_ms=5, error="oops2"))
    assert reporter.get_exit_code() == 2


def test_render_contains_spec_name():
    """Rendered output should include the spec file name."""
    reporter = TestReporter(spec_name="Card.cy.tsx")
    reporter.add_result(ReportEntry(title="renders", suite="Card", status=TestStatus.PASSED, duration_ms=12))
    output = reporter.render()
    assert "Card.cy.tsx" in output
    assert "[PASS]" in output


if __name__ == "__main__":
    test_empty_reporter()
    test_all_passing()
    test_with_failures()
    test_render_contains_spec_name()
    print("All reporter tests passed.")
