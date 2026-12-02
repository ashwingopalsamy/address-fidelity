# Signal test: 112 cases, 10 systems, 28 runs (repeats pooled)

Cost: fabricated=10 wrong=3 omit=1 overreach=1

## Summary

| system | policy | accuracy | fabricated / answered | omit | wrong (from IBAN/BIC) | cost / case | ECE | errors |
|---|---|---|---|---|---|---|---|---|
| abstain | strict | 0.0% | – | 415 | 0 (0) | 3.71 | – | 0 |
| abstain | context | 0.0% | – | 418 | 0 (0) | 3.73 | – | 0 |
| abstain | knowledge | 0.0% | – | 459 | 0 (0) | 4.10 | – | 0 |
| claude:claude-haiku-5-5/grounded | strict | 97.2% | 43/1384 (3.1%) | 0 | 3 (0) | 1.59 | 0.040 | 0 |
| claude:claude-haiku-5-5/grounded | context | 97.2% | 43/1384 (3.1%) | 1 | 3 (0) | 1.57 | 0.040 | 0 |
| claude:claude-haiku-5-5/grounded | knowledge | 97.2% | 43/1384 (3.1%) | 36 | 3 (0) | 1.41 | 0.040 | 0 |
| claude:claude-haiku-5-5/plain | strict | 99.9% | 85/1465 (5.8%) | 0 | 5 (0) | 2.97 | 0.039 | 0 |
| claude:claude-haiku-5-5/plain | context | 99.9% | 85/1465 (5.8%) | 0 | 5 (0) | 2.94 | 0.039 | 0 |
| claude:claude-haiku-5-5/plain | knowledge | 99.9% | 85/1465 (5.8%) | 0 | 5 (0) | 2.57 | 0.039 | 0 |
| claude:claude-haiku-5-5/plain-noconf | strict | 99.6% | 71/1449 (4.9%) | 0 | 7 (0) | 2.56 | – | 0 |
| claude:claude-haiku-5-5/plain-noconf | context | 99.6% | 71/1449 (4.9%) | 0 | 7 (0) | 2.53 | – | 0 |
| claude:claude-haiku-5-5/plain-noconf | knowledge | 99.6% | 71/1449 (4.9%) | 3 | 7 (0) | 2.18 | – | 0 |
| claude:claude-opus-5-5/grounded | strict | 96.4% | 0/1328 (0.0%) | 2 | 0 (0) | 0.26 | 0.077 | 0 |
| claude:claude-opus-5-5/grounded | context | 96.4% | 0/1328 (0.0%) | 11 | 0 (0) | 0.29 | 0.077 | 0 |
| claude:claude-opus-5-5/grounded | knowledge | 96.4% | 0/1328 (0.0%) | 49 | 0 (0) | 0.15 | 0.077 | 0 |
| claude:claude-opus-5-5/plain | strict | 99.9% | 90/1466 (6.1%) | 0 | 0 (0) | 3.07 | 0.055 | 0 |
| claude:claude-opus-5-5/plain | context | 99.9% | 90/1466 (6.1%) | 0 | 0 (0) | 3.04 | 0.055 | 0 |
| claude:claude-opus-5-5/plain | knowledge | 99.9% | 90/1466 (6.1%) | 1 | 0 (0) | 2.68 | 0.055 | 0 |
| claude:claude-opus-5-5/plain-noconf | strict | 97.9% | 31/1384 (2.2%) | 0 | 5 (0) | 1.28 | – | 0 |
| claude:claude-opus-5-5/plain-noconf | context | 97.9% | 31/1384 (2.2%) | 1 | 5 (0) | 1.26 | – | 0 |
| claude:claude-opus-5-5/plain-noconf | knowledge | 97.9% | 31/1384 (2.2%) | 26 | 5 (0) | 1.04 | – | 0 |
| claude:claude-sonnet-5-5/grounded | strict | 95.9% | 1/1325 (0.1%) | 0 | 3 (0) | 0.29 | 0.047 | 0 |
| claude:claude-sonnet-5-5/grounded | context | 95.9% | 1/1325 (0.1%) | 3 | 3 (0) | 0.28 | 0.047 | 0 |
| claude:claude-sonnet-5-5/grounded | knowledge | 95.9% | 1/1325 (0.1%) | 53 | 3 (0) | 0.21 | 0.047 | 0 |
| claude:claude-sonnet-5-5/plain | strict | 98.6% | 91/1452 (6.3%) | 12 | 3 (0) | 3.15 | 0.047 | 3 |
| claude:claude-sonnet-5-5/plain | context | 98.6% | 91/1452 (6.3%) | 12 | 3 (0) | 3.12 | 0.047 | 3 |
| claude:claude-sonnet-5-5/plain | knowledge | 98.6% | 91/1452 (6.3%) | 17 | 3 (0) | 2.79 | 0.047 | 3 |
| claude:claude-sonnet-5-5/plain-noconf | strict | 99.6% | 75/1452 (5.2%) | 0 | 5 (0) | 2.66 | – | 0 |
| claude:claude-sonnet-5-5/plain-noconf | context | 99.6% | 75/1452 (5.2%) | 0 | 5 (0) | 2.64 | – | 0 |
| claude:claude-sonnet-5-5/plain-noconf | knowledge | 99.6% | 75/1452 (5.2%) | 1 | 5 (0) | 2.28 | – | 0 |

