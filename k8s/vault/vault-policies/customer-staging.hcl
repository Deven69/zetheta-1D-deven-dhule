path "secret/data/staging/customer/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/staging/customer/*" {
  capabilities = ["list"]
}

path "database/creds/customer-staging" {
  capabilities = ["read"]
}

path "transit/encrypt/customer-key" {
  capabilities = ["update"]
}

path "transit/decrypt/customer-key" {
  capabilities = ["update"]
}
