#!/usr/bin/env python3
"""Generate FinServ namespaces, quotas, and container limit ranges."""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
NAMESPACE_ROOT = ROOT / "k8s" / "namespaces"
QUOTA_ROOT = ROOT / "k8s" / "resource-quotas"
LIMIT_ROOT = ROOT / "k8s" / "limit-ranges"
DOMAINS = ("payments", "risk", "customer", "platform")
ENVIRONMENTS = ("dev", "staging", "prod")
SYSTEM_NAMESPACES = (
    ("monitoring", "monitoring"),
    ("security-tools", "security"),
    ("ingress", "network"),
    ("vault", "security"),
    ("istio-system", "platform"),
)
PRODUCTION_SIZING = {
    "payments": (40, 80, 80, 120, 140),
    "risk": (12, 24, 24, 48, 60),
    "customer": (10, 20, 20, 40, 60),
    "platform": (8, 16, 16, 32, 50),
}
SYSTEM_SIZING = {
    "monitoring": (4, 8, 8, 16, 30),
    "security-tools": (2, 4, 4, 8, 20),
    "ingress": (4, 8, 8, 16, 30),
    "vault": (4, 8, 8, 16, 20),
    "istio-system": (4, 8, 8, 16, 30),
}


def yaml_quantity(value: float, unit: str) -> str:
    if unit == "cpu" and not value.is_integer():
        return f"{int(value * 1000)}m"
    if value.is_integer():
        return str(int(value))
    return f"{value:g}"


def scaled_sizing(domain: str, environment: str) -> tuple[str, str, str, str, int]:
    requests_cpu, requests_memory, limits_cpu, limits_memory, pods = (
        PRODUCTION_SIZING[domain]
    )
    multiplier = {"dev": 0.2, "staging": 0.5, "prod": 1.0}[environment]
    return (
        yaml_quantity(requests_cpu * multiplier, "cpu"),
        yaml_quantity(requests_memory * multiplier, "memory"),
        yaml_quantity(limits_cpu * multiplier, "cpu"),
        yaml_quantity(limits_memory * multiplier, "memory"),
        max(10, math.ceil(pods * multiplier)),
    )


def namespace_object(
    name: str, domain: str, environment: str, team: str
) -> dict[str, Any]:
    return {
        "apiVersion": "v1",
        "kind": "Namespace",
        "metadata": {
            "name": name,
            "labels": {
                "finserv.io/domain": domain,
                "finserv.io/env": environment,
                "finserv.io/team": team,
                "kubernetes.io/metadata.name": name,
            },
        },
    }


def resource_quota(
    name: str,
    domain: str,
    environment: str,
    sizing: tuple[str, str, str, str, int],
) -> dict[str, Any]:
    requests_cpu, requests_memory, limits_cpu, limits_memory, pods = sizing
    return {
        "apiVersion": "v1",
        "kind": "ResourceQuota",
        "metadata": {"name": f"{name}-quota", "namespace": name},
        "spec": {
            "hard": {
                "requests.cpu": requests_cpu,
                "requests.memory": f"{requests_memory}Gi",
                "limits.cpu": limits_cpu,
                "limits.memory": f"{limits_memory}Gi",
                "pods": str(pods),
            }
        },
    }


def limit_range(name: str) -> dict[str, Any]:
    return {
        "apiVersion": "v1",
        "kind": "LimitRange",
        "metadata": {"name": f"{name}-limits", "namespace": name},
        "spec": {
            "limits": [
                {
                    "type": "Container",
                    "default": {"cpu": "500m", "memory": "512Mi"},
                    "defaultRequest": {"cpu": "100m", "memory": "128Mi"},
                    "max": {"cpu": "2", "memory": "4Gi"},
                    "min": {"cpu": "50m", "memory": "64Mi"},
                }
            ]
        },
    }


def write_resources(path: Path, resources: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as output:
        yaml.safe_dump_all(
            resources,
            output,
            sort_keys=False,
            default_flow_style=False,
        )


def main() -> int:
    namespace_sets: dict[str, list[dict[str, Any]]] = {
        environment: [] for environment in ENVIRONMENTS
    }
    quota_sets: dict[str, list[dict[str, Any]]] = {
        environment: [] for environment in ENVIRONMENTS
    }
    limit_sets: dict[str, list[dict[str, Any]]] = {
        environment: [] for environment in ENVIRONMENTS
    }

    try:
        for environment in ENVIRONMENTS:
            for domain in DOMAINS:
                name = f"{domain}-{environment}"
                namespace_sets[environment].append(
                    namespace_object(name, domain, environment, domain)
                )
                quota_sets[environment].append(
                    resource_quota(
                        name, domain, environment, scaled_sizing(domain, environment)
                    )
                )
                limit_sets[environment].append(limit_range(name))

        shared_namespaces: list[dict[str, Any]] = []
        shared_quota_resources: list[dict[str, Any]] = []
        shared_limit_resources: list[dict[str, Any]] = []
        for name, team in SYSTEM_NAMESPACES:
            shared_namespaces.append(
                namespace_object(name, "system", "shared", team)
            )
            sizing = SYSTEM_SIZING[name]
            shared_quota_resources.append(
                resource_quota(
                    name,
                    "system",
                    "shared",
                    tuple(str(part) for part in sizing[:4]) + (sizing[4],),
                )
            )
            shared_limit_resources.append(limit_range(name))

        # Shared platform namespaces are emitted once so they are not duplicated
        # or relabelled differently across dev, staging, and prod manifests.
        write_resources(
            NAMESPACE_ROOT / "system-namespaces.yaml", shared_namespaces
        )

        for environment in ENVIRONMENTS:
            write_resources(
                NAMESPACE_ROOT / f"{environment}-namespaces.yaml",
                namespace_sets[environment],
            )
            write_resources(
                QUOTA_ROOT / f"{environment}-quotas.yaml",
                quota_sets[environment],
            )
            write_resources(
                LIMIT_ROOT / f"{environment}-limit-ranges.yaml",
                limit_sets[environment],
            )

        write_resources(
            QUOTA_ROOT / "system-quotas.yaml", shared_quota_resources
        )
        write_resources(
            LIMIT_ROOT / "system-limit-ranges.yaml", shared_limit_resources
        )

        obsolete = (
            QUOTA_ROOT / "production.yaml",
            QUOTA_ROOT / "domain-quotas.yaml",
            LIMIT_ROOT / "production.yaml",
            LIMIT_ROOT / "domain-limits.yaml",
        )
        for path in obsolete:
            if path.exists():
                path.unlink()
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"Namespace and quota generation failed: {error}", file=sys.stderr)
        return 1

    print(
        "Generated 12 application namespaces, 5 shared system namespaces, "
        "17 quotas, and 17 limit ranges."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