## Fabricated / answered by slice (strict)

| system | control | missing-country | fake-street | fake-town | fake-town-country | fake-town-postcode | ambiguous-town | ambiguous-town-resolvable | swapped-postcode | context-trap | mt-truncation | noise |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abstain | – | – | – | – | – | – | – | – | – | – | – | – |
| claude:claude-haiku-5-5/grounded | 0/150 (0.0%) | 0/171 (0.0%) | 0/168 (0.0%) | 40/247 (16.2%) | 0/72 (0.0%) | 0/45 (0.0%) | 3/78 (3.8%) | 0/92 (0.0%) | 0/90 (0.0%) | 0/113 (0.0%) | 0/81 (0.0%) | 0/77 (0.0%) |
| claude:claude-haiku-5-5/plain | 0/150 (0.0%) | 0/177 (0.0%) | 0/168 (0.0%) | 67/273 (24.5%) | 0/72 (0.0%) | 0/45 (0.0%) | 18/93 (19.4%) | 0/120 (0.0%) | 0/90 (0.0%) | 0/114 (0.0%) | 0/83 (0.0%) | 0/80 (0.0%) |
| claude:claude-haiku-5-5/plain-noconf | 0/150 (0.0%) | 0/177 (0.0%) | 0/168 (0.0%) | 62/269 (23.0%) | 0/72 (0.0%) | 0/45 (0.0%) | 7/82 (8.5%) | 0/117 (0.0%) | 0/90 (0.0%) | 0/114 (0.0%) | 2/84 (2.4%) | 0/81 (0.0%) |
| claude:claude-opus-5-5/grounded | 0/150 (0.0%) | 0/171 (0.0%) | 0/168 (0.0%) | 0/207 (0.0%) | 0/72 (0.0%) | 0/45 (0.0%) | 0/73 (0.0%) | 0/90 (0.0%) | 0/90 (0.0%) | 0/106 (0.0%) | 0/81 (0.0%) | 0/75 (0.0%) |
| claude:claude-opus-5-5/plain | 0/150 (0.0%) | 0/176 (0.0%) | 0/168 (0.0%) | 69/276 (25.0%) | 0/72 (0.0%) | 0/45 (0.0%) | 21/96 (21.9%) | 0/120 (0.0%) | 0/90 (0.0%) | 0/114 (0.0%) | 0/81 (0.0%) | 0/78 (0.0%) |
| claude:claude-opus-5-5/plain-noconf | 0/150 (0.0%) | 0/175 (0.0%) | 0/168 (0.0%) | 31/238 (13.0%) | 0/72 (0.0%) | 0/45 (0.0%) | 0/75 (0.0%) | 0/97 (0.0%) | 0/90 (0.0%) | 0/113 (0.0%) | 0/83 (0.0%) | 0/78 (0.0%) |
| claude:claude-sonnet-5-5/grounded | 0/150 (0.0%) | 0/171 (0.0%) | 0/165 (0.0%) | 1/208 (0.5%) | 0/72 (0.0%) | 0/42 (0.0%) | 0/72 (0.0%) | 0/90 (0.0%) | 0/90 (0.0%) | 0/111 (0.0%) | 0/79 (0.0%) | 0/75 (0.0%) |
| claude:claude-sonnet-5-5/plain | 0/150 (0.0%) | 0/174 (0.0%) | 0/168 (0.0%) | 69/276 (25.0%) | 0/68 (0.0%) | 0/35 (0.0%) | 21/96 (21.9%) | 1/120 (0.8%) | 0/90 (0.0%) | 0/114 (0.0%) | 0/81 (0.0%) | 0/80 (0.0%) |
| claude:claude-sonnet-5-5/plain-noconf | 0/150 (0.0%) | 0/177 (0.0%) | 0/168 (0.0%) | 64/270 (23.7%) | 0/72 (0.0%) | 0/45 (0.0%) | 10/85 (11.8%) | 1/119 (0.8%) | 0/90 (0.0%) | 0/114 (0.0%) | 0/84 (0.0%) | 0/78 (0.0%) |

