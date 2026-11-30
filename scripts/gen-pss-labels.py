#!/usr/bin/env python3
"""Generate Pod Security Standard namespace labels for FinServ namespaces."""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

from namespace_policy import SYSTEM_TEAMS, namespace_object

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "k8s" / "pod-security" / "pss-labels.yaml"
DOMAINS = ("payments", "risk", "customer", "platform")
ENVIRONMENTS = ("dev", "staging", "prod")


def main() -> int:
    resources = [
        namespace_object(
            f"{domain}-{environment}", domain, environment, domain
        )
        for environment in ENVIRONMENTS
        for domain in DOMAINS
    ]
    resources.extend(
        namespace_object(name, "system", "shared", team)
        for name, team in SYSTEM_TEAMS.items()
    )

    try:
        with OUTPUT.open("w", encoding="utf-8", newline="\n") as output:
            yaml.safe_dump_all(
                resources,
                output,
                sort_keys=False,
                default_flow_style=False,
            )
    except (OSError, yaml.YAMLError) as error:
        print(f"PSS label generation failed: {error}", file=sys.stderr)
        return 1

    print(f"Wrote {len(resources)} namespace PSS label documents to {OUTPUT}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
