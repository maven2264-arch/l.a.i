"""Application entry point for the LAI project."""

from __future__ import annotations

import argparse
from pathlib import Path

from LAI.config.settings import Settings
from LAI.core.agent import LAIAgent
from LAI.core.lifecycle import AgentLifecycle
from LAI.runtime.windows_startup import ensure_startup_launcher


def main() -> None:
    """Start the LAI runtime."""
    parser = argparse.ArgumentParser(description="Run LAI runtime.")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run a single cycle then exit.",
    )
    parser.add_argument(
        "--always-on",
        action="store_true",
        help="Run continuously.",
    )
    parser.add_argument(
        "--max-cycles",
        type=int,
        default=None,
        help="Optional cycle cap for always-on mode.",
    )
    parser.add_argument(
        "--profile",
        type=str,
        choices=["lai", "bai"],
        default="lai",
        help="Select which identity profile to run.",
    )
    args = parser.parse_args()

    settings = Settings(agent_profile=args.profile)
    if args.always_on:
        settings.always_on_mode = True
    elif args.once:
        settings.always_on_mode = False
    else:
        settings.always_on_mode = True

    if settings.startup_autorun_enabled:
        ensure_startup_launcher(Path.cwd())

    agent = LAIAgent(settings=settings)
    lifecycle = AgentLifecycle(agent=agent, settings=settings)
    lifecycle.start()
    if settings.always_on_mode:
        lifecycle.run_forever(max_cycles=args.max_cycles)
    else:
        lifecycle.run(max_cycles=1)


if __name__ == "__main__":
    main()
