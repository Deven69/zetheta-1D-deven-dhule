# Operation Fortress

Operation Fortress is a security-hardened Kubernetes platform design for the
fictional fintech **FinServ Digital**. It specifies payments, risk, customer,
and platform domains across dev, staging, and prod, with offline-validatable
manifests, least-privilege RBAC, default-deny networking, Vault identity,
Pod Security Standards, Kyverno admission, strict mTLS, runtime detection,
autoscaling, and PCI evidence. The platform design is specified and validated
offline; cluster installation and provider controls are implementation work
outside this repository.

## Architecture at a glance

The platform uses one namespace per domain and environment, shared system
namespaces, quota/limit boundaries, Restricted production PSS, signed
digest-pinned images, and an explicit service dependency graph.

![FinServ Digital cluster architecture](docs/architecture/cluster-diagram.png)

The [service dependency map](docs/architecture/service-dependency-map.png)
and [network flow diagram](docs/security/network-flow-diagram.png) are
included as PNG exports with their editable Mermaid sources:
[dependency source](docs/architecture/service-dependency-map.mmd) and
[network flow guide](docs/security/network-flow-diagram.md) with its
[Mermaid source](docs/security/network-flow-diagram.mmd).

## Repository map

| Path | Contents |
|---|---|
| `.zetheta-project.json` | Zetheta project metadata |
| `README.md`, `SUBMISSION.md` | Project overview, decisions, stakeholders, and evidence index |
| `docs/architecture/` | Cluster design, namespace hierarchy, service catalogue, and architecture diagrams |
| `docs/security/` | RBAC, network flows, Vault, image pipeline, mesh evaluation, incident response, case study, and simulation |
| `docs/compliance/` | PCI mapping/gaps, five-group evidence package, checklist, and validation report |
| `docs/operations/` | Developer onboarding, platform runbook, troubleshooting, scaling, and retention assumptions |
| `k8s/namespaces/`, `k8s/rbac/` | Environment namespaces, shared namespaces, and scoped access controls |
| `k8s/network-policies/`, `k8s/pod-security/` | Default-deny/allow policies and PSS namespace/workload examples |
| `k8s/resource-quotas/`, `k8s/limit-ranges/` | Environment and shared-system capacity boundaries |
| `k8s/vault/`, `k8s/admission-control/` | Vault policy/auth examples and selected Kyverno policies |
| `k8s/audit/`, `k8s/service-mesh/` | API audit, Falco, alerting, Istio, and payment traffic policies |
| `k8s/monitoring/` | HPA/PDB, Prometheus alert rules, and three dashboard specifications |
| `k8s/sample-deployments/` | Payment gateway and fraud detection reference workloads |
| `helm/` | Reusable service chart and dev/staging/prod values |
| `Dockerfiles/sample-service.Dockerfile` | Digest-pinned, non-root multi-stage build reference |
| `scripts/` | Manifest/link validation and namespace, network, Vault, and RBAC generators |

## Validation

Run from the repository root:

```sh
./scripts/validate-manifests.sh
helm lint helm -f helm/values-prod.yaml
helm template payment-gateway helm -f helm/values-prod.yaml \
  | kubeconform -strict -ignore-missing-schemas -summary -
python scripts/check-links.py
```

The validation script runs yamllint and strict kubeconform on Kubernetes YAML,
excluding Falco rules and dashboard specifications. Helm templates are checked
separately. Custom-resource schemas for Kyverno, Istio, and PrometheusRule are
skipped where schemas are unavailable; validate them against the exact
controller versions selected for deployment. See
[`docs/compliance/yaml-validation-report.txt`](docs/compliance/yaml-validation-report.txt)
for the final offline run record.

## Day progress

| Day | Work | Status |
|---|---|---|
| 1 | Repository structure, service catalogue, network policy generation, and diagrams | Complete — generated and offline-checked |
| 2 | Namespaces, quotas, RBAC, PSS labels, and workload security templates | Complete — generated and offline-checked |
| 3 | Vault, Kyverno, audit/Falco, and service-mesh design | Complete — specified and YAML-checked; controller/live checks remain deployment-time |
| 4 | Helm chart, scaling/monitoring, operations, PCI evidence, and submission review | Complete — specified and offline-validated; no live cluster evidence claimed |

## Key decisions

- **Admission:** Kyverno is the selected image/resource admission controller.
- **Network enforcement:** Calico Open Source is the design CNI baseline for
  standard Kubernetes NetworkPolicy; provider and Istio CNI compatibility
  requires version testing before installation.
- **Identity:** Vault Agent supplies scoped short-lived credentials; Developers
  can read logs but do not get production exec or Secret access.
- **Workload/network security:** production uses Restricted PSS,
  default-deny policies, strict mesh mTLS, and immutable signed image digests.
- **Capacity:** payment HPA maxima total 95 autoscaled Pods plus one fixed
  scheduler replica, below the 140-Pod namespace quota.

The image digests in the Helm values are illustrative until the first signed
build.

See the
[ADR decision log](SUBMISSION.md#adr-decision-log) and
[PCI evidence map](docs/compliance/pci-dss-mapping.md).

## Stakeholders served

CISO Priya receives traceable PCI controls and explicit evidence gaps;
Ananya and Vikram receive a shared Helm workflow, log access, and a single
Vault-backed secret-delivery action; VP Sanjay receives cost guardrails,
runbooks, and a documented 5x growth estimate.

## Scope and submission notes

The YAML, Helm templates, generators, and local documentation references are
validated offline. Runtime integrations, real provider ranges, live cluster
behavior, production keys, and assessor evidence are not represented as
tested. Diagram PNG exports are present; real operational screenshots and
the official submission topics list must come from the project owner. The
repository transfer to ZethetaIntern is also an owner action and has not been
performed.
