# Network flow and policy operation

## What is allowed

Application namespaces start with deny-all ingress and egress. Separate
policies allow only the flows listed in
[`network-policy-rationale.md`](network-policy-rationale.md) and generated from
[`services.yaml`](../architecture/services.yaml).

| Flow | Port | Purpose |
|---|---:|---|
| Application namespace to CoreDNS | UDP/TCP 53 | Resolve cluster and approved external names |
| Declared service caller to callee | TCP 8443 | FinServ application traffic with strict mTLS |
| Service workload to Vault | TCP 8200 | Obtain short-lived workload credentials |
| Mesh proxy to Istio control plane | TCP 15012 | Receive mesh configuration |
| Prometheus in `monitoring` to each service | TCP 9102 | Scrape application metrics |
| `ingress-controller` to `api-gateway` | TCP 8443 | Admit application requests through the API entry point |
| Listed provider or SIEM CIDR | Service-specific TCP port | External integrations recorded in the catalogue |

External ranges `203.0.113.0/24`, `192.0.2.0/24`, and `198.51.100.0/24` are
RFC 5737 documentation ranges. They are examples only, not routable FinServ
provider or SIEM addresses.

The policy generator places `namespaceSelector` and `podSelector` together in
each `from` or `to` list entry. Kubernetes therefore requires both the
namespace and workload labels to match. It does not create an all-address
egress rule. The cloud metadata address `169.254.169.254` has no allow rule and
remains blocked by default-deny, assuming a NetworkPolicy-capable CNI is
enforcing the policies.

## Request path

The Mermaid source is
[`network-flow-diagram.mmd`](network-flow-diagram.mmd). Export it to PNG with
Mermaid CLI when available.

## Illustrative connectivity checks

These are example commands only. They were not run against a live cluster;
substitute an authorized diagnostic pod and confirm the named Services exist
before testing. Do not grant production users `exec` just to run these checks.

```sh
# Illustrative: DNS and a declared internal dependency should resolve/reach.
kubectl exec -n payments-prod deploy/payment-gateway -- \
  nslookup transaction-processor.payments-prod.svc.cluster.local

# Illustrative: direct access to cloud metadata should time out or be denied.
kubectl exec -n payments-prod deploy/payment-gateway -- \
  wget -T 2 -qO- http://169.254.169.254/

# Illustrative: inspect which policies select a production workload.
kubectl get networkpolicy -n payments-prod -o wide
```

## Source files

- [`services.yaml`](../architecture/services.yaml) defines service edges and
  their reasons.
- [`generate-netpol.py`](../../scripts/generate-netpol.py) builds policies
  and this rationale table.
- [`default-deny/`](../../k8s/network-policies/default-deny/) holds the
  per-environment default-deny and DNS bundles.
- [`allow-rules/`](../../k8s/network-policies/allow-rules/) holds the
  per-service policies.
