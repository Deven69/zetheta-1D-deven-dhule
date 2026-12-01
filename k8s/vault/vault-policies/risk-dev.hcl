path "secret/data/dev/risk/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/dev/risk/*" {
  capabilities = ["list"]
}

path "database/creds/risk-dev" {
  capabilities = ["read"]
}
