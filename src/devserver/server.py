"""
Component testing dev-server abstraction.

In the real Cypress codebase the dev server integrates with Vite or Webpack to
compile and serve component bundles on demand.  The dev server is started after
framework detection and provides component code to the browser via
``/__cypress/src``.

Source references:
    packages/scaffold-config/src/detect.ts   - framework detection feeds server config
    packages/frontend-shared/               - shared Vite configuration
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class Bundler(str, Enum):
    """Supported bundler backends."""
    VITE = "vite"
    WEBPACK = "webpack"


class ServerState(str, Enum):
    """Lifecycle states of the dev server."""
    IDLE = "idle"
    STARTING = "starting"
    RUNNING = "running"
    STOPPED = "stopped"
    ERROR = "error"


@dataclass
class DevServerConfig:
    """Configuration passed to the dev server at creation time."""

    framework: str
    bundler: Bundler
    project_path: str
    public_path_route: str = "/__cypress/src"
    port: Optional[int] = None  # None = dynamic port allocation


@dataclass
class DevServer:
    """Represents a running component-testing dev server.

    This is a reference model -- the real Cypress implementation spawns an
    actual Vite or Webpack dev server process.  Here we simulate the
    lifecycle for demonstration purposes.

    Attributes:
        config: Server configuration.
        state: Current lifecycle state.
        port: Allocated network port (set when running).
        specs_served: List of spec files that have been compiled and served.
    """

    config: DevServerConfig
    state: ServerState = ServerState.IDLE
    port: Optional[int] = None
    specs_served: List[str] = field(default_factory=list)

    def start(self) -> None:
        """Start the dev server.

        In production Cypress this invokes the appropriate bundler plugin
        (``@cypress/vite-dev-server`` or ``@cypress/webpack-dev-server``).
        """
        if self.state == ServerState.RUNNING:
            logger.warning("Dev server is already running on port %s", self.port)
            return

        self.state = ServerState.STARTING
        logger.info(
            "Starting %s dev server for %s framework (project: %s)",
            self.config.bundler.value,
            self.config.framework,
            self.config.project_path,
        )

        # Simulate port allocation
        self.port = self.config.port or 0  # 0 signals dynamic allocation
        self.state = ServerState.RUNNING
        logger.info(
            "Dev server running – serving assets at %s (port %s)",
            self.config.public_path_route,
            self.port if self.port else "<dynamic>",
        )

    def serve_spec(self, spec_path: str) -> Dict[str, str]:
        """Compile and serve a single spec file.

        Args:
            spec_path: Path to the ``*.cy.{ts,tsx,js,jsx}`` file.

        Returns:
            A dict with ``url`` (the dev-server URL for the compiled bundle)
            and ``spec`` (the original path).
        """
        if self.state != ServerState.RUNNING:
            raise RuntimeError("Dev server is not running; call start() first")

        logger.info("Compiling spec: %s", spec_path)
        self.specs_served.append(spec_path)
        url = f"http://localhost:{self.port}{self.config.public_path_route}/{spec_path}"
        return {"url": url, "spec": spec_path}

    def stop(self) -> None:
        """Shut down the dev server and release resources."""
        logger.info("Stopping dev server (served %d specs)", len(self.specs_served))
        self.state = ServerState.STOPPED
        self.port = None


def create_dev_server(
    framework: str,
    bundler: str,
    project_path: str,
    public_path_route: str = "/__cypress/src",
    port: Optional[int] = None,
) -> DevServer:
    """Factory function to create a configured dev server instance.

    Args:
        framework: Detected framework type (e.g. ``"react"``, ``"vue3"``).
        bundler: Bundler to use (``"vite"`` or ``"webpack"``).
        project_path: Absolute path to the project root.
        public_path_route: URL path prefix for compiled assets.
        port: Optional fixed port; ``None`` for dynamic allocation.

    Returns:
        A ``DevServer`` ready to be started.
    """
    bundler_enum = Bundler(bundler)
    config = DevServerConfig(
        framework=framework,
        bundler=bundler_enum,
        project_path=project_path,
        public_path_route=public_path_route,
        port=port,
    )
    logger.info("Created dev server: framework=%s, bundler=%s", framework, bundler)
    return DevServer(config=config)
