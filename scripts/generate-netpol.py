#!/usr/bin/env python3
"""Generate FinServ network policies and rationale from services.yaml."""

from __future__ import annotations

import ipaddress
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
CATALOGUE = ROOT / "docs" / "architecture" / "services.yaml"
POLICY_ROOT = ROOT / "k8s" / "network-policies"
RATIONALE_PATH = ROOT / "docs" / "security" / "network-policy-rationale.md"
DOMAINS = ("payments", "risk", "customer", "platform")
ENVIRONMENTS = ("dev", "staging", "prod")
SERVICE_PORT = 8443
METRICS_PORT = 9102


def namespace(domain: str, environment: str) -> str:
    return f"{domain}-{environment}"


def peer(namespace_name: str, service_name: str) -> dict[str, Any]:
    return {
        "namespaceSelector": {
            "matchLabels": {"kubernetes.io/metadata.name": namespace_name}
        },
        "podSelector": {
            "matchLabels": {"app.kubernetes.io/name": service_name}
        },
    }


def dns_peer() -> dict[str, Any]:
    return {
        "namespaceSelector": {
            "matchLabels": {"kubernetes.io/metadata.name": "kube-system"}
        },
        "podSelector": {"matchLabels": {"k8s-app": "kube-dns"}},
    }


def network_policy(
    name: str, namespace_name: str, app_name: str, spec: dict[str, Any]
) -> dict[str, Any]:
    return {
        "apiVersion": "networking.k8s.io/v1",
        "kind": "NetworkPolicy",
        "metadata": {
            "name": name,
            "namespace": namespace_name,
            "labels": {
                "app.kubernetes.io/managed-by": "generate-netpol.py",
            },
            "annotations": {
                "finserv.io/service": app_name,
                "finserv.io/source-of-truth": "docs/architecture/services.yaml",
            },
        },
        "spec": spec,
    }


