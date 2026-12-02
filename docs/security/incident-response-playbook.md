# Incident response playbook

This playbook describes the FinServ Digital response design. Use the
organization's approved incident channel, on-call roster, and evidence store;
the role names below are not contact details.

## Prepare

- Keep the Security, Platform Operations, service owner, privacy, and
  executive escalation rosters current and exercised.
- Verify API audit, Falco, admission, network, Vault, registry, and
  Alertmanager evidence reaches access-controlled, tamper-resistant storage.
- Exercise Vault lease revocation, image quarantine, encrypted etcd restore,
  and payments-pool isolation.
- Keep known-good signed digests, restore points, and recovery contacts
  available to the incident commander.

## Detect and declare

Correlate the alert with API audit events, Falco, admission results, network
telemetry, Vault lease history, image digest, namespace, service account, and
change records. Do not copy secret values or customer data into chat or
tickets.

| Severity | Example | Initial response target | Lead |
|---|---|---:|---|
| SEV-1 Critical | Suspected PAN/credential exfiltration, active production compromise, or confirmed material data exposure | 15 minutes | Security incident commander |
| SEV-2 High | Confirmed unauthorized production access or compromised workload with no known exfiltration | 30 minutes | Security on-call with Platform Operations |
| SEV-3 Moderate | A suspicious action was blocked and there is no evidence of successful access | 1 business hour | Platform Security |

The incident commander can raise severity at any time. Notify the service
owner and Platform Operations immediately; engage CISO Priya and the privacy
lead for suspected data exposure. Notify VP Sanjay through the incident
commander when customer impact, material service interruption, or a required
executive decision is likely.

## B3.3 breach scenarios

Secret-read detection by the Falco rule requires the k8saudit plugin and the
API server audit webhook; it is not validated with stock Falco. Independently,
the API server audit policy records Secret requests at Metadata level.
Authorized reviewers can query the Loki audit stream for
`responseStatus.code` values `401` or `403` to find denied read attempts.
This audit evidence is available without the Falco plugin.

| Scenario | Preventive/detective control | Alert and evidence | Recipient | Manual response |
|---|---|---|---|---|
| Network scan from a payment Pod | Namespace default-deny policies; Falco unexpected-payment-egress rule; strict mesh authorization | Falco warning, CNI/network flow record, source Pod and destination | Platform Security on-call and payment service owner | Preserve the Pod identity and flow, remove its workload app label as described below, verify residual DNS/system flows, and inspect node/CNI evidence. |
| Production Secret read or attempted read | Developer/auditor RBAC excludes Secrets; API audit records Secret metadata; the Falco k8saudit rule detects denied `get`/`list` responses when its plugin and webhook are configured | Audit event with actor, verb, namespace, object metadata and response code; Loki query for `responseStatus.code` 401/403; Falco alert only when the k8saudit plugin is configured | Security on-call, identity owner, and CISO for confirmed access | Distinguish denied from successful access. Suspend the actor/credential, check Vault audit and workload identity, revoke leases, and rotate exposed credentials if access succeeded. |
| Suspected data exfiltration | Default-deny egress, explicit provider CIDRs, mesh `REGISTRY_ONLY`, and Falco/network telemetry | Falco critical/warning event, flow records, API audit, image and workload metadata | SEV-1 incident commander, CISO, privacy lead, Platform Operations, service owner | Stop new traffic, remove workload-specific network allows by removing the app label, preserve evidence, quarantine the digest, revoke Vault leases, and coordinate customer/regulatory assessment. |

## Contain

1. Assign an incident commander and record timestamps in UTC.
2. Preserve workload metadata, image digest, service account, namespace,
   relevant audit/Falco/network events, and active release/change information.
3. For a compromised workload, remove its `app.kubernetes.io/name` label from
   the **Pod**. NetworkPolicies are additive: a new deny policy cannot
   override an existing allow. Removing the label stops workload-specific
   allow policies from selecting that Pod, while the namespace-wide
   `podSelector: {}` default-deny policy continues to select it.
4. This label-removal action is a rapid reduction of allowed traffic, not a
   claim of complete isolation: namespace-wide DNS/system allow rules may
   still apply. Verify actual flows using the CNI's evidence. If stricter
   isolation is required, use the approved CNI/host isolation or move the
   workload to a quarantine namespace with no application allows.
5. Keep the Pod for forensics when safe. Prevent a controller from recreating
   a normally labelled replacement by suspending or scaling down the
   workload under incident-command approval.
6. Suspend the affected identity, revoke Vault leases, quarantine the image
   digest, and block provider credentials through their owning teams.
7. Do not assume NetworkPolicy enforcement without a compatible, healthy CNI.
   Escalate to node/network isolation if enforcement is uncertain.

Example label removal (use only after the incident commander confirms the
exact Pod and namespace):

```sh
kubectl label pod "$POD_NAME" app.kubernetes.io/name- \
  -n "$NAMESPACE"
```

The Pod no longer matches the Service selector either; expect it to stop
receiving normal application traffic. Record the command, actor, target, time,
and verification evidence.

## Eradicate

- Identify the initial access path and any persistence or lateral movement.
- Rebuild from reviewed source using approved dependencies and pinned base
  image digests.
- Scan the candidate, generate an SBOM/provenance, sign the exact digest, and
  require Kyverno verification before promotion.
- Rotate credentials, certificates, and signing identities that may have
  been exposed; revoke Vault leases and verify old credentials no longer work.
- Close the original access path with reviewed policy changes; do not widen
  allow rules to restore service quickly.

## Recover

Restore only from a reviewed signed image and verified backup in stages.
Re-establish workload identity, Vault lease renewal, network flows, mesh mTLS,
admission, audit, and Falco monitoring before reopening traffic. Validate
payment reconciliation and customer impact with the service owner.

## Evidence handling

- Preserve original event timestamps and source; export only to the approved
  restricted evidence store.
- Record who collected each item, when, from which system, and any transfer.
- Hash exported files and retain the hash with the incident record.
- Restrict access to investigators with a need to know; do not attach raw
  tokens, Secret bodies, PAN, or customer data to tickets.
- API audit records TokenReview metadata only to avoid retaining bearer JWTs.
  Treat all audit, Vault, Falco, and network records as sensitive operational
  data.

## Lessons learned

Within five business days of closure, record timeline, impact, root cause,
evidence retention, controls that worked or failed, owners, and due dates.
Update the risk register, runbooks, service dependency catalogue, and policy
tests. Track remediation to closure and review with the service owner and
Security.
