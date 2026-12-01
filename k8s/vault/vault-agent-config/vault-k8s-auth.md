# Kubernetes authentication

Vault uses the Kubernetes auth method. Each domain/environment gets one
role bound to the workload service accounts in exactly one namespace and one
generated policy. The role TTL is one hour. Workloads receive short-lived Vault
tokens; no Kubernetes Secret or static Vault token is created for the app.

| Namespace | Role and policy | Bound service accounts |
|---|---|---|
| `payments-dev` | `payments-dev` | `payment-gateway`, `transaction-processor`, `settlement-engine`, `refund-service`, `recurring-payments-scheduler` |
| `payments-staging` | `payments-staging` | `payment-gateway`, `transaction-processor`, `settlement-engine`, `refund-service`, `recurring-payments-scheduler` |
| `payments-prod` | `payments-prod` | `payment-gateway`, `transaction-processor`, `settlement-engine`, `refund-service`, `recurring-payments-scheduler` |
| `risk-dev` | `risk-dev` | `fraud-detection-engine`, `aml-screening-service`, `risk-scoring-engine`, `compliance-reporting-service`, `audit-log-aggregator` |
| `risk-staging` | `risk-staging` | `fraud-detection-engine`, `aml-screening-service`, `risk-scoring-engine`, `compliance-reporting-service`, `audit-log-aggregator` |
| `risk-prod` | `risk-prod` | `fraud-detection-engine`, `aml-screening-service`, `risk-scoring-engine`, `compliance-reporting-service`, `audit-log-aggregator` |
| `customer-dev` | `customer-dev` | `user-management-service`, `kyc-verification-service`, `notification-service`, `customer-support-ticketing`, `preference-manager` |
| `customer-staging` | `customer-staging` | `user-management-service`, `kyc-verification-service`, `notification-service`, `customer-support-ticketing`, `preference-manager` |
| `customer-prod` | `customer-prod` | `user-management-service`, `kyc-verification-service`, `notification-service`, `customer-support-ticketing`, `preference-manager` |
| `platform-dev` | `platform-dev` | `api-gateway`, `service-registry`, `configuration-service`, `health-monitor`, `report-generator` |
| `platform-staging` | `platform-staging` | `api-gateway`, `service-registry`, `configuration-service`, `health-monitor`, `report-generator` |
| `platform-prod` | `platform-prod` | `api-gateway`, `service-registry`, `configuration-service`, `health-monitor`, `report-generator` |

`scripts/gen-vault-policies.py` creates the policy files referenced by these
roles. The service-account names must exist in the workload namespace before
the role is enabled. Keep application access within its domain; do not bind a
role to `default`.

## Falcosidekick alert delivery

The `security-tools-alerts` role is separate from application-domain roles. It
binds only the `falcosidekick` service account in `security-tools` to the
`security-tools-alerts` policy, which can read only the Slack webhook path
needed by Falcosidekick. The webhook path is rendered into a read-only file by
the annotations in `falco-values.yaml`; no webhook URL is stored in Helm
values. Alertmanager's Slack and PagerDuty file paths are also runtime mounts
and must be provisioned by its deployment chart from Vault.

## Local dev-mode example only

These commands illustrate the workflow against a disposable local Kubernetes
cluster and a Vault dev server. They are not production bootstrap commands.
Production uses a dedicated Kubernetes auth reviewer identity, TLS, a
production Vault storage backend, and externally managed unseal keys.

```sh
vault auth enable kubernetes
vault write auth/kubernetes/config kubernetes_host="https://kubernetes.default.svc"
vault write auth/kubernetes/role/payments-prod \
  bound_service_account_names="payment-gateway,transaction-processor,settlement-engine,refund-service,recurring-payments-scheduler" \
  bound_service_account_namespaces="payments-prod" \
  token_policies="payments-prod" \
  token_ttl="1h" \
  token_max_ttl="1h"
```

Create the other 11 roles by substituting the matching namespace, account list,
and policy from the table. Use Vault's Kubernetes auth configuration options
for the deployed Vault version; reviewer JWT handling differs between
Kubernetes releases.
