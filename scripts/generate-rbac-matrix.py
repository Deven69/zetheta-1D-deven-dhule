#!/usr/bin/env python3
"""Derive or query the FinServ RBAC test matrix."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
RBAC_ROOT = ROOT / "k8s" / "rbac"
OUTPUT = ROOT / "docs" / "security" / "rbac-test-results.md"
DOMAINS = ("payments", "risk", "customer", "platform")
ENVIRONMENTS = ("dev", "staging", "prod")
CHECKS = (
    ("get pods", "get", "pods", ""),
    ("get pods/log", "get", "pods/log", ""),
    ("create pods/exec", "create", "pods/exec", ""),
    ("get secrets", "get", "secrets", ""),
    ("create secrets", "create", "secrets", ""),
    ("create deployments", "create", "deployments", "apps"),
    ("delete deployments", "delete", "deployments", "apps"),
    ("get networkpolicies", "get", "networkpolicies", "networking.k8s.io"),
    ("create rolebindings", "create", "rolebindings", "rbac.authorization.k8s.io"),
)


def load_objects(directory: Path) -> list[dict[str, Any]]:
    resources: list[dict[str, Any]] = []
    for path in sorted(directory.glob("*.yaml")):
        with path.open(encoding="utf-8") as source:
            resources.extend(item for item in yaml.safe_load_all(source) if item)
    return resources


def testers() -> list[dict[str, Any]]:
    result = [
        {
            "persona": "Platform Admin",
            "scope": "cluster",
            "namespace": "payments-prod",
            "user": "rbac-check-platform-admin",
            "groups": ["finserv:platform-admins"],
        }
    ]
    for environment in ENVIRONMENTS:
        for domain in DOMAINS:
            namespace = f"{domain}-{environment}"
            result.extend(
                [
                    {
                        "persona": "Namespace Admin",
                        "scope": namespace,
                        "namespace": namespace,
                        "user": f"rbac-check-{domain}-admin",
                        "groups": [
                            "finserv:platform-namespace-admins"
                            if domain == "platform"
                            else f"finserv:{domain}-admins"
                        ],
                    },
                    {
                        "persona": "Developer",
                        "scope": namespace,
                        "namespace": namespace,
                        "user": f"rbac-check-{domain}-developer",
                        "groups": [f"finserv:{domain}-developers"],
                    },
                    {
                        "persona": "CI/CD",
                        "scope": namespace,
                        "namespace": namespace,
                        "user": f"system:serviceaccount:platform-{environment}:ci-deployer",
                        "groups": [],
                    },
                ]
            )
    result.extend(
        [
            {
                "persona": "Security Auditor",
                "scope": "cluster",
                "namespace": "payments-prod",
                "user": "rbac-check-security-auditor",
                "groups": ["finserv:security-auditors"],
            },
            {
                "persona": "Monitoring",
                "scope": "cluster",
                "namespace": "payments-prod",
                "user": "system:serviceaccount:monitoring:prometheus",
                "groups": [],
            },
        ]
    )
    return result


def subject_matches(subject: dict[str, str], tester: dict[str, Any]) -> bool:
    kind = subject.get("kind")
    if kind == "User":
        return subject.get("name") == tester["user"]
    if kind == "Group":
        return subject.get("name") in tester["groups"]
    if kind == "ServiceAccount":
        identity = f"system:serviceaccount:{subject.get('namespace')}:{subject.get('name')}"
        return identity == tester["user"]
    return False


def role_rules_for(
    tester: dict[str, Any],
    namespace: str,
    role_index: dict[tuple[str, str], dict[str, Any]],
    cluster_role_index: dict[str, dict[str, Any]],
    role_bindings: list[dict[str, Any]],
    cluster_role_bindings: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    rules: list[dict[str, Any]] = []
    for binding in role_bindings:
        if binding.get("metadata", {}).get("namespace") != namespace:
            continue
        if not any(
            subject_matches(subject, tester)
            for subject in binding.get("subjects", [])
        ):
            continue
        ref = binding.get("roleRef", {})
        if ref.get("kind") == "Role":
            role = role_index.get((namespace, ref.get("name", "")))
            if role:
                rules.extend(role.get("rules", []))
        elif ref.get("kind") == "ClusterRole":
            cluster_role = cluster_role_index.get(ref.get("name", ""))
            if cluster_role:
                rules.extend(cluster_role.get("rules", []))

    for binding in cluster_role_bindings:
        if not any(
            subject_matches(subject, tester)
            for subject in binding.get("subjects", [])
        ):
            continue
        cluster_role = cluster_role_index.get(
            binding.get("roleRef", {}).get("name", "")
        )
        if cluster_role:
            rules.extend(cluster_role.get("rules", []))
    return rules


def can_i_derive(
    tester: dict[str, Any],
    check: tuple[str, str, str, str],
    namespaced_roles: list[dict[str, Any]],
    cluster_roles: list[dict[str, Any]],
    role_bindings: list[dict[str, Any]],
    cluster_role_bindings: list[dict[str, Any]],
) -> bool:
    role_index = {
        (obj["metadata"]["namespace"], obj["metadata"]["name"]): obj
        for obj in namespaced_roles
    }
    cluster_role_index = {obj["metadata"]["name"]: obj for obj in cluster_roles}
    _, verb, resource, api_group = check
    rules = role_rules_for(
        tester,
        tester["namespace"],
        role_index,
        cluster_role_index,
        role_bindings,
        cluster_role_bindings,
    )
    for rule in rules:
        if verb not in rule.get("verbs", []) and "*" not in rule.get("verbs", []):
            continue
        if api_group not in rule.get("apiGroups", []) and "*" not in rule.get(
            "apiGroups", []
        ):
            continue
        if resource not in rule.get("resources", []) and "*" not in rule.get(
            "resources", []
        ):
            continue
        return True
    return False


def query_cluster(tester: dict[str, Any], check: tuple[str, str, str, str]) -> str:
    _, verb, resource, _ = check
    command = [
        "kubectl",
        "auth",
        "can-i",
        verb,
        resource,
        "--namespace",
        tester["namespace"],
        f"--as={tester['user']}",
    ]
    command.extend(f"--as-group={group}" for group in tester["groups"])
    completed = subprocess.run(
        command,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    answer = completed.stdout.strip().lower()
    if answer not in ("yes", "no"):
        detail = completed.stderr.strip() or completed.stdout.strip()
        raise RuntimeError(
            f"kubectl auth can-i failed for {tester['persona']} "
            f"({tester['scope']}), {verb} {resource}: {detail}"
        )
    return answer


def markdown_report(
    rows: list[tuple[dict[str, Any], list[str]]], mode: str, context: str | None
) -> str:
    labels = [check[0] for check in CHECKS]
    lines = [
        "# RBAC test results",
        "",
        f"Result source: **{mode}**.",
    ]
    if mode == "derived from manifests":
        lines.append(
            "These are computed from the checked-in RBAC YAML; no live cluster "
            "authorization checks were run."
        )
    else:
        lines.append(f"Cluster context: `{context}`. Results are from live kubectl checks.")
    lines.extend(
        [
            "",
            "| Persona | Scope | " + " | ".join(labels) + " |",
            "|---|---|" + "|".join("---" for _ in labels) + "|",
        ]
    )
    for tester, results in rows:
        lines.append(
            f"| {tester['persona']} | `{tester['scope']}` | "
            + " | ".join(results)
            + " |"
        )
    lines.extend(
        [
            "",
            "Checks use the named verb/resource pair in the indicated namespace.",
            "A `no` is an expected denial where the persona's role does not grant "
            "that action; this table does not represent a production-cluster run "
            "unless the result source says live.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--derive",
        action="store_true",
        help="calculate authorization from the checked-in RBAC manifests",
    )
    args = parser.parse_args()

    try:
        namespaced_roles = load_objects(RBAC_ROOT / "roles")
        role_bindings = [
            obj
            for obj in load_objects(RBAC_ROOT / "rolebindings")
            if obj.get("kind") == "RoleBinding"
        ]
        cluster_roles = load_objects(RBAC_ROOT / "clusterroles")
        cluster_role_bindings = [
            obj
            for obj in load_objects(RBAC_ROOT / "clusterrolebindings")
            if obj.get("kind") == "ClusterRoleBinding"
        ]

        context: str | None = None
        if args.derive:
            mode = "derived from manifests"
            rows = [
                (
                    tester,
                    [
                        "yes"
                        if can_i_derive(
                            tester,
                            check,
                            namespaced_roles,
                            cluster_roles,
                            role_bindings,
                            cluster_role_bindings,
                        )
                        else "no"
                        for check in CHECKS
                    ],
                )
                for tester in testers()
            ]
        else:
            context_result = subprocess.run(
                ["kubectl", "config", "current-context"],
                check=False,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            if context_result.returncode != 0:
                detail = context_result.stderr.strip() or context_result.stdout.strip()
                raise RuntimeError(f"Unable to read kubectl context: {detail}")
            context = context_result.stdout.strip()
            if not context:
                raise RuntimeError("kubectl has no current context selected.")
            mode = "live kubectl auth can-i"
            rows = [
                (
                    tester,
                    [query_cluster(tester, check) for check in CHECKS],
                )
                for tester in testers()
            ]

        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        OUTPUT.write_text(markdown_report(rows, mode, context), encoding="utf-8")
    except (OSError, RuntimeError, yaml.YAMLError) as error:
        print(f"RBAC matrix generation failed: {error}", file=sys.stderr)
        return 1

    print(f"Wrote {OUTPUT.relative_to(ROOT)} using {mode}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
