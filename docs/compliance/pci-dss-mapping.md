# PCI DSS v4.0 evidence map and gap analysis

This is a design mapping, not an assessment, attestation, or statement of
compliance. Evidence paths point to repository artifacts; they do not prove
that a live control is deployed, operating effectively, or within a validated
cardholder data environment (CDE).

| Requirement | FinServ design controls | Repository evidence | Gap to close for an assessment |
|---:|---|---|---|
| 1. Network security controls | Domain/environment segmentation, default-deny NetworkPolicies, documented service dependencies, restricted mesh authorization and egress | `k8s/network-policies/`, `docs/architecture/services.yaml`, `docs/security/network-policy-rationale.md`, `k8s/service-mesh/traffic-policies/` | Confirm CDE scope, actual CNI enforcement, provider CIDRs, firewall rules, and tested flow evidence. RFC 5737 addresses are examples, not production allowlists. |
| 2. Secure configurations | Restricted PSS in production, hardened workload contexts, resource limits, image/registry admission policies | `k8s/pod-security/`, `k8s/sample-deployments/`, `k8s/admission-control/kyverno-policies/`, `Dockerfiles/sample-service.Dockerfile` | Establish approved build baselines, configuration ownership, and evidence of periodic configuration review on deployed systems. |
| 3. Protect stored account data | Vault-managed short-lived credentials, domain Transit keys described for PAN protection, encrypted Kubernetes Secret storage and backup design | `docs/security/vault-architecture.md`, `k8s/vault/vault-policies/`, `k8s/audit/encryption-config.yaml`, `docs/operations/platform-operations-runbook.md` | Application tokenization/PAN handling is not implemented here. Verify key custody, data minimization, database encryption, and provider/KMS configuration. |
| 4. Protect data in transit | Mesh-wide strict mTLS, workload identity, TLS Vault access, explicit external ServiceEntry | `k8s/service-mesh/mesh-config.yaml`, `k8s/service-mesh/traffic-policies/`, `docs/security/vault-architecture.md` | Validate certificates, cipher/protocol configuration, provider endpoints, and real application/network traffic. |
| 5. Protect systems from malicious software | Minimal digest-pinned images, scans/SBOM/signing pipeline, signature admission, Falco runtime rules | `docs/security/image-security-pipeline.md`, `Dockerfiles/sample-service.Dockerfile`, `k8s/admission-control/kyverno-policies/`, `k8s/audit/falco-rules/` | CI scanners, registries, approved signing keys, Falco runtime, and alert delivery are specified but not installed or run against a live workload here. |
| 6. Develop and maintain secure systems | Reviewed promotion path, image integrity checks, pinned build inputs, CI security stages, workload policy enforcement | `docs/security/image-security-pipeline.md`, `Dockerfiles/sample-service.Dockerfile`, `k8s/admission-control/kyverno-policies/`, `scripts/` | No production application source or operating CI system is included; provide secure-development, patch, code-review, and release records. |
| 7. Restrict access by business need | Six scoped personas, domain/environment RoleBindings, no Developer Secret reads, limited cluster administration | `docs/security/rbac-matrix.md`, `k8s/rbac/roles/`, `k8s/rbac/rolebindings/`, `k8s/rbac/clusterroles/` | Map real SSO groups to approved people, confirm least privilege in-cluster, and retain access-review evidence. |
| 8. Identify users and authenticate access | SSO group model, service-account identities, namespace-bound Vault Kubernetes auth, short-lived leases | `docs/security/rbac-matrix.md`, `k8s/rbac/`, `k8s/vault/vault-agent-config/vault-k8s-auth.md`, `k8s/vault/vault-policies/` | Configure the enterprise identity provider, MFA, reviewer identity, lifecycle/offboarding, and live authentication audit. |
| 9. Restrict physical access | Shared-responsibility boundary for provider facilities and Kubernetes host access; logical host/namespace controls | `docs/architecture/cluster-architecture.md`, `docs/compliance/audit-evidence-package.md` | Provider facility reports, visitor/access records, media handling, and CDE physical-scope evidence must come from the selected hosting provider. |
| 10. Log and monitor access | Kubernetes audit policy, Falco runtime and audit rules, alert routing, evidence retention target | `k8s/audit/audit-policy.yaml`, `k8s/audit/falco-rules/`, `docs/operations/scale-and-retention.md`, `k8s/monitoring/alert-rules.yaml` | Deploy and protect log pipelines, verify time synchronization, retention/deletion, review cadence, and actual alert response records. |
| 11. Test security regularly | Offline YAML/schema/Helm/link checks, network-policy generator and derived RBAC checks, documented scaling and DR tests | `scripts/validate-manifests.sh`, `scripts/check-links.py`, `scripts/generate-rbac-matrix.py`, `docs/operations/platform-operations-runbook.md` | Live penetration tests, vulnerability scans, CNI/mesh testing, and periodic test results are not present; schedule and retain them. |
| 12. Support information security with policies and programs | Incident response lifecycle, escalation model, runbooks, compliance checklist, evidence ownership | `docs/security/incident-response-playbook.md`, `docs/operations/`, `docs/compliance/compliance-checklist.md` | Assign real 24/7 contacts, approve reporting obligations, test the incident plan, and record management review and risk ownership. |

## Assessment boundary

The repository is an offline-validated platform design. No Kubernetes cluster,
CDE inventory, provider attestation, live audit log, penetration-test report,
production CI evidence, or assessor result is included. Before claiming
compliance, define the CDE and connected systems, select the provider/CNI and
controller versions, install the controls, collect operating evidence, and
have the responsible assessor validate applicability and effectiveness.
