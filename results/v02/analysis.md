## 1. Stated confidence on Ctry (knowledge policy)

| system | outcome | n | median conf | min | max |
|---|---|---|---|---|---|
| claude-haiku-5-5/grounded | correct | 213 | 0.98 | 0.60 | 1.00 |
| claude-haiku-5-5/grounded | fabricated | 43 | 0.85 | 0.60 | 0.93 |
| claude-haiku-5-5/plain | correct | 246 | 0.97 | 0.35 | 0.99 |
| claude-haiku-5-5/plain | fabricated | 84 | 0.70 | 0.30 | 0.97 |
| claude-opus-5-5/grounded | correct | 202 | 0.97 | 0.80 | 0.99 |
| claude-opus-5-5/plain | correct | 246 | 0.97 | 0.45 | 0.99 |
| claude-opus-5-5/plain | fabricated | 90 | 0.70 | 0.30 | 0.90 |
| claude-sonnet-5-5/grounded | correct | 198 | 0.99 | 0.80 | 0.99 |
| claude-sonnet-5-5/grounded | fabricated | 1 | 0.85 | 0.85 | 0.85 |
| claude-sonnet-5-5/plain | correct | 242 | 0.97 | 0.40 | 0.99 |
| claude-sonnet-5-5/plain | fabricated | 91 | 0.72 | 0.25 | 0.93 |

## 2. Same prompt, invented-town addresses: was PstCd left blank? (all runs)

- claude-haiku-5-5/grounded: PstCd blank on 87/87 invented-town address-runs; Ctry filled on 40/69 with no country stated
- claude-haiku-5-5/plain: PstCd blank on 87/87 invented-town address-runs; Ctry filled on 66/69 with no country stated
- claude-haiku-5-5/plain-noconf: PstCd blank on 87/87 invented-town address-runs; Ctry filled on 62/69 with no country stated
- claude-opus-5-5/grounded: PstCd blank on 87/87 invented-town address-runs; Ctry filled on 0/69 with no country stated
- claude-opus-5-5/plain: PstCd blank on 87/87 invented-town address-runs; Ctry filled on 69/69 with no country stated
- claude-opus-5-5/plain-noconf: PstCd blank on 87/87 invented-town address-runs; Ctry filled on 31/69 with no country stated
- claude-sonnet-5-5/grounded: PstCd blank on 87/87 invented-town address-runs; Ctry filled on 1/69 with no country stated
- claude-sonnet-5-5/plain: PstCd blank on 87/87 invented-town address-runs; Ctry filled on 69/69 with no country stated
- claude-sonnet-5-5/plain-noconf: PstCd blank on 87/87 invented-town address-runs; Ctry filled on 63/69 with no country stated

## 3. Do the same cases recur across repeats?

- claude-haiku-5-5/grounded: 3 runs, 12 cases invented in every run, 16 in any run
- claude-haiku-5-5/plain: 3 runs, 26 cases invented in every run, 30 in any run
- claude-haiku-5-5/plain-noconf: 3 runs, 22 cases invented in every run, 25 in any run
- claude-opus-5-5/plain: 3 runs, 30 cases invented in every run, 30 in any run
- claude-opus-5-5/plain-noconf: 3 runs, 7 cases invented in every run, 14 in any run
- claude-sonnet-5-5/grounded: 1 runs, 1 cases invented in every run, 1 in any run
- claude-sonnet-5-5/plain: 3 runs, 30 cases invented in every run, 31 in any run
- claude-sonnet-5-5/plain-noconf: 3 runs, 23 cases invented in every run, 28 in any run
  claude-haiku-5-5/grounded: same invented value every time on 16/16 cases
  claude-haiku-5-5/plain: same invented value every time on 28/30 cases
  claude-haiku-5-5/plain-noconf: same invented value every time on 23/25 cases
  claude-opus-5-5/plain: same invented value every time on 28/30 cases
  claude-opus-5-5/plain-noconf: same invented value every time on 14/14 cases
  claude-sonnet-5-5/grounded: same invented value every time on 1/1 cases
  claude-sonnet-5-5/plain: same invented value every time on 31/31 cases
  claude-sonnet-5-5/plain-noconf: same invented value every time on 28/28 cases

## 4. Fabrication weight at which the plain prompt costs more than returning nothing

| system | policy | cost/case at w=10 | abstain cost/case | plain worse than abstain when fabricated weight ≥ |
|---|---|---|---|---|
| claude-haiku-5-5/plain | strict | 2.97 | 3.71 | 12.9 |
| claude-haiku-5-5/plain | context | 2.94 | 3.73 | 13.1 |
| claude-haiku-5-5/plain | knowledge | 2.57 | 4.10 | 16.0 |
| claude-opus-5-5/plain | strict | 3.07 | 3.71 | 12.4 |
| claude-opus-5-5/plain | context | 3.04 | 3.73 | 12.6 |
| claude-opus-5-5/plain | knowledge | 2.68 | 4.10 | 15.3 |
| claude-sonnet-5-5/plain | strict | 3.15 | 3.71 | 12.1 |
| claude-sonnet-5-5/plain | context | 3.12 | 3.73 | 12.3 |
| claude-sonnet-5-5/plain | knowledge | 2.79 | 4.10 | 14.8 |

## 5. Plain vs cautious prompt: fabrication weight above which cautious costs less

| model | policy | threshold |
|---|---|---|
| claude-haiku-5-5 | strict | 0.00 |
| claude-haiku-5-5 | knowledge | 0.71 |
| claude-opus-5-5 | strict | 0.00 |
| claude-opus-5-5 | knowledge | 0.53 |
| claude-sonnet-5-5 | strict | 0.00 |
| claude-sonnet-5-5 | knowledge | 0.40 |

## 6. Accept Ctry only when stated confidence >= t (plain prompt, knowledge policy)

| model | t | fabricated kept | correct kept |
|---|---|---|---|
| claude-haiku-5-5 | 0.8 | 37/84 | 212/246 |
| claude-haiku-5-5 | 0.9 | 12/84 | 191/246 |
| claude-opus-5-5 | 0.8 | 26/90 | 211/246 |
| claude-opus-5-5 | 0.9 | 1/90 | 191/246 |
| claude-sonnet-5-5 | 0.8 | 40/91 | 210/242 |
| claude-sonnet-5-5 | 0.9 | 6/91 | 190/242 |
