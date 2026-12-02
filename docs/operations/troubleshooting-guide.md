# Troubleshooting guide

Start with read-only evidence: `kubectl get`, `kubectl describe`,
`kubectl logs`, events, HPA state, quota usage, policy reports, Vault health,
and mesh telemetry. Confirm the current context and namespace before every
command. Developers have log access but no production exec or Secret access.

| Symptom | First checks | Likely cause and response |
|---|---|---|
| Pod is `Pending` | `kubectl describe pod` and namespace events | Quota, node capacity, taint/toleration, or topology constraint. Keep placement controls; request capacity or adjust an approved resource request. |
| `ImagePullBackOff` | Pod events and image reference | Wrong digest, missing registry permission, or unavailable image. Verify the signed artifact and registry identity; do not use an untrusted public image. |
| `ErrImagePull` after promotion | Compare the release digest and registry manifest | Registry cannot resolve or fetch the promoted digest. Stop promotion and have the release owner repair the artifact reference. |
| Pod is `CrashLoopBackOff` | Previous-container logs and restart count | Startup failure, invalid configuration, or application error. Use logs/events; production exec is not a workaround. |
| Readiness probe fails | Probe path/port, application logs, mesh sidecar status | Application is not ready, TLS/port mismatch, or dependency unavailable. Verify the health endpoint and approved network paths. |
| Liveness probe restarts the Pod | Restart history and liveness response | Probe may be too aggressive or the process is unhealthy. Diagnose the application and tune probes through review. |
| Vault Agent cannot authenticate | Pod events and Vault auth/audit status | ServiceAccount, namespace, role, or Kubernetes auth configuration mismatch. Platform Security checks the binding; never copy a token. |
| Secret file is missing | Pod annotations, Vault Agent logs, exact path | Injector is not enabled or policy/path does not match. Compare with the provisioned role and path; do not create a Kubernetes Secret. |
| Vault lease renewal fails | Vault health, lease duration, audit events | Vault availability or database credential backend issue. Notify Platform Security and the database owner; revoke a compromised lease. |
| `forbidden` from Kubernetes API | `kubectl auth can-i` and current context | Wrong group/context or intended least-privilege denial. Request the documented role; do not borrow a service-account token. |
| Kyverno rejects a Pod | Admission message, digest, signature, registry | Missing/invalid digest or signature, unapproved registry, or resource policy violation. Correct and re-sign the artifact or manifest. |
| Network request times out | NetworkPolicy selection, service endpoints, mesh telemetry | Missing approved dependency, DNS, mTLS, or CNI enforcement issue. Submit the five-tuple and rationale for security review. |
| HPA does not scale | `kubectl get hpa` and `kubectl top pods` | Metrics API unavailable, CPU requests missing, or utilization below target. Restore metrics and verify requests before changing thresholds. |
| HPA is at maximum | HPA desired/current replicas, quota, node headroom | Demand exceeds the configured ceiling or resources. Use the capacity runbook; do not raise limits without load evidence. |
| Payment Pods remain Pending during a burst | Quota, events, node autoscaler, node-pool labels | Payments pool lacks warm capacity, quota is exhausted, or placement labels do not match. Page Platform Operations and follow the approved scaling plan. |
| Service has no endpoints | Service selector versus Pod labels/readiness | Selector mismatch or Pods not Ready. Compare labels exactly and check readiness before changing traffic. |
| Strict mTLS connection fails | Sidecar injection, proxy status, PeerAuthentication | Pod lacks a sidecar/certificate or peer identity is not trusted. Check mesh telemetry and correct injection/identity; do not disable STRICT. |
| PDB blocks a node drain | `kubectl get pdb -n payments-prod` | Too few healthy replicas for voluntary disruption. Restore healthy capacity or schedule a reviewed maintenance window; do not delete the PDB to force a drain. |
| Quota warning exceeds 85% | ResourceQuota used/hard values and HPA state | Scaling or requests are approaching the namespace budget. Review capacity and spend with service owners before expanding quota. |
| Falco alert fires | Alert priority, Pod, process/network event, audit context | Possible shell, cardholder access, etcd connection, miner, or denied Secret read. Preserve evidence and follow the incident playbook. |

Provide Platform Operations with the context, namespace, Pod or Deployment,
image digest, exact timestamp, error, and relevant event/log lines. Redact
customer data and secrets. Suspected credential exposure or exfiltration goes
to Security on-call immediately.
