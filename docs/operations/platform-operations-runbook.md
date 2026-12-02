# Platform operations runbook

These are design-time procedures. Run commands only with the approved role,
context, change record, and maintenance window. Commands labelled **local
example** are not production procedures. Never commit credentials or private
keys.

## Scaling test B3.4

Run the burst test in staging first, with an approved load profile and a
representative signed image. Notify Platform Operations, the payment service
owner, and Security before the test. Confirm the namespace quota, node pool,
HPA, metrics API, Vault health, and alert routing are healthy.

```sh
kubectl config current-context
kubectl get hpa -n payments-staging
kubectl get resourcequota -n payments-staging
kubectl get nodes -L finserv.io/pool,topology.kubernetes.io/zone
kubectl top pods -n payments-staging
kubectl get pods -n payments-staging -w
```

Use only the approved load generator and workload path; do not create an
unreviewed internet-facing test endpoint. Record the start/end times, request
rate, error rate, p95 latency, desired/current/ready replicas, Pending duration,
quota use, node additions, and proxy resource use. Compare against
[`scale-and-retention.md`](scale-and-retention.md). Stop the load if payment
errors or latency exceed the approved safety threshold. The 20-to-96 estimate
is a planning calculation, not measured evidence.

## Quota and HPA operations

```sh
kubectl get resourcequota -n payments-prod
kubectl describe resourcequota payments-prod-quota -n payments-prod
kubectl get hpa -n payments-prod
kubectl describe hpa payment-gateway -n payments-prod
kubectl get pdb -n payments-prod
kubectl top pods -n payments-prod
```

If quota exceeds 85% or an HPA remains at its maximum for five minutes, inspect
CPU/memory requests, Pending Pods, node-pool headroom, rollout surge, and
sidecar use. Scale only through a reviewed change that maintains the aggregate
96-Pod HPA cap and stays below the 140-Pod namespace quota. Verify the
recurring-payments-scheduler remains fixed at one replica.

## Encrypted etcd snapshot

Coordinate with the control-plane owner. The example assumes an authorized
control-plane session and protected certificate files outside Git. Set
`ETCDCTL_API`, endpoints, and certificate paths from the cluster's approved
configuration; write the snapshot to encrypted storage with restricted access.

```sh
export ETCDCTL_API=3
export ETCDCTL_ENDPOINTS="https://127.0.0.1:2379"
export ETCDCTL_CACERT="/etc/kubernetes/pki/etcd/ca.crt"
export ETCDCTL_CERT="/etc/kubernetes/pki/etcd/healthcheck-client.crt"
export ETCDCTL_KEY="/etc/kubernetes/pki/etcd/healthcheck-client.key"
SNAPSHOT_PATH="/secure-backup/finserv-etcd-$(date -u +%Y%m%dT%H%M%SZ).db"
etcdctl snapshot save "$SNAPSHOT_PATH"
etcdutl snapshot status "$SNAPSHOT_PATH" --write-out=table
```

Confirm encryption-at-rest and immutable off-cluster copy, record snapshot
metadata and hash, and test restore quarterly in an isolated recovery
environment. Never restore over a running production data directory. Restore
requires the matching etcd/Kubernetes version, a controlled API-server
maintenance window, and a separate recovery checklist:

```sh
etcdutl snapshot restore "$SNAPSHOT_PATH" \
  --data-dir="/var/lib/etcd-restored" \
  --name="recovery-member-1" \
  --initial-cluster="recovery-member-1=https://127.0.0.1:2380" \
  --initial-advertise-peer-urls="https://127.0.0.1:2380"
```

This command creates a new data directory; it is not a complete production
restore recipe. Validate member names, peer URLs, certificates, encryption
configuration, and cluster topology with the control-plane owner before use.

## Velero recovery

The Velero storage location, plugin, credentials, encryption, and schedules
must be provisioned outside this repository. Backups supplement etcd snapshots;
they do not replace them.

```sh
velero backup create finserv-payments-prod \
  --include-namespaces payments-prod --wait
velero backup describe finserv-payments-prod --details
velero backup logs finserv-payments-prod
```

Test a restore into an isolated recovery cluster with non-production
credentials and a reviewed namespace mapping. Verify policy, Vault identity,
service endpoints, and data reconciliation before considering production
recovery. Never restore over production during a drill.

