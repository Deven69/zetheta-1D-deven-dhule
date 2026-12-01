# Dynamic database credentials

The database secrets engine issues a unique account for each
`<domain>-<environment>` role. Each generated credential has a one-hour lease
and a maximum lifetime of 24 hours. Database privileges are limited to that
domain/environment's schema and required operations; the provisioning account
is held outside the repository and is never used by an application.

Configure the PostgreSQL secrets engine with TLS certificate verification,
then create a database role for each of the 12 names in the table below. The
password statements shown are illustrative; confirm PostgreSQL syntax and
grants against the selected database version and schema.

| Domain | Dynamic role names |
|---|---|
| Payments | `payments-dev`, `payments-staging`, `payments-prod` |
| Risk | `risk-dev`, `risk-staging`, `risk-prod` |
| Customer | `customer-dev`, `customer-staging`, `customer-prod` |
| Platform | `platform-dev`, `platform-staging`, `platform-prod` |

## Local dev-mode example only

The following illustrates an isolated local test. `VAULT_DB_ADMIN_USER` and
`VAULT_DB_ADMIN_PASSWORD` must be provided in the local shell and must never
be copied into Git, command transcripts, or production runbooks.

```sh
vault secrets enable database
vault write database/config/finserv-postgres \
  plugin_name=postgresql-database-plugin \
  allowed_roles="payments-prod" \
  connection_url="postgresql://{{username}}:{{password}}@postgres.vault.svc:5432/finserv?sslmode=verify-full" \
  username="$VAULT_DB_ADMIN_USER" \
  password="$VAULT_DB_ADMIN_PASSWORD"
vault write database/roles/payments-prod \
  db_name=finserv-postgres \
  default_ttl="1h" \
  max_ttl="24h" \
  creation_statements="CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}'; GRANT CONNECT ON DATABASE finserv TO \"{{name}}\";"
vault read database/creds/payments-prod
```

Repeat with domain-specific least-privilege SQL for the other 11 roles. Rotate
the database provisioning credential outside this workflow, revoke an exposed
lease immediately, and verify that the generated account can access only its
assigned schema.
