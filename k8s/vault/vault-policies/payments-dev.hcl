path "secret/data/dev/payments/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/dev/payments/*" {
  capabilities = ["list"]
}

path "database/creds/payments-dev" {
  capabilities = ["read"]
}

path "transit/encrypt/payments-key" {
  capabilities = ["update"]
}

path "transit/decrypt/payments-key" {
  capabilities = ["update"]
}
