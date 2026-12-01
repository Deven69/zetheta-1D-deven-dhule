#!/usr/bin/env python3
"""Generate domain- and environment-scoped FinServ Vault policies."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY_DIR = ROOT / "k8s" / "vault" / "vault-policies"
DOMAINS = ("payments", "risk", "customer", "platform")
ENVIRONMENTS = ("dev", "staging", "prod")
TRANSIT_DOMAINS = {"payments", "customer"}


def policy(domain: str, environment: str) -> str:
    scope = f"{environment}/{domain}"
    role = f"{domain}-{environment}"
    blocks = [
        f'''path "secret/data/{scope}/*" {{
  capabilities = ["read", "list"]
}}

path "secret/metadata/{scope}/*" {{
  capabilities = ["list"]
}}

path "database/creds/{role}" {{
  capabilities = ["read"]
}}'''
    ]
    if domain in TRANSIT_DOMAINS:
        blocks.append(
            f'''path "transit/encrypt/{domain}-key" {{
  capabilities = ["update"]
}}

path "transit/decrypt/{domain}-key" {{
  capabilities = ["update"]
}}'''
        )
    return "\n\n".join(blocks) + "\n"


def main() -> None:
    POLICY_DIR.mkdir(parents=True, exist_ok=True)
    for domain in DOMAINS:
        for environment in ENVIRONMENTS:
            path = POLICY_DIR / f"{domain}-{environment}.hcl"
            path.write_text(policy(domain, environment), encoding="utf-8")
    print(f"Generated {len(DOMAINS) * len(ENVIRONMENTS)} Vault policies.")


if __name__ == "__main__":
    main()
