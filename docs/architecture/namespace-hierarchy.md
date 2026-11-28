# Namespace hierarchy

Each environment contains one namespace for each FinServ domain. Names follow
`<domain>-<env>`: for example, `payments-dev` and `platform-prod`. Application
namespaces use `finserv.io/domain`, `finserv.io/env`, and `finserv.io/team`
labels to support policy selection and ownership.

```mermaid
flowchart TB
  subgraph dev[Development]
    pd[payments-dev]
    rd[risk-dev]
    cd[customer-dev]
    pld[platform-dev]
  end
  subgraph staging[Staging]
    ps[payments-staging]
    rs[risk-staging]
    cs[customer-staging]
    pls[platform-staging]
  end
  subgraph prod[Production]
    pp[payments-prod]
    rp[risk-prod]
    cp[customer-prod]
    plp[platform-prod]
  end
  subgraph system[System namespaces]
    monitoring
    security_tools[security-tools]
    ingress
    vault
    istio_system[istio-system]
  end
```

System namespaces are shared platform services, not additional FinServ
application domains. Namespace Pod Security labels and quota resources are
specified separately under `k8s/namespaces/`,
`k8s/resource-quotas/`, and `k8s/limit-ranges/`.
