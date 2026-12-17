## GUI contract adoption — 2026-11-03

The maintainer explicitly answered “Adotar o contrato proposto” to the 2026-11-03
F0 decision proposal (now recoverable only from Git history). Adopt that exact
corpus, statistics, exclusions and 12-cell matrix: X11/native Wayland separately,
100/150/200%, logical 640x480/900x700. Limits: maximum visual response <=120 ms,
sampled GUI RSS <=64 MiB, maximum client draw/present-return <=125 ms, idle CPU
<=5% of one core in each of three 10-second windows per cell. Response/client
timing use 3 warmups and 20 measured samples per cell. Large-history limits remain
separate. Record capture resolution, renderer and nested versus primary session.
This adopts engineering budgets on the identified host and controlled corpus,
not physical scanout, universal support or operational acceptance. Missing/failing
cells remain open. Review when host, workload, renderer or support envelope changes.
