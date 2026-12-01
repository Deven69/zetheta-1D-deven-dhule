path "secret/data/prod/payments/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/prod/payments/*" {
  capabilities = ["list"]
}

path "database/creds/payments-prod" {
  capabilities = ["read"]
}

path "transit/encrypt/payments-key" {
  capabilities = ["update"]
}

path "transit/decrypt/payments-key" {
  capabilities = ["update"]
}
