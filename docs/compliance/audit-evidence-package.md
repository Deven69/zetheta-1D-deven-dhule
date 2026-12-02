# Audit evidence package

This index organizes repository evidence for an Audit Day review. The files
show **specified controls**, not proof of live deployment or successful audit
testing. Attach signed, dated runtime evidence only after the platform is
deployed and the evidence owner has verified its origin and scope.

## Five Audit-Day evidence groups

| Group | Design evidence | Runtime evidence to collect when deployed |
|---|---|---|
| Segmentation | `k8s/network-policies/default-deny/`, `k8s/network-policies/allow-rules/`, `docs/architecture/services.yaml`, `docs/security/network-policy-rationale.md`, `k8s/service-mesh/traffic-policies/` | CNI/version and health; effective policy inventory; approved flow tests; denied-flow evidence; CDE and provider firewall boundaries. |
| Access control | `docs/security/rbac-matrix.md`, `k8s/rbac/`, `k8s/vault/vault-agent-config/vault-k8s-auth.md`, `k8s/vault/vault-policies/` | SSO group membership and approvals; live `kubectl auth can-i` results; access review; Vault authentication/lease audit; privileged-access and offboarding records. |
| Encryption | `k8s/audit/encryption-config.yaml`, `k8s/service-mesh/mesh-config.yaml`, `docs/security/vault-architecture.md`, `docs/operations/platform-operations-runbook.md` | KMS key ownership/configuration, etcd encryption verification, TLS certificate inventory, approved key rotation, encrypted backup and restore evidence. |
| Logging | `k8s/audit/audit-policy.yaml`, `k8s/audit/falco-rules/`, `k8s/monitoring/alert-rules.yaml`, `k8s/audit/falco-rules/alert-routing.yaml`, `docs/operations/scale-and-retention.md` | Audit/Falco/Alertmanager delivery tests; clock synchronization; protected log access; 12-month retention and 3-month online search proof; alert triage records. |
| Vulnerability management | `docs/security/image-security-pipeline.md`, `Dockerfiles/sample-service.Dockerfile`, `k8s/admission-control/kyverno-policies/`, `scripts/validate-manifests.sh` | Dated Trivy/Grype scans, SBOM, provenance and signature verification, registry digest, admission decision, remediation/exception record, and penetration-test results. |

## Evidence handling

For each collected item, record the control/requirement, system and environment,
collection time in UTC, source, collector, approval/change reference, retention
location, and integrity hash. Keep the original export read-only and restrict
access to authorized reviewers. Redact PAN, customer data, credentials, JWTs,
and Secret bodies from working copies.

The API audit policy records TokenReview metadata only so bearer JWT request
bodies are not copied into routine audit records. Confirm this setting and
the evidence-store protections with the assessor and security owner before
deployment. See the [PCI mapping](pci-dss-mapping.md) for known gaps and scope
limitations.
