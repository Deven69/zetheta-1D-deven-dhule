# Image security pipeline

The pipeline promotes one immutable digest from build through production.
Every failure blocks promotion; the build job cannot deploy to production.
Signing uses an organization-managed KMS key, and the admission policy checks
the release signature before accepting a Pod.

| Stage | Tool | Failure behaviour | Who is notified | Resolution |
|---:|---|---|---|---|
| 1. Change review | GitHub branch protection and required reviewers | Build is not released until review and required checks pass | Author and code owners | Address review feedback and rerun checks |
| 2. Dependency integrity | `go mod verify` and `govulncheck` | Dependency mismatch or policy-level vulnerability blocks build | Author and application security | Update or remove the affected dependency and review the change |
| 3. Static analysis | `gosec` | High-confidence findings block merge | Author and security team | Fix the finding or document an approved exception |
| 4. Secret detection | Gitleaks | Any credential finding blocks merge and triggers credential rotation | Author and security on-call | Remove the value, rotate it, and rescan repository history under incident procedure |
| 5. Reproducible image build | Docker BuildKit with digest-pinned base images | Build failure stops the pipeline | Author and build platform | Fix build inputs; refresh base digests only through review |
| 6. Vulnerability scan | Trivy | High/Critical findings block promotion under release policy | Author and application security | Upgrade the base or dependency, then rebuild and rescan |
| 7. Independent vulnerability scan | Grype | High/Critical findings block promotion under release policy | Author and application security | Review the package match, patch or document an approved exception |
| 8. SBOM generation | Syft | Missing or invalid SBOM blocks release | Build platform and release owner | Regenerate the SBOM from the exact digest and attach it to the release |
| 9. Build provenance | BuildKit provenance and CI identity | Missing or untrusted provenance blocks signing | Build platform and security | Restore trusted workflow identity and rebuild from reviewed source |
| 10. Image signing | Cosign with KMS-backed key | Signing failure blocks promotion; no private key is exported | Release owner and security on-call | Check KMS authorization and sign the already-scanned digest |
| 11. Signature verification | Cosign and release policy | A signature or digest mismatch blocks staging | Release owner and security on-call | Rebuild from approved source and sign the resulting digest |
| 12. Staging admission | Kyverno | Unsigned, unapproved-registry, unpinned, or over-limit Pods are denied | Service owner and platform team | Correct the manifest or image; do not bypass admission |
| 13. Production promotion | Helm release using the same verified digest | Promotion stops if the digest differs from staging evidence | Release owner and operations | Reconcile the digest and repeat required verification before rollout |

## Scan and signing commands

Run these commands in the trusted CI job against the image digest, not a
mutable tag. CI injects `IMAGE_DIGEST`, `COSIGN_KMS_KEY_URI`, and
`COSIGN_PUBLIC_KEY_FILE` from its protected configuration; their values are
not stored in this repository.

```sh
trivy image --exit-code 1 --severity HIGH,CRITICAL "$IMAGE_DIGEST"
grype "$IMAGE_DIGEST" --fail-on high
syft "$IMAGE_DIGEST" -o cyclonedx-json > sbom.cdx.json
cosign sign --key "$COSIGN_KMS_KEY_URI" "$IMAGE_DIGEST"
cosign verify --key "$COSIGN_PUBLIC_KEY_FILE" "$IMAGE_DIGEST"
```

Resolve or refresh a base-image digest with the `docker buildx imagetools
inspect` commands documented beside each `FROM` in
[`sample-service.Dockerfile`](../../Dockerfiles/sample-service.Dockerfile).
Review the resolved platform index and update the Dockerfile only in a reviewed
change.

## Admission policy

The selected admission controller is **Kyverno**. Its policies are split into
signature verification, image reference, trusted registry, and resource-limit
controls under `k8s/admission-control/kyverno-policies/`. The public key is
inline so reviewers can see the trust material. It is a design-time example
key with no private key in this repository; replace it with the approved
release public key before enforcing the policy in a live environment.

Kyverno field names and behavior can vary by release. Pin the Kyverno version,
install that release's CRDs, and validate these policies against that exact
version before applying them. Gatekeeper/OPA was considered but not selected:
Kyverno keeps the image verification and mutation workflow close to the
Kubernetes resource model used in this design.

## Supply-chain lessons

SolarWinds and Codecov demonstrated that a trusted vendor or build system can
become a distribution path for compromised artifacts. FinServ therefore
verifies the resulting artifact independently: pin CI actions and dependencies,
use short-lived CI identity, isolate build and deploy permissions, create
provenance and an SBOM, sign the exact digest, and verify that digest again at
admission. A successful build alone is not proof that an artifact is trusted.
