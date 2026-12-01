path "secret/data/staging/risk/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/staging/risk/*" {
  capabilities = ["list"]
}

path "database/creds/risk-staging" {
  capabilities = ["read"]
}