```sh
velero restore create finserv-payments-prod-dr \
  --from-backup finserv-payments-prod \
  --namespace-mappings payments-prod:payments-prod-dr --wait
velero restore describe finserv-payments-prod-dr --details
velero restore logs finserv-payments-prod-dr
```

Confirm the target namespace and restore scope are correct for the Velero
version and plugins deployed in the recovery cluster.

## Certificate rotation

- **Vault server/peer certificates:** stage the new chain and trust bundle,
  verify the Vault Raft quorum, rotate one node at a time, and confirm health
  and audit shipping after each node. Keep the prior CA trusted during the
  overlap window.
- **Istio workload certificates:** use the mesh-managed workload identity and
  verify injector coverage, proxy synchronization, and certificate expiry.
  Do not disable mesh-wide STRICT mTLS as a shortcut.
- **Provider and webhook certificates:** update the approved external trust
  bundle and validate it in staging before production.

Capture owner approval, expiry, serial/issuer metadata, validation results,
and rollback criteria. Private keys remain in the managed secret/KMS system,
never in Git or a ticket.

## Node maintenance with PDBs

Check capacity and disruption budgets before maintenance:

```sh
NODE="approved-node-name"
kubectl get pdb -A
kubectl get pods -A --field-selector spec.nodeName="$NODE"
kubectl cordon "$NODE"
kubectl drain "$NODE" --ignore-daemonsets --delete-emptydir-data \
  --timeout=15m
```

`--delete-emptydir-data` discards ephemeral `/tmp` data; confirm the affected
service can safely restart. If drain is blocked by a PDB, restore healthy
replicas or reschedule the maintenance; do not force-delete Pods or remove
the PDB without Security and service-owner approval. After maintenance:

```sh
kubectl uncordon "$NODE"
kubectl get nodes "$NODE"
kubectl get pods -A -o wide
```

Confirm workloads are Ready, zone balance is restored, and alerts are clear.

## Cluster and controller upgrades

1. Review Kubernetes, CNI, Istio CNI, Kyverno, Falco, Vault, and CRD
   compatibility with the chosen release notes.
2. Validate manifests and rendered Helm charts offline; test in dev, then
   staging.
3. Back up encrypted etcd and critical policy/configuration state.
4. Upgrade one control-plane/worker failure domain at a time, respecting
   PDBs, node-pool capacity, and compatibility requirements.
5. Recheck NetworkPolicy enforcement, DNS, mesh mTLS, Kyverno admission,
   audit delivery, Falco alerts, Vault auth, HPA metrics, and application RED
   signals before continuing.
6. Record exact versions, approvals, health checks, and rollback decisions.

## Disaster-recovery drill template

| Field | Record |
|---|---|
| Drill date, environment, and change record | |
| Incident commander and service owners | |
| Approved scenario and recovery scope | |
| Snapshot ID, integrity check, and restore point | |
| Target recovery cluster and namespace mapping | |
| KMS/Vault identity and certificate readiness | |
| Start/end time, RPO, RTO, and data reconciliation | |
| Network, admission, audit, and alert verification | |
| Gaps, evidence links, owner, and due date | |

The drill must use an isolated recovery environment. Do not write real
customer data to an unapproved test system.

## Incident containment

1. Confirm the alert, assign an incident commander, and preserve the Pod spec,
   image digest, API audit, Falco, and network evidence.
2. For network isolation, remove the `app.kubernetes.io/name` label from the
   affected Pod. Allowed NetworkPolicies are additive, so adding a deny policy
   does not override an existing allow. Removing the label makes the Pod stop
   matching workload-specific allow policies while the namespace's
   `podSelector: {}` default-deny policy continues to select it.
3. Keep the Pod for forensics when safe. Prevent its controller from creating
   an immediately re-labelled replacement by suspending the workload or
   scaling it down under incident-command approval.
4. Verify isolation using approved telemetry; NetworkPolicy enforcement
   requires a compatible, functioning CNI.
5. Revoke Vault leases, quarantine the image digest, and rotate exposed
   credentials. Restore only from reviewed, signed artifacts after approval.

See the
[`incident response playbook`](../security/incident-response-playbook.md)
for severity, escalation, and evidence handling.