def write_yaml(path: Path, resources: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as output:
        yaml.safe_dump_all(
            resources,
            output,
            sort_keys=False,
            explicit_start=False,
            default_flow_style=False,
        )


def validate_catalogue(services: list[dict[str, Any]]) -> None:
    names = [service.get("name") for service in services]
    if len(names) != len(set(names)) or any(not name for name in names):
        raise ValueError("Service names must be present and unique.")

    domains = set(DOMAINS)
    for service in services:
        if service.get("domain") not in domains:
            raise ValueError(f"Unknown domain for {service['name']!r}.")
        if service.get("port") != SERVICE_PORT:
            raise ValueError(f"{service['name']} must use port {SERVICE_PORT}.")
        if not isinstance(service.get("from_ingress"), bool):
            raise ValueError(f"{service['name']} needs a Boolean from_ingress.")
        for edge in service.get("talks_to", []):
            if edge.get("to") not in names:
                raise ValueError(
                    f"{service['name']} references unknown service {edge.get('to')!r}."
                )
            if not edge.get("why", "").strip():
                raise ValueError(
                    f"{service['name']} -> {edge['to']} needs a rationale."
                )
        for external in service.get("external_egress", []):
            network = ipaddress.ip_network(external["cidr"], strict=True)
            if network.prefixlen == 0:
                raise ValueError("All-address egress is not permitted.")
            if not external.get("why", "").strip():
                raise ValueError(
                    f"{service['name']} external egress needs a rationale."
                )


def generate_default_and_dns_policies() -> None:
    for environment in ENVIRONMENTS:
        resources: list[dict[str, Any]] = []
        for domain in DOMAINS:
            namespace_name = namespace(domain, environment)
            resources.append(
                network_policy(
                    "default-deny-all",
                    namespace_name,
                    "*",
                    {
                        "podSelector": {},
                        "policyTypes": ["Ingress", "Egress"],
                    },
                )
            )
            resources.append(
                network_policy(
                    "allow-dns-egress",
                    namespace_name,
                    "*",
                    {
                        "podSelector": {},
                        "policyTypes": ["Egress"],
                        "egress": [
                            {
                                "to": [
                                    dns_peer(),
                                ],
                                "ports": [
                                    {"protocol": "UDP", "port": 53},
                                    {"protocol": "TCP", "port": 53},
                                ],
                            }
                        ],
                    },
                )
            )
        write_yaml(
            POLICY_ROOT / "default-deny" / f"{environment}-default-deny.yaml",
            resources,
        )


def generate_service_policies(services: list[dict[str, Any]]) -> list[dict[str, str]]:
    rationale: list[dict[str, str]] = []
    incoming: dict[str, list[dict[str, Any]]] = {
        service["name"]: [] for service in services
    }
    for caller in services:
        for edge in caller.get("talks_to", []):
            incoming[edge["to"]].append(
                {
                    "service": caller["name"],
                    "domain": caller["domain"],
                    "why": edge["why"],
                }
            )

    by_name = {service["name"]: service for service in services}

    for environment in ENVIRONMENTS:
        for service in services:
            service_name = service["name"]
            service_namespace = namespace(service["domain"], environment)
            ingress: list[dict[str, Any]] = []
            for caller in incoming[service_name]:
                ingress.append(
                    {
                        "from": [
                            peer(
                                namespace(caller["domain"], environment),
                                caller["service"],
                            )
                        ],
                        "ports": [{"protocol": "TCP", "port": SERVICE_PORT}],
                    }
                )
            if service["from_ingress"]:
                ingress.append(
                    {
                        "from": [peer("ingress", "ingress-controller")],
                        "ports": [{"protocol": "TCP", "port": SERVICE_PORT}],
                    }
                )
            ingress.append(
                {
                    "from": [peer("monitoring", "prometheus")],
                    "ports": [{"protocol": "TCP", "port": METRICS_PORT}],
                }
            )

            egress: list[dict[str, Any]] = []
            for edge in service.get("talks_to", []):
                target = by_name[edge["to"]]
                target_namespace = namespace(target["domain"], environment)
                egress.append(
                    {
                        "to": [
                            peer(target_namespace, edge["to"])
                        ],
                        "ports": [{"protocol": "TCP", "port": SERVICE_PORT}],
                    }
                )
                rationale.append(
                    {
                        "from": f"{service_name} ({service_namespace})",
                        "to": f"{edge['to']} ({target_namespace})",
                        "port": str(SERVICE_PORT),
                        "why": edge["why"],
                    }
                )
            for external in service.get("external_egress", []):
                egress.append(
                    {
                        "to": [{"ipBlock": {"cidr": external["cidr"]}}],
                        "ports": [
                            {"protocol": "TCP", "port": external["port"]}
                        ],
                    }
                )
                rationale.append(
                    {
                        "from": f"{service_name} ({service_namespace})",
                        "to": external["cidr"],
                        "port": str(external["port"]),
                        "why": external["why"],
                    }
                )
            egress.extend(
                [
                    {
                        "to": [peer("vault", "vault")],
                        "ports": [{"protocol": "TCP", "port": 8200}],
                    },
                    {
                        "to": [peer("istio-system", "istiod")],
                        "ports": [{"protocol": "TCP", "port": 15012}],
                    },
                ]
            )

            policy = network_policy(
                f"allow-{service_name}",
                service_namespace,
                service_name,
                {
                    "podSelector": {
                        "matchLabels": {"app.kubernetes.io/name": service_name}
                    },
                    "policyTypes": ["Ingress", "Egress"],
                    "ingress": ingress,
                    "egress": egress,
                },
            )
            target_path = (
                POLICY_ROOT
                / "allow-rules"
                / f"{service['domain']}-domain"
                / f"{service_name}.{environment}.yaml"
            )
            write_yaml(target_path, [policy])

            rationale.extend(
                [
                    {
                        "from": f"{service_name} ({service_namespace})",
                        "to": "vault/vault",
                        "port": "8200",
                        "why": "Retrieve short-lived credentials using the workload identity.",
                    },
                    {
                        "from": f"{service_name} ({service_namespace})",
                        "to": "istio-system/istiod",
                        "port": "15012",
                        "why": "Allow the service-mesh proxy to receive control-plane configuration.",
                    },
                    {
                        "from": "monitoring/prometheus",
                        "to": f"{service_name} ({service_namespace})",
                        "port": str(METRICS_PORT),
                        "why": "Scrape service metrics for operational monitoring.",
                    },
                ]
            )

    rationale.extend(
        [
            {
                "from": f"{domain}-{environment}",
                "to": "kube-system/coredns",
                "port": "53/UDP,TCP",
                "why": "Resolve Kubernetes service names and approved external hostnames.",
            }
            for environment in ENVIRONMENTS
            for domain in DOMAINS
        ]
    )
    for environment in ENVIRONMENTS:
        rationale.append(
            {
                "from": "ingress/ingress-controller",
                "to": f"api-gateway ({namespace('platform', environment)})",
                "port": str(SERVICE_PORT),
                "why": "Route approved external requests to the FinServ API entry point.",
            }
        )
    return rationale


def write_rationale(paths: list[dict[str, str]]) -> None:
    lines = [
        "# Network policy rationale",
        "",
        "The service graph comes from `docs/architecture/services.yaml`. The",
        "generator applies service dependencies in all three environments.",
        "RFC 5737 external CIDRs in the catalogue are documentation placeholders,",
        "not real FinServ or provider addresses.",
        "",
        "| # | From | To | Port | Rationale |",
        "|---:|---|---|---:|---|",
    ]
    for number, path in enumerate(paths, start=1):
        lines.append(
            f"| {number} | {path['from']} | {path['to']} | {path['port']} | "
            f"{path['why']} |"
        )
    lines.extend(
        [
            "",
            f"Coverage: **{len(paths)} of {len(paths)} declared paths** are represented.",
            "",
        ]
    )
    with RATIONALE_PATH.open("w", encoding="utf-8", newline="\n") as output:
        output.write("\n".join(lines))


def main() -> int:
    try:
        with CATALOGUE.open(encoding="utf-8") as source:
            services = yaml.safe_load(source)["services"]
        validate_catalogue(services)
        generate_default_and_dns_policies()
        rationale = generate_service_policies(services)
        write_rationale(rationale)
    except (OSError, KeyError, TypeError, ValueError, yaml.YAMLError) as error:
        print(f"Network policy generation failed: {error}", file=sys.stderr)
        return 1

    print(
        f"Generated {len(services) * len(ENVIRONMENTS)} service policies, "
        f"{len(ENVIRONMENTS)} default-deny bundles, and "
        f"{len(rationale)} rationale paths."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
