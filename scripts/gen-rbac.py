#!/usr/bin/env python3
"""Generate scoped FinServ RBAC roles, bindings, and cluster personas."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
RBAC_ROOT = ROOT / "k8s" / "rbac"
DOMAINS = ("payments", "risk", "customer", "platform")
ENVIRONMENTS = ("dev", "staging", "prod")
NAMESPACES = {
    f"{domain}-{environment}" for domain in DOMAINS for environment in ENVIRONMENTS
}


def rule(
    api_groups: list[str], resources: list[str], verbs: list[str]
) -> dict[str, Any]:
    return {"apiGroups": api_groups, "resources": resources, "verbs": verbs}


def role(name: str, namespace: str, rules: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "apiVersion": "rbac.authorization.k8s.io/v1",
        "kind": "Role",
        "metadata": {"name": name, "namespace": namespace},
        "rules": rules,
    }


def role_binding(
    name: str,
    namespace: str,
    subject_kind: str,
    subject_name: str,
    role_name: str,
    subject_namespace: str | None = None,
) -> dict[str, Any]:
    subject: dict[str, str] = {"kind": subject_kind, "name": subject_name}
    if subject_namespace:
        subject["namespace"] = subject_namespace
    return {
        "apiVersion": "rbac.authorization.k8s.io/v1",
        "kind": "RoleBinding",
        "metadata": {"name": name, "namespace": namespace},
        "subjects": [subject],
        "roleRef": {
            "kind": "Role",
            "name": role_name,
            "apiGroup": "rbac.authorization.k8s.io",
        },
    }


def cluster_role(
    name: str,
    rules: list[dict[str, Any]],
    non_resource_urls: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "apiVersion": "rbac.authorization.k8s.io/v1",
        "kind": "ClusterRole",
        "metadata": {"name": name},
        "rules": rules,
    }
    if non_resource_urls:
        result["rules"].extend(non_resource_urls)
    return result


def cluster_role_binding(
    name: str,
    role_name: str,
    subject_kind: str,
    subject_name: str,
    subject_namespace: str | None = None,
) -> dict[str, Any]:
    subject: dict[str, str] = {"kind": subject_kind, "name": subject_name}
    if subject_namespace:
        subject["namespace"] = subject_namespace
    return {
        "apiVersion": "rbac.authorization.k8s.io/v1",
        "kind": "ClusterRoleBinding",
        "metadata": {"name": name},
        "subjects": [subject],
        "roleRef": {
            "kind": "ClusterRole",
            "name": role_name,
            "apiGroup": "rbac.authorization.k8s.io",
        },
    }


def service_account(name: str, namespace: str) -> dict[str, Any]:
    return {
        "apiVersion": "v1",
        "kind": "ServiceAccount",
        "metadata": {"name": name, "namespace": namespace},
        "automountServiceAccountToken": True,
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


def namespace_admin_rules() -> list[dict[str, Any]]:
    return [
        rule([""], ["pods", "pods/log", "events", "endpoints"], ["get", "list", "watch"]),
        rule(
            [""],
            ["services", "configmaps"],
            ["get", "list", "watch", "create", "update", "patch", "delete"],
        ),
        rule(
            ["apps"],
            ["deployments", "replicasets"],
            ["get", "list", "watch", "create", "update", "patch", "delete"],
        ),
        rule(
            ["autoscaling"],
            ["horizontalpodautoscalers"],
            ["get", "list", "watch", "create", "update", "patch", "delete"],
        ),
        rule(
            ["batch"],
            ["jobs", "cronjobs"],
            ["get", "list", "watch", "create", "update", "patch", "delete"],
        ),
        rule(
            ["policy"],
            ["poddisruptionbudgets"],
            ["get", "list", "watch", "create", "update", "patch", "delete"],
        ),
        rule([""], ["secrets"], ["get", "list", "watch"]),
    ]


def developer_rules() -> list[dict[str, Any]]:
    return [
        rule(
            ["", "apps", "autoscaling"],
            [
                "pods",
                "services",
                "events",
                "deployments",
                "replicasets",
                "horizontalpodautoscalers",
            ],
            ["get", "list", "watch"],
        ),
        rule([""], ["pods/log"], ["get"]),
    ]


def ci_deployer_rules() -> list[dict[str, Any]]:
    return [
        rule(
            ["", "apps", "autoscaling", "policy"],
            [
                "deployments",
                "services",
                "configmaps",
                "horizontalpodautoscalers",
                "poddisruptionbudgets",
            ],
            ["get", "list", "watch", "create", "update", "patch"],
        )
    ]


def generate_environment_roles(environment: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    roles: list[dict[str, Any]] = []
    bindings: list[dict[str, Any]] = [
        service_account("ci-deployer", f"platform-{environment}")
    ]
    ci_namespace = f"platform-{environment}"

    for domain in DOMAINS:
        namespace = f"{domain}-{environment}"
        admin_role = f"{domain}-namespace-admin"
        developer_role = f"{domain}-developer"
        ci_role = f"{domain}-ci-deployer"
        admin_group = (
            "finserv:platform-namespace-admins"
            if domain == "platform"
            else f"finserv:{domain}-admins"
        )
        developer_group = f"finserv:{domain}-developers"

        roles.extend(
            [
                role(admin_role, namespace, namespace_admin_rules()),
                role(developer_role, namespace, developer_rules()),
                role(ci_role, namespace, ci_deployer_rules()),
            ]
        )
        bindings.extend(
            [
                role_binding(
                    f"{admin_role}-binding",
                    namespace,
                    "Group",
                    admin_group,
                    admin_role,
                ),
                role_binding(
                    f"{developer_role}-binding",
                    namespace,
                    "Group",
                    developer_group,
                    developer_role,
                ),
                role_binding(
                    f"{ci_role}-binding",
                    namespace,
                    "ServiceAccount",
                    "ci-deployer",
                    ci_role,
                    ci_namespace,
                ),
            ]
        )

        if environment in ("dev", "staging"):
            exec_role = f"{domain}-developer-exec"
            roles.append(
                role(
                    exec_role,
                    namespace,
                    [rule([""], ["pods/exec"], ["create"])],
                )
            )
            bindings.append(
                role_binding(
                    f"{exec_role}-binding",
                    namespace,
                    "Group",
                    developer_group,
                    exec_role,
                )
            )

    write_resources(RBAC_ROOT / "roles" / f"{environment}-roles.yaml", roles)
    write_resources(
        RBAC_ROOT / "rolebindings" / f"{environment}-rolebindings.yaml", bindings
    )
    return roles, bindings


def generate_cluster_roles() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    platform_admin = cluster_role(
        "finserv-platform-admin",
        [
            rule([""], ["namespaces"], ["get", "list", "watch", "create", "update", "patch", "delete"]),
            rule([""], ["nodes", "nodes/metrics", "persistentvolumes"], ["get", "list", "watch"]),
            rule(["storage.k8s.io"], ["storageclasses"], ["get", "list", "watch"]),
            rule(
                ["networking.k8s.io"],
                ["networkpolicies"],
                ["get", "list", "watch", "create", "update", "patch", "delete"],
            ),
            rule([""], ["resourcequotas", "limitranges"], ["get", "list", "watch"]),
            rule(
                ["apps"],
                ["deployments", "daemonsets", "statefulsets"],
                ["get", "list", "watch"],
            ),
        ],
    )
    auditor = cluster_role(
        "finserv-security-auditor",
        [
            rule(
                [
                    "",
                    "apps",
                    "autoscaling",
                    "batch",
                    "networking.k8s.io",
                    "policy",
                    "rbac.authorization.k8s.io",
                    "storage.k8s.io",
                ],
                [
                    "namespaces",
                    "nodes",
                    "pods",
                    "pods/log",
                    "services",
                    "deployments",
                    "replicasets",
                    "statefulsets",
                    "jobs",
                    "cronjobs",
                    "horizontalpodautoscalers",
                    "poddisruptionbudgets",
                    "networkpolicies",
                    "roles",
                    "rolebindings",
                    "clusterroles",
                    "clusterrolebindings",
                    "resourcequotas",
                    "limitranges",
                    "storageclasses",
                ],
                ["get", "list", "watch"],
            )
        ],
    )
    monitoring = cluster_role(
        "finserv-monitoring",
        [
            rule(
                [""],
                ["nodes", "nodes/metrics", "pods", "services", "endpoints"],
                ["get", "list", "watch"],
            ),
            rule(
                ["apps", "autoscaling"],
                [
                    "deployments",
                    "replicasets",
                    "statefulsets",
                    "horizontalpodautoscalers",
                ],
                ["get", "list", "watch"],
            ),
            rule(["metrics.k8s.io"], ["pods", "nodes"], ["get", "list"]),
        ],
        [{"nonResourceURLs": ["/metrics"], "verbs": ["get"]}],
    )

    roles = [platform_admin, auditor, monitoring]
    bindings = [
        cluster_role_binding(
            "finserv-platform-admins",
            "finserv-platform-admin",
            "Group",
            "finserv:platform-admins",
        ),
        cluster_role_binding(
            "finserv-security-auditors",
            "finserv-security-auditor",
            "Group",
            "finserv:security-auditors",
        ),
        service_account("prometheus", "monitoring"),
        cluster_role_binding(
            "finserv-monitoring",
            "finserv-monitoring",
            "ServiceAccount",
            "prometheus",
            "monitoring",
        ),
    ]
    write_resources(RBAC_ROOT / "clusterroles" / "platform-personas.yaml", roles)
    write_resources(
        RBAC_ROOT / "clusterrolebindings" / "platform-personas.yaml", bindings
    )
    return roles, bindings


def main() -> int:
    try:
        for path in (RBAC_ROOT / "roles").glob("*.yaml"):
            path.unlink()
        for path in (RBAC_ROOT / "rolebindings").glob("*.yaml"):
            path.unlink()
        for path in (RBAC_ROOT / "clusterroles").glob("*.yaml"):
            path.unlink()
        for path in (RBAC_ROOT / "clusterrolebindings").glob("*.yaml"):
            path.unlink()

        for directory in (
            RBAC_ROOT / "roles",
            RBAC_ROOT / "rolebindings",
            RBAC_ROOT / "clusterroles",
            RBAC_ROOT / "clusterrolebindings",
        ):
            for path in directory.glob(".gitkeep"):
                path.unlink()

        for environment in ENVIRONMENTS:
            generate_environment_roles(environment)
        generate_cluster_roles()

        legacy = RBAC_ROOT / "roles.yaml"
        if legacy.exists():
            legacy.unlink()
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"RBAC generation failed: {error}", file=sys.stderr)
        return 1

    print(
        "Generated namespace roles/bindings for 12 namespaces, developer exec "
        "roles for dev and staging, and three cluster personas."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
