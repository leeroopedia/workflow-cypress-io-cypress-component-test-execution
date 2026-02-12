"""
Test result reporter.

Models the ``Reporter`` React component from
``packages/reporter/src/main.tsx`` (lines 30-153).  In the real Cypress
application the Reporter is a MobX-observed React tree that renders pass/fail
stats, command logs, and error details in real time.  Here we model the data
flow and rendering logic as a plain Python class suitable for CLI output.

Source references:
    packages/reporter/src/main.tsx   - Reporter component and props
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class TestStatus(str, Enum):
    """Possible outcomes for a single test."""
    PASSED = "passed"
    FAILED = "failed"
    PENDING = "pending"
    SKIPPED = "skipped"


@dataclass
class CommandLog:
    """A single entry in a test's command log."""

    command: str
    message: str = ""
    passed: Optional[bool] = None


@dataclass
class ReportEntry:
    """Result record for one test (``it`` block).

    Attributes:
        title: The test title (from ``it("...")``)
        suite: The suite title (from ``describe("...")``)
        status: Pass / fail / pending / skipped.
        duration_ms: How long the test took.
        error: Error message if the test failed.
        commands: Ordered list of commands executed during the test.
    """

    title: str
    suite: str = ""
    status: TestStatus = TestStatus.PENDING
    duration_ms: float = 0.0
    error: Optional[str] = None
    commands: List[CommandLog] = field(default_factory=list)


@dataclass
class RunStats:
    """Aggregate statistics for a test run."""

    total: int = 0
    passed: int = 0
    failed: int = 0
    pending: int = 0
    skipped: int = 0
    duration_ms: float = 0.0

    @property
    def success_rate(self) -> float:
        return (self.passed / self.total * 100) if self.total else 0.0


class TestReporter:
    """Collects test results and renders a summary report.

    This models the data layer behind Cypress's ``Reporter`` React component.
    The component observes ``RunnablesStore`` and ``StatsStore`` via MobX; here
    we use simple lists and counters.

    Usage::

        reporter = TestReporter(spec_name="Button.cy.tsx")
        reporter.add_result(ReportEntry(title="renders", status=TestStatus.PASSED, duration_ms=42))
        reporter.add_result(ReportEntry(title="handles click", status=TestStatus.FAILED, error="..."))
        print(reporter.render())
    """

    def __init__(self, spec_name: str = "", format: str = "spec") -> None:
        self.spec_name = spec_name
        self.format = format
        self.results: List[ReportEntry] = []
        self._start_time: Optional[float] = None

    def start(self) -> None:
        """Mark the beginning of a test run."""
        self._start_time = time.time()
        logger.info("Reporter started for spec: %s", self.spec_name)

    def add_result(self, entry: ReportEntry) -> None:
        """Record the outcome of a single test."""
        self.results.append(entry)
        symbol = {
            TestStatus.PASSED: "+",
            TestStatus.FAILED: "x",
            TestStatus.PENDING: "-",
            TestStatus.SKIPPED: "~",
        }.get(entry.status, "?")
        logger.info("[%s] %s :: %s (%.0fms)", symbol, entry.suite, entry.title, entry.duration_ms)

    def compute_stats(self) -> RunStats:
        """Compute aggregate statistics from recorded results."""
        stats = RunStats(total=len(self.results))
        for r in self.results:
            stats.duration_ms += r.duration_ms
            if r.status == TestStatus.PASSED:
                stats.passed += 1
            elif r.status == TestStatus.FAILED:
                stats.failed += 1
            elif r.status == TestStatus.PENDING:
                stats.pending += 1
            elif r.status == TestStatus.SKIPPED:
                stats.skipped += 1
        return stats

    def render(self) -> str:
        """Render a human-readable report string.

        Returns:
            Formatted report text suitable for terminal output.
        """
        stats = self.compute_stats()
        lines: List[str] = []

        lines.append("")
        lines.append(f"  Component Tests: {self.spec_name}")
        lines.append("  " + "=" * 60)

        current_suite = ""
        for entry in self.results:
            if entry.suite != current_suite:
                current_suite = entry.suite
                lines.append(f"\n  {current_suite}")

            icon = {
                TestStatus.PASSED: "  [PASS]",
                TestStatus.FAILED: "  [FAIL]",
                TestStatus.PENDING: "  [PEND]",
                TestStatus.SKIPPED: "  [SKIP]",
            }.get(entry.status, "  [????]")

            duration = f" ({entry.duration_ms:.0f}ms)" if entry.duration_ms else ""
            lines.append(f"    {icon} {entry.title}{duration}")

            if entry.error:
                lines.append(f"           Error: {entry.error}")

        lines.append("")
        lines.append("  " + "-" * 60)
        lines.append(f"  Results:  {stats.passed} passed, {stats.failed} failed, "
                      f"{stats.pending} pending, {stats.skipped} skipped")
        lines.append(f"  Total:    {stats.total} tests in {stats.duration_ms:.0f}ms")
        lines.append(f"  Success:  {stats.success_rate:.1f}%")
        lines.append("")

        return "\n".join(lines)

    def get_exit_code(self) -> int:
        """Return a process exit code based on results.

        Returns:
            0 if all tests passed, otherwise the number of failures.
        """
        stats = self.compute_stats()
        return 0 if stats.failed == 0 else stats.failed
