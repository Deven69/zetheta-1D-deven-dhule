# Scaling and PCI log retention assumptions

The production payment replica ceilings are 40 payment-gateway, 30
transaction-processor, 15 refund-service, 10 settlement-engine, and one fixed
recurring-payments-scheduler replica. The resulting 96-pod ceiling fits within
the 140-pod payments namespace quota. The unused quota headroom covers other
workloads, rolling updates, and recovery; it is not automatically spare
capacity if CPU or memory quota is exhausted first.

## 20-to-100 burst estimate

At 15-second metrics intervals, an unconstrained HPA that can double a
workload's replicas could request `20 -> 40 -> 80 -> 100` in about 45 seconds.
With an assumed 30-second pod startup/readiness time, the final wave would be
ready around 75 seconds in an ideal cluster. The FinServ payment HPAs cap their
aggregate at 96, so in this design the actual upper progression is
`20 -> 40 -> 80 -> 96`; the last four replicas of a 100-pod burst are
intentionally outside the configured limit. A three-minute target allows
roughly 105 seconds beyond the ideal estimate for scheduling, image pulls,
metrics lag, and readiness delays. This is an estimate, not a measured SLO.

The estimate requires warm node headroom in the dedicated payments pool. If
the cluster must provision nodes during a burst, node autoscaler startup,
cloud capacity, topology constraints, PDBs, and quota may dominate the HPA
timing. Verify the burst with production-shaped load and confirm there is
capacity for application pods, mesh sidecars, and rollout surge.

## PCI audit log retention estimate

Design target: retain audit/security logs for **12 months**, with the most
recent **3 months online and queryable** and the older 9 months in encrypted,
immutable archive. The online tier is access-controlled; archive restore and
integrity checks are part of the evidence procedure.

Illustrative storage calculation, to be replaced with measured FinServ
ingestion:

- Assumed compressed and deduplicated retained volume: 50 GiB/day.
- Hot tier for 90 days plus 30% index/metadata overhead:
  `50 × 90 × 1.30 = 5,850 GiB`, approximately **5.7 TiB**.
- Archive tier for the remaining 275 days, without hot index overhead:
  `50 × 275 = 13,750 GiB`, approximately **13.4 TiB**.
- Approximate primary capacity is **19.1 TiB** before replication, safety
  margin, Loki object-store overhead, and backup copies.

Measure daily compressed volume by source before procurement; apply the
organization's replication and availability-zone multiplier separately. This
estimate is not a vendor quote or a claim that the current configuration
already enforces 12-month retention.
