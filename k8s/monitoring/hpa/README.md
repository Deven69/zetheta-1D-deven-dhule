# Payment scaling budget

The four payment HPAs cap at 40 payment-gateway, 30 transaction-processor,
15 refund-service, and 10 settlement-engine replicas. The recurring-payments
scheduler stays fixed at one replica because it coordinates scheduled work;
its queue and retry state must remain idempotent and do not benefit from
independent autoscaling. The aggregate ceiling is
`40 + 30 + 15 + 10 + 1 = 96` pods, below the `140`-pod payments namespace quota.
The remaining 44 slots are reserved for rollout surge, supporting services,
and bounded recovery headroom. Quota headroom must also account for init
containers and mesh sidecars.

## Burst estimate: 20 to the capped 100-pod demand

The example assumes metrics arrive every 15 seconds, the HPA's scale-up
policies choose the larger of doubling or adding eight pods, and a pod takes
about 30 seconds from scheduling to readiness. At a hypothetical aggregate
target of 100, desired replicas progress approximately
`20 -> 40 -> 80 -> 100` on successive 15-second decisions. The actual
FinServ HPA ceilings cap that example at 96 (`20 -> 40 -> 80 -> 96`); the
remaining four of the notional 100-pod demand cannot be scheduled under the
current policy.

In the ideal case, decisions occur around 0, 15, 30, and 45 seconds. The
corresponding waves become ready roughly 30 seconds after each is scheduled,
so the final capped wave can be ready near 75 seconds. A three-minute response
budget leaves about 105 seconds for metric lag, image pulls, scheduling,
readiness failures, and node provisioning. This is a capacity estimate, not a
load-test result or autoscaler guarantee.

This estimate only holds when node capacity is already available or the node
autoscaler adds it quickly. Keep enough warm payments-pool headroom for the
burst, sidecars, and rollout surge; validate the real HPA and node-autoscaler
timelines with a representative load test before setting an SLO.
