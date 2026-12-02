# Developer onboarding

This guide is for developers who are new to Kubernetes. The commands use Bash
syntax. Ask the platform team for the equivalent shell instructions if you use
PowerShell.

## Before you start

You need:

- FinServ SSO access and the approved environment group.
- `kubectl` configured for the environment you are authorized to use.
- Helm 3 and access to the approved image registry.
- A reviewed service change and a built, scanned image.
- For a first deploy, the service's namespace, Vault role, and Vault path must
  already be provisioned by Platform Security.

Check which cluster/context you are targeting before making changes:

```sh
kubectl config current-context
kubectl auth can-i get pods -n payments-dev
helm version --short
```

Do not use a production context for learning or experimentation.

## First development deploy in about 30 minutes

1. **Minutes 0–5:** Sign in through SSO, confirm the development context, and
   check the service has an approved dev image available in the registry.
2. **Minutes 5–10:** Review `helm/values-dev.yaml`. Confirm the namespace is
   `payments-dev`, the service domain is payments, and no credentials are in
   the file.
3. **Minutes 10–15:** Deploy the reviewed chart:

   ```sh
   helm upgrade --install payment-gateway ./helm \
     --namespace payments-dev --create-namespace \
     -f ./helm/values-dev.yaml --wait --timeout 5m
   ```

4. **Minutes 15–25:** Check the release and rollout:

   ```sh
   helm status payment-gateway -n payments-dev
   kubectl rollout status deployment/payment-gateway -n payments-dev --timeout=5m
   kubectl get deployment,service,pods -n payments-dev
   ```

5. **Minutes 25–30:** Read the logs and confirm the readiness endpoint and
   Vault Agent injection are healthy.

Expected result: Helm reports `STATUS: deployed`; the Deployment is available;
the Service exists; its Pods become Ready; and the application logs show normal
startup without printing credentials. The example registry is a design
endpoint: this workflow only succeeds after the platform team provisions an
accessible registry image, image-pull identity, Vault role, and cluster
integrations.

## Logs and safe debugging

The Developer persona can read Pod logs without Secret access. Use:

```sh
kubectl get pods -n payments-dev
kubectl logs -n payments-dev deployment/payment-gateway \
  --all-containers --since=15m
kubectl get events -n payments-dev --sort-by=.lastTimestamp
kubectl describe deployment payment-gateway -n payments-dev
```

Use events, probes, logs, policy reports, Service endpoints, and mesh telemetry
before asking for help. Production developers do not have `exec` or Secret
access. Do not ask for a temporary production shell as a routine debugging
shortcut.

## Configuration and secrets

Change non-secret environment configuration in the service's reviewed Helm
values. Do not put credentials, tokens, private keys, or real provider
endpoints in Git.

### B3.2 developer-revolt resolution

Developers do not need to author Kubernetes templates: Platform maintains the
shared chart and provides the environment values file plus the deploy command
above. The Developer RBAC role can read logs without granting production
`exec` or Secret access. For credentials, the single developer action is to
deploy with the already-provisioned Vault role/path; the injector performs
authentication, file rendering, and renewal. This replaces multi-manual-step
secret setup with one supported workload flow.

Secrets are one workflow step for the developer: deploy with the platform
approved Vault role and path configured. The chart adds the Vault Agent
annotations; the injector authenticates the workload's namespace-bound
service account, reads the scoped path, and renders a short-lived value into a
pod-local volume. The application reads that file and reloads it when the
lease renews. Never create a Kubernetes Secret or paste the value into a
manifest, command, ticket, or local file.

If the role or path is missing, stop and request provisioning from
Platform Security; do not broaden another service's policy.

## Promote from dev to staging to prod

1. Scan and sign the built artifact; record its immutable digest.
2. Deploy and test in dev. Dev permits the `latest` tag only for iteration.
3. Update staging values to the tested digest and promote the same digest.
4. Complete staging checks, change review, and release approval.
5. Set the approved digest in production values and deploy through the
   authorized release workflow.

Do not rebuild between environments. Staging and production require a
SHA-256-pinned digest; production admission verifies the approved signature.
The deployment uses a rolling update with one surge Pod, zone spreading,
readiness/liveness probes, Restricted security settings, resource limits, and
a read-only root filesystem.

## Why these rules exist

| Rule | Reason |
|---|---|
| One namespace per domain and environment | Keeps ownership, quota, and access review clear. |
| Default-deny network policy | A new workload does not gain broad network access by default. |
| No production exec for developers | Debug with logs and telemetry without interactive access to payment data. |
| No Kubernetes Secret reads for developers | Vault leases and audit controls keep credential access scoped. |
| Same signed digest across environments | Staging evidence applies to the exact artifact promoted to production. |
| No weakening a denied policy | Denials are expected guardrails; request a reviewed rule change if a dependency is legitimate. |

## Common denied errors

| Message or symptom | What it means | What to do |
|---|---|---|
| `forbidden: pods/log` | The current SSO group lacks log permission in this namespace. | Verify context and group; request the documented Developer role. |
| `forbidden: pods/exec` | Production exec is intentionally not granted. | Use logs/events and escalate to the on-call operator. |
| `forbidden: secrets` | Secret reads are restricted to the approved administrator workflow. | Use Vault Agent delivery; never request a copied value. |
| `failed calling webhook` | Admission controller is unavailable or rejected the request. | Save the error and release digest; contact Platform Security. |
| `image must be pinned by digest` | Staging/prod requires an immutable image reference. | Use the tested SHA-256 digest. |
| `image signature verification failed` | The digest is unsigned or signed by an untrusted key. | Ask the release owner to verify the CI signing job; do not bypass admission. |
| `exceeded quota` | Namespace CPU, memory, or Pod quota is exhausted. | Check current quota usage and request a capacity review. |
| Pod remains `Pending` | Quota, node capacity, affinity, or image pull may be blocking scheduling. | Check events and ask Platform Operations; do not remove scheduling constraints. |
| `NetworkPolicy` timeout | The flow may not be in the approved service graph. | Provide source, destination, port, namespace, and business reason for review. |
| Vault Agent cannot authenticate | The service account, namespace, role, or Vault trust may not match. | Send the workload and error details to Platform Security; never share a token. |

## Getting help

Include the environment, namespace, workload, image digest, timestamp, exact
error, and relevant log/event excerpt. Redact customer data and credentials.
Route access issues to Identity and Platform Security, failed deployments to
Platform Operations, and suspected exposure to the Security on-call process.
