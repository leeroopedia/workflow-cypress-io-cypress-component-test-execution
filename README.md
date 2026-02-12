# Cypress Component Test Execution

> Reference implementation of the six-step pipeline Cypress uses to execute component tests — from configuration through reporting.

## Overview

### What is this?

Cypress Component Testing lets you test individual UI components (buttons, forms, cards) in a real browser without running your full application. This repository is a **reference implementation** that models the internal workflow Cypress follows when you run `cypress open --component`: it configures the environment, detects your framework, starts a dev server, mounts components, runs assertions, and reports results.

### Why use this?

Understanding how Cypress Component Testing works internally helps you:

- **Debug** when component tests behave unexpectedly (e.g., mount failures, dev-server issues).
- **Extend** the framework with custom mount adapters or reporting integrations.
- **Learn** the architecture of a production-grade testing framework by studying a distilled version of its pipeline.

Without this reference, you would need to navigate thousands of files across the Cypress monorepo to understand the same flow.

### When to use this?

Use this repository when you want to study or demonstrate the Cypress component testing pipeline. It is a **reference model**, not a replacement for Cypress itself.

**Example use cases:**

- Learning how Cypress detects frameworks (React, Vue, Angular, Svelte) from `node_modules`
- Understanding the mount lifecycle for each framework adapter
- Studying how Cypress resolves configuration with a three-layer merge (defaults → config file → CLI)
- Prototyping custom reporting or assertion extensions

---

## Quick Start

### Prerequisites

- Python 3.10+
- `pip` package manager

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-cypress-io-cypress-component-test-execution.git
cd workflow-cypress-io-cypress-component-test-execution
pip install -r requirements.txt
```

### Basic Usage

```bash
# Run the full six-step workflow with default settings
python scripts/run_workflow.py

# Specify a framework explicitly
python scripts/run_workflow.py --framework vue3 --bundler vite

# Detect framework in an existing project
python scripts/detect_framework.py /path/to/my-react-app

# Run an example component test simulation
python examples/react_button_test.py
```

---

## Project Structure

```
workflow-cypress-io-cypress-component-test-execution/
├── README.md
├── requirements.txt
├── config/
│   └── default.yaml               # Default component testing configuration
├── src/
│   ├── __init__.py
│   ├── config/                     # Step 1: Configuration resolution
│   │   ├── __init__.py
│   │   └── options.py              # Config loading, defaults, three-layer merge
│   ├── detection/                  # Step 2: Framework & bundler detection
│   │   ├── __init__.py
│   │   ├── detect.py               # Auto-detection logic
│   │   └── frameworks.py           # CT_FRAMEWORKS registry, dependency checking
│   ├── devserver/                  # Step 3: Dev server lifecycle
│   │   ├── __init__.py
│   │   └── server.py               # DevServer class (Vite/Webpack abstraction)
│   ├── mounting/                   # Step 4: Component mount adapters
│   │   ├── __init__.py
│   │   ├── mount.py                # Unified mount orchestration
│   │   └── registry.py             # Framework-specific adapters (React, Vue, Angular, Svelte)
│   ├── assertions/                 # Step 5: Querying, interaction, assertions
│   │   ├── __init__.py
│   │   └── commands.py             # cy.get, cy.click, cy.type, cy.should models
│   └── reporting/                  # Step 6: Result collection and reporting
│       ├── __init__.py
│       └── reporter.py             # TestReporter with stats computation
├── scripts/
│   ├── run_workflow.py             # Main entry point: runs all 6 steps
│   └── detect_framework.py         # Standalone framework detection tool
├── examples/
│   ├── react_button_test.py        # Example: React Button component test
│   └── vue_form_test.py            # Example: Vue LoginForm component test
└── tests/
    ├── test_config.py              # Config resolution tests
    ├── test_detection.py           # Framework detection tests
    ├── test_mounting.py            # Mount adapter tests
    ├── test_assertions.py          # Assertion command tests
    └── test_reporter.py            # Reporter output tests
