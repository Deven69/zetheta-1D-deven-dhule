path "secret/data/prod/customer/*" {
  capabilities = ["read", "list"]
}

path "secret/metadata/prod/customer/*" {
  capabilities = ["list"]
}

path "database/creds/customer-prod" {
  capabilities = ["read"]
}

path "transit/encrypt/customer-key" {
  capabilities = ["update"]
}

path "transit/decrypt/customer-key" {
  capabilities = ["update"]
}
