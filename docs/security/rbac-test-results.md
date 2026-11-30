# RBAC test results

Result source: **derived from manifests**.
These are computed from the checked-in RBAC YAML; no live cluster authorization checks were run.

| Persona | Scope | get pods | get pods/log | create pods/exec | get secrets | create secrets | create deployments | delete deployments | get networkpolicies | create rolebindings |
|---|---|---|---|---|---|---|---|---|---|---|
| Platform Admin | `cluster` | no | no | no | no | no | no | no | yes | no |
| Namespace Admin | `payments-dev` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `payments-dev` | yes | yes | yes | no | no | no | no | no | no |
| CI/CD | `payments-dev` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `risk-dev` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `risk-dev` | yes | yes | yes | no | no | no | no | no | no |
| CI/CD | `risk-dev` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `customer-dev` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `customer-dev` | yes | yes | yes | no | no | no | no | no | no |
| CI/CD | `customer-dev` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `platform-dev` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `platform-dev` | yes | yes | yes | no | no | no | no | no | no |
| CI/CD | `platform-dev` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `payments-staging` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `payments-staging` | yes | yes | yes | no | no | no | no | no | no |
| CI/CD | `payments-staging` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `risk-staging` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `risk-staging` | yes | yes | yes | no | no | no | no | no | no |
| CI/CD | `risk-staging` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `customer-staging` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `customer-staging` | yes | yes | yes | no | no | no | no | no | no |
| CI/CD | `customer-staging` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `platform-staging` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `platform-staging` | yes | yes | yes | no | no | no | no | no | no |
| CI/CD | `platform-staging` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `payments-prod` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `payments-prod` | yes | yes | no | no | no | no | no | no | no |
| CI/CD | `payments-prod` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `risk-prod` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `risk-prod` | yes | yes | no | no | no | no | no | no | no |
| CI/CD | `risk-prod` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `customer-prod` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `customer-prod` | yes | yes | no | no | no | no | no | no | no |
| CI/CD | `customer-prod` | no | no | no | no | no | yes | no | no | no |
| Namespace Admin | `platform-prod` | yes | yes | no | yes | no | yes | yes | no | no |
| Developer | `platform-prod` | yes | yes | no | no | no | no | no | no | no |
| CI/CD | `platform-prod` | no | no | no | no | no | yes | no | no | no |
| Security Auditor | `cluster` | yes | yes | no | no | no | no | no | yes | no |
| Monitoring | `cluster` | yes | no | no | no | no | no | no | no | no |

Checks use the named verb/resource pair in the indicated namespace.
A `no` is an expected denial where the persona's role does not grant that action; this table does not represent a production-cluster run unless the result source says live.
