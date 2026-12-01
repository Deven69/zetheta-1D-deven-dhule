path "secret/data/dev/customer/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/dev/customer/*" {
  capabilities = ["list"]
}

path "database/creds/customer-dev" {
  capabilities = ["read"]
}

path "transit/encrypt/customer-key" {
  capabilities = ["update"]
}

path "transit/decrypt/customer-key" {
  capabilities = ["update"]
}
