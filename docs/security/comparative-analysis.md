# Security case studies and design lessons

These case studies apply public incident reporting to the FinServ platform
design. They are lessons for control design, not claims that one control
would, by itself, have prevented either incident.

## Capital One cloud data exposure (2019)

The U.S. Department of Justice filing describes exploitation of a
misconfigured web application firewall to reach a server, obtain cloud
credentials, enumerate storage, and copy data. Capital One's public notice
reported unauthorized access to applicant and customer information.

| Analysis | FinServ implication |
|---|---|
| Root cause and path | A reachable application/configuration weakness exposed credentials with access to cloud storage. Network placement and encryption alone did not remove the data-access path. |
| Related controls here | Default-deny egress and explicit provider CIDRs in `k8s/network-policies/`; no metadata-address allow rule; namespace-scoped RBAC and Vault policies; API audit and Falco evidence; role-based incident containment. |
| Honest gaps | This repository does not configure a cloud WAF, cloud IAM/metadata service, storage bucket, real provider CIDRs, or cloud audit service. The network policies require an enforcing CNI. |
| Additional controls before rollout | Harden cloud metadata access and workload identity, constrain cloud IAM to the smallest data scope, continuously test WAF and SSRF paths, monitor cloud data access, and alert on unexpected egress. |

Sources: [U.S. Department of Justice filing](https://www.justice.gov/usao-wdwa/page/file/1194001/dl?inline) and [Capital One incident notice](https://www.capitalone.com/about/newsroom/capital-one-announces-data-security-incident/).

## SolarWinds Orion supply-chain compromise (2020)

CISA reported that a malicious Orion DLL was introduced into the software
lifecycle and signed with SolarWinds' legitimate code-signing certificate.
This illustrates that a valid signature proves a signing identity, not that
the build process or source-to-artifact chain was uncompromised.

| Analysis | FinServ implication |
|---|---|
| Root cause and path | A compromised software build/release process distributed a trojanized signed artifact through a trusted update channel. |
| Related controls here | Digest-pinned base images, build/dependency scans, SBOM and provenance stages, Cosign signing/verification, least-privilege CI/RBAC, and Kyverno admission in `docs/security/image-security-pipeline.md` and `k8s/admission-control/kyverno-policies/`. |
| Honest gaps | The inline Cosign public key is a design example. The policies verify a signature but do not yet enforce a provenance attestation or prove that the build runner is isolated. |
| Additional controls before rollout | Use an organization-managed KMS signing identity, isolated ephemeral builders, protected source review, verifiable provenance tied to reviewed commits, independent artifact comparison, and restricted CI egress. |

Source: [CISA Alert AA20-352A](https://www.cisa.gov/news-events/cybersecurity-advisories/aa20-352a).
