# Service mesh evaluation

| Area | Istio | Linkerd |
|---|---|---|
| Workload identity and mTLS | Mesh-wide strict mTLS and explicit authorization policies | Automatic mTLS with a simpler policy model |
| Traffic control | VirtualService canary weights, destination subsets, and outlier detection | Core routing is simpler; advanced traffic shaping needs additional components |
| Egress control | `REGISTRY_ONLY` with explicit ServiceEntry resources | Requires additional egress controls for comparable destination allowlisting |
| Operations | More control-plane components and configuration surface | Smaller operational footprint |
| Resource use | Sidecar and control-plane overhead must be budgeted | Generally lower overhead, subject to workload and version testing |

FinServ selects **Istio** because the payment path needs strict workload
identity, caller authorization, progressive 90/10 canary routing, and
outlier-based endpoint ejection. These controls are configured in
[`mesh-config.yaml`](../../k8s/service-mesh/mesh-config.yaml) and
[`traffic-policies/`](../../k8s/service-mesh/traffic-policies/).

Istio CNI is enabled so the CNI plugin handles traffic redirection rather than
requiring the init container to add network rules. The 12 application
namespaces use `istio-injection: enabled`. Validate CNI compatibility, node
permissions, and upgrade sequencing with the chosen Kubernetes CNI before
installation. Strict mTLS is mesh-wide in `istio-system`; verify injector
coverage and certificate readiness before routing production traffic.

The default sidecar budget is 100m CPU and 128Mi memory requested, with 250m
CPU and 256Mi limits. Production quotas already include this per-pod overhead.
Load tests should measure proxy use during payment peaks and confirm quota
headroom before increasing canary concurrency. `REGISTRY_ONLY` also requires a
ServiceEntry for each approved external host and matching NetworkPolicy egress.
The sample stable and canary Deployments use an illustrative digest; promotion
must set the canary to the separately built, scanned, and signed candidate
digest before shifting traffic.

The ServiceEntry host and provider CIDRs in this design are illustrative
FinServ endpoints. Replace them with approved provider DNS names and
NetworkPolicy CIDRs before connecting a live cluster.