```

**Why this structure?** Each directory maps to one step of the six-step workflow. This makes it straightforward to trace a concept (e.g., "how does framework detection work?") to exactly one directory. The `scripts/` directory provides runnable entry points, while `examples/` shows how the library models real-world component test patterns.

---

## Configuration

Configuration mirrors Cypress's three-layer resolution: built-in defaults → config file → CLI overrides.

Edit `config/default.yaml` to change defaults, or pass CLI flags to override at runtime.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `component.spec_pattern` | Glob for finding spec files | `**/*.cy.{js,jsx,ts,tsx}` |
| `component.index_html_file` | HTML host page for mounted components | `cypress/support/component-index.html` |
| `viewport.width` / `viewport.height` | Browser viewport for component tests | `500` x `500` |
| `thresholds.slow_test_ms` | Threshold (ms) to flag slow tests | `250` |
| `dev_server.bundler` | Bundler backend | `vite` |
| `dev_server.framework` | Framework (auto-detected if `null`) | `null` |
| `reporting.format` | Reporter format (`spec`, `json`, `junit`) | `spec` |

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows six sequential steps, matching the execution flow described in the [Cypress Component Testing documentation](https://docs.cypress.io/guides/component-testing/overview):

1. **Configure Component Testing** — Load `config/default.yaml`, merge with CLI overrides, and produce a resolved `ComponentTestConfig`. This mirrors how `defineConfig({ component: { ... } })` works in `cypress.config.ts`.

2. **Detect Framework and Bundler** — Scan the project's `node_modules/` and `package.json` to identify the frontend framework (React, Vue, Angular, Svelte, Next.js) and bundler (Vite or Webpack). Template frameworks (Next.js, Angular) are checked first because they have a fixed bundler.

3. **Start Component Dev Server** — Create and start a dev server that compiles component spec files on demand. In production Cypress this is a real Vite or Webpack dev server; here it is modeled as a `DevServer` class.

4. **Mount and Render Components** — For each test, call the framework-specific mount adapter. React uses `ReactDOM.createRoot`, Vue uses Vue Test Utils, Angular uses TestBed, and Svelte uses its `mount()` function.

5. **Execute Assertions and Interactions** — Use `cy.get()` to query DOM elements, `cy.click()` / `cy.type()` to interact, and `cy.should()` to assert. The assertion engine supports Chai-style chainer strings (e.g., `"have.text"`, `"be.visible"`).

6. **Review Results** — The `TestReporter` collects pass/fail results and renders a summary report with stats and error details.

### Advanced Options

```bash
# Point at a real project to auto-detect its framework
python scripts/run_workflow.py --project ~/my-vue-app

# Override the spec file name
python scripts/run_workflow.py --spec LoginForm.cy.tsx --framework vue3

# Use a custom config file
python scripts/run_workflow.py --config path/to/my-config.yaml

# Run framework detection with verbose logging
python scripts/detect_framework.py ~/my-angular-app --verbose
```

---

## Development

### Running Tests

```bash
pytest tests/ -v
```

All 22 tests should pass. Tests cover configuration resolution, framework detection (with temporary `node_modules` fixtures), mount adapter dispatch, assertion evaluation, and reporter output.

### Code Style

The codebase uses type hints throughout, dataclasses for structured data, and the standard `logging` module for observability. Source files include docstrings that reference the corresponding locations in the Cypress monorepo.

---

## References

- [Cypress Component Testing Documentation](https://docs.cypress.io/guides/component-testing/overview)
- [Cypress GitHub Repository](https://github.com/cypress-io/cypress)
- Key source files in the Cypress monorepo:
  - `packages/config/src/options.ts` — Configuration option definitions
  - `packages/scaffold-config/src/detect.ts` — Framework detection
  - `packages/scaffold-config/src/frameworks.ts` — CT_FRAMEWORKS registry
  - `npm/react/src/mount.ts` — React mount adapter
  - `npm/vue/src/index.ts` — Vue mount adapter
  - `npm/angular/src/mount.ts` — Angular mount adapter
  - `npm/svelte/src/mount.ts` — Svelte mount adapter
  - `packages/driver/src/cy/commands/` — Cypress command implementations
  - `packages/reporter/src/main.tsx` — Reporter UI component

---

## License

MIT
