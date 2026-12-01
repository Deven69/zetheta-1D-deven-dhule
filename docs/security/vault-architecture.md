# Vault architecture

Vault is a three-node Raft cluster spread across failure domains. Client and
peer traffic uses TLS. A cloud KMS auto-unseal integration protects the
unseal workflow; KMS identities, key material, and recovery keys are managed
outside this repository and are never committed. Raft snapshots are encrypted,
stored outside the cluster, access-controlled, and periodically restore-tested.

Kubernetes workloads authenticate with namespace-bound service accounts.
Vault roles and policies are scoped to one domain/environment pair, with
one-hour tokens and database leases. The generated policies allow only that
pair's KV v2 path and dynamic database role. Payments and customer domains
receive encrypt/decrypt access to their own Transit key for PAN protection;
PAN is not written to logs or placed in Kubernetes Secret objects.

Vault audit devices send structured audit records to Loki in the monitoring
domain. Audit storage requires restricted access, retention controls, and
tamper-resistant backups. The Vault NetworkPolicy allows application pods to
reach the Vault API on TCP 8200 and Vault peers to use TCP 8201. CNI enforcement
is required. Egress to the private KMS endpoint and Loki must be constrained
to the provider's approved private endpoints; this repository does not invent
provider IP ranges or allow all-address egress.

The workload integration example is
[`payment-gateway-annotations.yaml`](../../k8s/vault/vault-agent-config/payment-gateway-annotations.yaml).
Vault Agent writes leased credentials to a memory-backed volume with
restrictive file permissions. Applications read the rendered file and must
reload it on rotation. The exact injector annotation and Kubernetes auth
configuration options must be checked against the installed Vault release.

## Rotation and recovery

- Rotate the domain-specific Transit key under an approved change and verify
  existing ciphertext remains decryptable according to the key-version
  retention policy.
- Revoke compromised database leases immediately and rotate the external
  database provisioning credential through its managed secret store.
- Revoke workload tokens by role or accessor during incident response.
- Take encrypted Raft snapshots and test restoration in an isolated recovery
  environment; never test restore by overwriting production state.

## Developer path: five steps to one

Secret delivery is one workload-side action: use the approved Vault Agent
annotation set and the domain/environment role in the deployment template.
The platform team provisions the role, namespace binding, policy, and dynamic
database role once. The injector authenticates the workload, renders the
short-lived lease to a memory-backed file, and refreshes it; the application
reads and reloads that file. Developers do not create Kubernetes Secrets,
copy credentials, or request production shell access.

The standalone Deployment example is
[`payment-gateway-annotations.yaml`](../../k8s/vault/vault-agent-config/payment-gateway-annotations.yaml).
Use it as a reference or overlay for the sample deployment; do not apply both
Deployment objects at once.
Other workloads use the same flow with their own role and
`database/creds/<domain>-<environment>` path.

### Local dev-mode examples only

The commands in
[`vault-k8s-auth.md`](../../k8s/vault/vault-agent-config/vault-k8s-auth.md)
and
[`dynamic-db-secrets.md`](../../k8s/vault/vault-agent-config/dynamic-db-secrets.md)
are disposable local development examples, not production runbooks. Production
requires HA storage, TLS, KMS auto-unseal, a dedicated reviewer identity,
private network endpoints, audit shipping, and tested backup/restore.

See the
[`secret delivery comparison`](../../k8s/vault/vault-agent-config/secret-delivery-options.md)
for the Injector, CSI provider, and External Secrets Operator trade-offs.
