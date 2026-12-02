# PCI DSS v4.0 review checklist

Use this as a release-review aid, not a compliance attestation. Record the
reviewer, review date, environment/CDE scope, evidence reference, exception
owner, and remediation due date for each applicable item. A checked design
item does not by itself prove a live control is effective.

## Requirement 1 — Network security controls

- [ ] Confirm CDE boundaries and approved data flows.
- [ ] Verify default-deny and allow rules against the service catalogue.
- [ ] Test policy enforcement and provider/firewall boundaries on the selected CNI.

## Requirement 2 — Secure configurations

- [ ] Review supported Kubernetes, node, container, and controller baselines.
- [ ] Verify production PSS, workload security context, and admission policies.
- [ ] Record deviations, owners, and periodic configuration-review evidence.

## Requirement 3 — Protect stored account data

- [ ] Confirm PAN minimization, tokenization, storage locations, and retention.
- [ ] Verify encryption, KMS/HSM ownership, key access, and rotation.
- [ ] Confirm application code does not log or persist PAN in unauthorized paths.

## Requirement 4 — Protect data in transit

- [ ] Verify TLS/mTLS versions, trust chains, and certificate expiry.
- [ ] Test service, Vault, registry, and external-provider connections.
- [ ] Review approved weak-protocol exceptions, if any.

## Requirement 5 — Protect systems from malicious software

- [ ] Review endpoint/runtime protection coverage and alert routing.
- [ ] Attach current image vulnerability scans and remediation evidence.
- [ ] Verify signed image admission with the production trust key.

## Requirement 6 — Develop and maintain secure systems

- [ ] Review code, dependencies, pipeline permissions, and release approvals.
- [ ] Attach patch and secure-development evidence.
- [ ] Verify the production digest matches the tested and signed artifact.

## Requirement 7 — Restrict access by business need

- [ ] Review role grants, SSO group membership, and namespace/environment scope.
- [ ] Confirm Developers and Auditors cannot read production Secrets.
- [ ] Record least-privilege review and approved exceptions.

## Requirement 8 — Identify users and authenticate access

- [ ] Verify individual identities, MFA, service-account ownership, and expiry.
- [ ] Test joiner/mover/leaver and emergency-access procedures.
- [ ] Review authentication, Vault lease, and privileged-access logs.

## Requirement 9 — Restrict physical access

- [ ] Obtain provider facility/security attestations for in-scope systems.
- [ ] Review host, console, backup-media, and administrative access records.
- [ ] Confirm provider/customer shared responsibilities and CDE scope.

## Requirement 10 — Log and monitor access

- [ ] Verify audit coverage, timestamps, access restrictions, and alert routing.
- [ ] Confirm 12-month retention and three months of immediately queryable logs.
- [ ] Review alert response, log integrity, and evidence export procedure.

## Requirement 11 — Test security regularly

- [ ] Attach current vulnerability scans and penetration-test results.
- [ ] Verify network policies, admission controls, backups, and recovery drills.
- [ ] Record remediation, retest results, and any approved risk acceptance.

## Requirement 12 — Support information security with policies and programs

- [ ] Review the incident plan, real escalation contacts, and response coverage.
- [ ] Confirm policy training, risk ownership, third-party oversight, and review.
- [ ] Exercise the plan and track lessons learned to closure.

## Sign-off

- [ ] Map every applicable requirement to dated evidence in the
  [Audit evidence package](audit-evidence-package.md).
- [ ] Record open gaps and do not mark a live control complete without evidence.
- [ ] Obtain sign-off from the control owner, Security, and the responsible
  assessor.
