#!/usr/bin/env python3
"""Shared namespace labels and Pod Security Standard levels."""

from __future__ import annotations

from typing import Any


SYSTEM_TEAMS = {
    "monitoring": "monitoring",
    "security-tools": "security",
    "ingress": "network",
    "vault": "security",
    "istio-system": "platform",
}


def pss_levels(namespace: str, environment: str) -> dict[str, str]:
    if environment == "prod":
        level = "restricted"
        return {
            "pod-security.kubernetes.io/enforce": level,
            "pod-security.kubernetes.io/audit": level,
            "pod-security.kubernetes.io/warn": level,
        }
    if environment == "staging":
        return {
            "pod-security.kubernetes.io/enforce": "baseline",
            "pod-security.kubernetes.io/audit": "restricted",
            "pod-security.kubernetes.io/warn": "restricted",
        }
    if environment == "dev":
        return {
            "pod-security.kubernetes.io/enforce": "baseline",
            "pod-security.kubernetes.io/audit": "baseline",
            "pod-security.kubernetes.io/warn": "baseline",
        }

    system_levels = {
        "monitoring": "privileged",
        "security-tools": "privileged",
        "ingress": "baseline",
        "vault": "restricted",
        "istio-system": "baseline",
    }
    level = system_levels.get(namespace)
    if level is None:
        raise ValueError(f"No Pod Security level is defined for {namespace!r}.")
    return {
        "pod-security.kubernetes.io/enforce": level,
        "pod-security.kubernetes.io/audit": level,
        "pod-security.kubernetes.io/warn": level,
    }


def namespace_labels(
    name: str, domain: str, environment: str, team: str
) -> dict[str, str]:
    labels = {
        "finserv.io/domain": domain,
        "finserv.io/env": environment,
        "finserv.io/team": team,
        "kubernetes.io/metadata.name": name,
        **pss_levels(name, environment),
    }
    if environment in {"dev", "staging", "prod"}:
        labels["istio-injection"] = "enabled"
    return labels


def namespace_object(
    name: str, domain: str, environment: str, team: str
) -> dict[str, Any]:
    return {
        "apiVersion": "v1",
        "kind": "Namespace",
        "metadata": {
            "name": name,
            "labels": namespace_labels(name, domain, environment, team),
        },
    }
