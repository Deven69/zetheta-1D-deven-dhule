# RBAC matrix

The generated roles are the authority for access. Namespaced roles and their
bindings are in `k8s/rbac/roles/` and `k8s/rbac/rolebindings/`; cluster-scoped
personas are in `k8s/rbac/clusterroles/platform-personas.yaml` and
`k8s/rbac/clusterrolebindings/platform-personas.yaml`. The test matrix in
[`rbac-test-results.md`](rbac-test-results.md) is labelled **derived from
manifests** unless regenerated against a real cluster.

## Granted access

| Persona | Scope and group/identity | Granted actions |
|---|---|---|
| Platform Admin | Cluster; `finserv:platform-admins` | Namespace lifecycle; node and storage-class reads; NetworkPolicy management; quota/limit and workload-controller reads. It has no application pod or Secret access. |
| Namespace Admin | One domain namespace; `finserv:<domain>-admins`, except platform uses `finserv:platform-namespace-admins` | Workload-controller, service, config-map and job lifecycle; pod, event, endpoint and log reads; Secret `get/list/watch`. No Role, RoleBinding, NetworkPolicy or pod creation permissions. |
| Developer | One domain namespace; `finserv:<domain>-developers` | Read pods, services, events, Deployments, ReplicaSets and HPAs; read pod logs. `pods/exec` create is separately bound only in dev and staging. |
| CI/CD | Same environment; `ci-deployer` ServiceAccount in `platform-<env>` | Create/update/patch Deployments, Services, ConfigMaps, HPAs and PDBs in each namespace for that environment. No delete permission. |
| Security Auditor | Cluster; `finserv:security-auditors` | Read-only inventory of workloads, network policy, RBAC and tenancy controls. |
| Monitoring | Cluster; `prometheus` ServiceAccount in `monitoring` | Read discovery and metrics for nodes and workloads, plus non-resource `/metrics`. No ConfigMap or Secret access. |

Full `cluster-admin` is not a routine persona. Use it only through an approved,
time-limited break-glass procedure with recorded change or incident approval.
The Platform Admin ClusterRole is deliberately narrower and has no wildcard
rules.

## Expected results and why denials are intentional

| Persona / scope | Check | Result | Reason when denied |
|---|---|---|---|
| Platform Admin / cluster | get pods | No | This operational role manages cluster boundaries, nodes and policy, not application workload inspection. |
| Platform Admin / cluster | get pods/log | No | Application logs are not part of the cluster-boundary role. |
| Platform Admin / cluster | create pods/exec | No | Interactive access is not needed for platform resource management. |
| Platform Admin / cluster | get secrets | No | Secret values remain available only to namespace administrators under this design. |
| Platform Admin / cluster | create secrets | No | Secret creation is excluded from the platform role; applications use Vault. |
| Platform Admin / cluster | create deployments | No | Deployment changes are owned by the namespace team or CI identity. |
| Platform Admin / cluster | delete deployments | No | Platform Admin does not control application lifecycle. |
| Platform Admin / cluster | get networkpolicies | Yes | Network policy review and administration are part of its platform scope. |
| Platform Admin / cluster | create rolebindings | No | Delegating identity access is kept outside the routine platform role. |
| Namespace Admin / namespace | get pods, get pods/log | Yes | Required for namespace workload operations and diagnostics. |
| Namespace Admin / namespace | create pods/exec | No | The Role does not include `pods/exec`; deployments remain the supported change path. |
| Namespace Admin / namespace | get secrets | Yes | This is the only persona granted Secret reads, and only in its own namespace. |
| Namespace Admin / namespace | create secrets | No | The grant is read-only; secret values and rotation are handled through Vault. |
| Namespace Admin / namespace | create deployments, delete deployments | Yes | Namespace Admin owns workload lifecycle in its namespace. |
| Namespace Admin / namespace | get networkpolicies | No | NetworkPolicy is a platform security boundary, not namespace-admin-editable configuration. |
| Namespace Admin / namespace | create rolebindings | No | Namespace Admin cannot change RBAC or grant access to other identities. |
| Developer / dev or staging | get pods, get pods/log | Yes | Developers can inspect workload state and logs. |
| Developer / dev or staging | create pods/exec | Yes | A separate developer-exec Role permits interactive debugging only outside production. |
| Developer / dev or staging | get secrets, create secrets | No | Developers do not handle Kubernetes Secret values; services use Vault injection. |
| Developer / dev or staging | create deployments, delete deployments | No | Deployment changes go through the CI/CD identity and reviewed Helm release. |
| Developer / dev or staging | get networkpolicies | No | Policy administration is reserved for the platform security team. |
| Developer / dev or staging | create rolebindings | No | Developers cannot grant themselves or others Kubernetes permissions. |
| Developer / prod | create pods/exec | No | Production has no developer exec binding. |
| CI/CD / same environment | create deployments | Yes | The CI Role permits approved deployment changes only within the bound namespace/environment. |
| CI/CD / same environment | get pods, get pods/log | No | The delivery identity deploys resources; it is not a runtime diagnostic identity. |
| CI/CD / same environment | create pods/exec | No | CI must not open interactive workload sessions. |
| CI/CD / same environment | get secrets, create secrets | No | Pipelines receive no Kubernetes Secret permissions; runtime credentials come from Vault. |
| CI/CD / same environment | delete deployments | No | The CI Role has no delete verb, reducing destructive rollout risk. |
| CI/CD / same environment | get networkpolicies | No | Policy review and changes remain a security/platform responsibility. |
| CI/CD / same environment | create rolebindings | No | CI cannot modify access controls or escalate its privileges. |
| Security Auditor / cluster | get pods, get pods/log, get networkpolicies | Yes | Read-only evidence review is required for audit and control verification. |
| Security Auditor / cluster | create pods/exec | No | The auditor role is read-only and cannot interact with workloads. |
| Security Auditor / cluster | get secrets, create secrets | No | Audit evidence uses metadata and policy configuration, not Secret values. |
| Security Auditor / cluster | create deployments, delete deployments | No | The auditor cannot alter production workloads. |
| Security Auditor / cluster | create rolebindings | No | The auditor cannot alter the access model being reviewed. |
| Monitoring / cluster | get pods | Yes | Pod discovery is required to collect service health and metrics. |
| Monitoring / cluster | get pods/log | No | Log reading is not required for metrics collection; logs use the configured telemetry path. |
| Monitoring / cluster | create pods/exec | No | Monitoring is a read-only identity and never opens interactive sessions. |
| Monitoring / cluster | get secrets, create secrets | No | Monitoring has no application credential requirement. |
| Monitoring / cluster | create deployments, delete deployments | No | Monitoring observes workloads but does not deploy or remove them. |
| Monitoring / cluster | get networkpolicies | No | Network policy inspection is not needed for metrics scraping. |
| Monitoring / cluster | create rolebindings | No | Monitoring cannot alter access controls. |

The checks are generated by
[`generate-rbac-matrix.sh`](../../scripts/generate-rbac-matrix.sh). Run
`bash scripts/generate-rbac-matrix.sh --derive` to calculate results from the
checked-in YAML, or run the script without `--derive` from an authorized
cluster context to execute live `kubectl auth can-i` checks. A derived result
is not evidence of a live cluster authorization test.
