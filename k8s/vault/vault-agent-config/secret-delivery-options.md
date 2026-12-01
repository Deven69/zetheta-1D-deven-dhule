# Workload secret delivery options

| Pattern | Delivery | Strengths | Trade-offs | FinServ decision |
|---|---|---|---|---|
| Vault Agent Injector | Renders leased values into a pod-local memory-backed volume | Short-lived leases, templating, and direct Vault audit trail | Injector/webhook and Vault availability are runtime dependencies | Selected for application workloads |
| Secrets Store CSI Driver with Vault provider | Mounts provider values through a CSI volume | Avoids an application-facing Kubernetes Secret by default | Rotation and provider support need operational testing; app must reload files | Consider for workloads that already consume mounted files |
| External Secrets Operator | Synchronizes remote values into Kubernetes Secret objects | Familiar Kubernetes consumption and broad provider support | Secret values are persisted in the Kubernetes API and require etcd encryption/RBAC controls | Not selected for payment credentials |

No option removes the need to scope workload identity, restrict network paths,
rotate credentials, and audit reads. Avoid syncing Vault values into
Kubernetes Secrets unless a documented application constraint requires it.
