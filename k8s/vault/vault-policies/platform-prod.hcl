path "secret/data/prod/platform/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/prod/platform/*" {
  capabilities = ["list"]
}

path "database/creds/platform-prod" {
  capabilities = ["read"]
}
