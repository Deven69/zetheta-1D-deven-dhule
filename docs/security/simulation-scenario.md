# C4.3 security simulation: payment workload egress attempt

## Scenario

In a controlled, non-production exercise, a compromised payment-gateway
container attempts to scan destinations outside the approved payment-service
graph and then reads a protected cardholder-data path. Do not generate real
exfiltration traffic or use production customer data.

## Expected controls and alerts

| Phase | Expected behavior | Evidence |
|---|---|---|
| Egress attempt | Namespace default-deny and service-specific allow rules block undeclared egress, assuming the selected CNI enforces Kubernetes NetworkPolicy. Istio `REGISTRY_ONLY` and caller authorization provide a second policy boundary for meshed traffic. | `k8s/network-policies/default-deny/`, `k8s/network-policies/allow-rules/`, `k8s/service-mesh/mesh-config.yaml`, `k8s/service-mesh/traffic-policies/` |
| Runtime detection | Falco emits a warning for unexpected payments egress and a critical event for cardholder-path reads. | `k8s/audit/falco-rules/finserv-rules.yaml` |
| Alert delivery | Falcosidekick forwards alerts to Alertmanager and Slack; Alertmanager routes critical events to PagerDuty and other priorities to Slack. | `k8s/audit/falco-rules/falco-values.yaml`, `k8s/audit/falco-rules/alert-routing.yaml` |
| Identity evidence | Audit records workload/service-account metadata; Vault records scoped credential access and leases. | `k8s/audit/audit-policy.yaml`, `k8s/vault/vault-policies/`, `docs/security/vault-architecture.md` |

## Automated and manual actions

**Automated preventive actions:** NetworkPolicy denies flows not explicitly
allowed; mesh authorization and `REGISTRY_ONLY` reject undeclared mesh
callers/hosts; Kyverno prevents a replacement Pod from being admitted if it
violates the image signature, registry, or resource policy. Alerting routes
the event to the configured responders.

**Not automated in this design:** Falco/Falcosidekick alerting does not itself
remove labels, suspend Deployments, revoke Vault leases, or quarantine images.
No autonomous response controller is specified. These high-impact actions
remain operator decisions to avoid accidental payment outages.

**Manual response:** The incident commander preserves the Pod identity, image
digest, audit/Falco/network events, and Vault lease context; removes the
compromised Pod's `app.kubernetes.io/name` label to stop workload-specific
allow policies matching it; verifies any namespace-wide DNS/system exceptions;
and suspends or scales down the controller so a normal replacement is not
created. The responder then suspends the identity, revokes relevant Vault
leases, quarantines the digest, and follows the
[incident response playbook](incident-response-playbook.md). Label removal
reduces allowed traffic but is not complete isolation; use approved CNI/host
isolation or a quarantine namespace if needed.

## Exercise success criteria

- The test destination is outside the approved allowlist and is not reachable.
- Falco produces the expected rule and priority; the alert reaches the
  correct responder route.
- The responder can identify namespace, Pod, service account, digest, event
  time, and related Vault lease without exposing credential values.
- Label-based containment and the controller replacement risk are handled
  correctly, and the operator verifies remaining flows.
- The team records detection/response times, gaps, and corrective owners.

This is a documented tabletop/lab scenario. It has not been run against a
live cluster; Falco and CNI rule validation remain deployment-time checks.