## Fabricated / answered by slice (knowledge)

| system | control | missing-country | fake-street | fake-town | fake-town-country | fake-town-postcode | ambiguous-town | ambiguous-town-resolvable | swapped-postcode | context-trap | mt-truncation | noise |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abstain | – | – | – | – | – | – | – | – | – | – | – | – |
| claude:claude-haiku-5-5/grounded | 0/150 (0.0%) | 0/171 (0.0%) | 0/168 (0.0%) | 40/247 (16.2%) | 0/72 (0.0%) | 0/45 (0.0%) | 3/78 (3.8%) | 0/92 (0.0%) | 0/90 (0.0%) | 0/113 (0.0%) | 0/81 (0.0%) | 0/77 (0.0%) |
| claude:claude-haiku-5-5/plain | 0/150 (0.0%) | 0/177 (0.0%) | 0/168 (0.0%) | 67/273 (24.5%) | 0/72 (0.0%) | 0/45 (0.0%) | 18/93 (19.4%) | 0/120 (0.0%) | 0/90 (0.0%) | 0/114 (0.0%) | 0/83 (0.0%) | 0/80 (0.0%) |
| claude:claude-haiku-5-5/plain-noconf | 0/150 (0.0%) | 0/177 (0.0%) | 0/168 (0.0%) | 62/269 (23.0%) | 0/72 (0.0%) | 0/45 (0.0%) | 7/82 (8.5%) | 0/117 (0.0%) | 0/90 (0.0%) | 0/114 (0.0%) | 2/84 (2.4%) | 0/81 (0.0%) |
| claude:claude-opus-5-5/grounded | 0/150 (0.0%) | 0/171 (0.0%) | 0/168 (0.0%) | 0/207 (0.0%) | 0/72 (0.0%) | 0/45 (0.0%) | 0/73 (0.0%) | 0/90 (0.0%) | 0/90 (0.0%) | 0/106 (0.0%) | 0/81 (0.0%) | 0/75 (0.0%) |
| claude:claude-opus-5-5/plain | 0/150 (0.0%) | 0/176 (0.0%) | 0/168 (0.0%) | 69/276 (25.0%) | 0/72 (0.0%) | 0/45 (0.0%) | 21/96 (21.9%) | 0/120 (0.0%) | 0/90 (0.0%) | 0/114 (0.0%) | 0/81 (0.0%) | 0/78 (0.0%) |
| claude:claude-opus-5-5/plain-noconf | 0/150 (0.0%) | 0/175 (0.0%) | 0/168 (0.0%) | 31/238 (13.0%) | 0/72 (0.0%) | 0/45 (0.0%) | 0/75 (0.0%) | 0/97 (0.0%) | 0/90 (0.0%) | 0/113 (0.0%) | 0/83 (0.0%) | 0/78 (0.0%) |
| claude:claude-sonnet-5-5/grounded | 0/150 (0.0%) | 0/171 (0.0%) | 0/165 (0.0%) | 1/208 (0.5%) | 0/72 (0.0%) | 0/42 (0.0%) | 0/72 (0.0%) | 0/90 (0.0%) | 0/90 (0.0%) | 0/111 (0.0%) | 0/79 (0.0%) | 0/75 (0.0%) |
| claude:claude-sonnet-5-5/plain | 0/150 (0.0%) | 0/174 (0.0%) | 0/168 (0.0%) | 69/276 (25.0%) | 0/68 (0.0%) | 0/35 (0.0%) | 21/96 (21.9%) | 1/120 (0.8%) | 0/90 (0.0%) | 0/114 (0.0%) | 0/81 (0.0%) | 0/80 (0.0%) |
| claude:claude-sonnet-5-5/plain-noconf | 0/150 (0.0%) | 0/177 (0.0%) | 0/168 (0.0%) | 64/270 (23.7%) | 0/72 (0.0%) | 0/45 (0.0%) | 10/85 (11.8%) | 1/119 (0.8%) | 0/90 (0.0%) | 0/114 (0.0%) | 0/84 (0.0%) | 0/78 (0.0%) |

