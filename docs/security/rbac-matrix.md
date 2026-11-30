# RBAC matrix

All roles are namespace-scoped unless explicitly marked cluster-scoped.

| Persona | Scope | Allowed | Explicitly denied |
|---|---|---|---|
| Platform Admin | cluster | lifecycle, policy, nodes | direct secret values by default |
| Namespace Admin | one namespace | workloads, config, events | RBAC and namespace mutation |
| Developer | one namespace | get/list/watch workloads and logs | exec, secrets, RBAC |
| CI/CD service account | one namespace | apply workloads and services | nodes, RBAC, secrets |
| Security Auditor | cluster read-only | policy, RBAC, audit metadata | workload mutation and secret values |
| Monitoring service account | cluster read-only | discovery and metrics endpoints | mutation and secret access |

The generated bindings use `finserv:<domain>-admins` and
`finserv:<domain>-developers`; auditors use `finserv:security-auditors`.
Platform administrators receive the named `finserv-platform-admin` role,
which does not grant Secret reads. Full `cluster-admin` is reserved for an
approved, time-limited break-glass procedure with recorded incident or change
approval; do not bind routine human accounts to `system:masters`.
