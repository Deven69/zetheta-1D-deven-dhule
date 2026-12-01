path "secret/data/prod/risk/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/prod/risk/*" {
  capabilities = ["list"]
}

path "database/creds/risk-prod" {
  capabilities = ["read"]
}