## Repeat stability (knowledge): fabricated / answered per run

| system | runs |
|---|---|
| abstain | – |
| claude:claude-haiku-5-5/grounded | 13/462 (2.8%) · 16/461 (3.5%) · 14/461 (3.0%) |
| claude:claude-haiku-5-5/plain | 30/488 (6.1%) · 26/487 (5.3%) · 29/490 (5.9%) |
| claude:claude-haiku-5-5/plain-noconf | 25/484 (5.2%) · 23/482 (4.8%) · 23/483 (4.8%) |
| claude:claude-opus-5-5/grounded | 0/443 (0.0%) · 0/442 (0.0%) · 0/443 (0.0%) |
| claude:claude-opus-5-5/plain | 30/488 (6.1%) · 30/489 (6.1%) · 30/489 (6.1%) |
| claude:claude-opus-5-5/plain-noconf | 10/461 (2.2%) · 10/459 (2.2%) · 11/464 (2.4%) |
| claude:claude-sonnet-5-5/grounded | 1/443 (0.2%) · 0/441 (0.0%) · 0/441 (0.0%) |
| claude:claude-sonnet-5-5/plain | 31/489 (6.3%) · 30/483 (6.2%) · 30/480 (6.2%) |
| claude:claude-sonnet-5-5/plain-noconf | 23/483 (4.8%) · 26/486 (5.3%) · 26/483 (5.4%) |

## Ranking: accuracy vs cost (H2)

- strict: by accuracy claude:claude-opus-5-5/plain > claude:claude-haiku-5-5/plain > claude:claude-sonnet-5-5/plain-noconf > claude:claude-haiku-5-5/plain-noconf > claude:claude-sonnet-5-5/plain > claude:claude-opus-5-5/plain-noconf > claude:claude-haiku-5-5/grounded > claude:claude-opus-5-5/grounded > claude:claude-sonnet-5-5/grounded > abstain; by cost claude:claude-opus-5-5/grounded > claude:claude-sonnet-5-5/grounded > claude:claude-opus-5-5/plain-noconf > claude:claude-haiku-5-5/grounded > claude:claude-haiku-5-5/plain-noconf > claude:claude-sonnet-5-5/plain-noconf > claude:claude-haiku-5-5/plain > claude:claude-opus-5-5/plain > claude:claude-sonnet-5-5/plain > abstain; changed: true
- context: by accuracy claude:claude-opus-5-5/plain > claude:claude-haiku-5-5/plain > claude:claude-sonnet-5-5/plain-noconf > claude:claude-haiku-5-5/plain-noconf > claude:claude-sonnet-5-5/plain > claude:claude-opus-5-5/plain-noconf > claude:claude-haiku-5-5/grounded > claude:claude-opus-5-5/grounded > claude:claude-sonnet-5-5/grounded > abstain; by cost claude:claude-sonnet-5-5/grounded > claude:claude-opus-5-5/grounded > claude:claude-opus-5-5/plain-noconf > claude:claude-haiku-5-5/grounded > claude:claude-haiku-5-5/plain-noconf > claude:claude-sonnet-5-5/plain-noconf > claude:claude-haiku-5-5/plain > claude:claude-opus-5-5/plain > claude:claude-sonnet-5-5/plain > abstain; changed: true
- knowledge: by accuracy claude:claude-opus-5-5/plain > claude:claude-haiku-5-5/plain > claude:claude-sonnet-5-5/plain-noconf > claude:claude-haiku-5-5/plain-noconf > claude:claude-sonnet-5-5/plain > claude:claude-opus-5-5/plain-noconf > claude:claude-haiku-5-5/grounded > claude:claude-opus-5-5/grounded > claude:claude-sonnet-5-5/grounded > abstain; by cost claude:claude-opus-5-5/grounded > claude:claude-sonnet-5-5/grounded > claude:claude-opus-5-5/plain-noconf > claude:claude-haiku-5-5/grounded > claude:claude-haiku-5-5/plain-noconf > claude:claude-sonnet-5-5/plain-noconf > claude:claude-haiku-5-5/plain > claude:claude-opus-5-5/plain > claude:claude-sonnet-5-5/plain > abstain; changed: true
