path "secret/data/dev/platform/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/dev/platform/*" {
  capabilities = ["list"]
}

path "database/creds/platform-dev" {
  capabilities = ["read"]
}
