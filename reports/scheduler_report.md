# Scheduler evaluation report

The reproducible sample contains 40 fictional ML jobs across seven days and two synthetic regions. Carbon intensity includes a midday solar dip, evening peak, and seeded noise.

The ASAP baseline minimizes waiting; priority-first allocates urgent jobs first; carbon-aware minimizes forecast intensity plus priority-dependent delay penalties. Capacity and deadlines are hard constraints. The seeded two-worker run produced:

| Strategy | Emissions (kgCO2e) | Missed deadlines | Average delay (h) | Reduction vs baseline |
|---|---:|---:|---:|---:|
| ASAP baseline | 113.174 | 2 | 1.50 | 0.00% |
| Priority | 113.131 | 1 | 2.23 | 0.04% |
| Carbon-aware | 102.586 | 2 | 4.34 | 9.36% |

The carbon-aware result demonstrates the intended trade-off: lower estimated emissions with more waiting, while preserving the same missed-deadline count as ASAP. Priority-first missed one fewer deadline but offered almost no carbon reduction. Run `python scripts/run_simulation.py` to reproduce these metrics and figures.

Carbon savings require shifting flexible work, so delay can rise. Fixed work runs immediately and high-priority delay beyond six hours receives a large penalty. The main limitations are hourly slots, constant power, perfect forecasts, and a greedy optimizer rather than a global optimum. Future work could add mixed-integer optimization, uncertainty, preemption, heterogeneous machines, and optional real-grid adapters.
