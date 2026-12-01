path "secret/data/staging/payments/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/staging/payments/*" {
  capabilities = ["list"]
}

path "database/creds/payments-staging" {
  capabilities = ["read"]
}

path "transit/encrypt/payments-key" {
  capabilities = ["update"]
}

path "transit/decrypt/payments-key" {
  capabilities = ["update"]
}
