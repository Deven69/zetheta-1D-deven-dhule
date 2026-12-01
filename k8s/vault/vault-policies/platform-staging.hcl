path "secret/data/staging/platform/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/staging/platform/*" {
  capabilities = ["list"]
}

path "database/creds/platform-staging" {
  capabilities = ["read"]
}
