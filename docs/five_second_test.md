# 5-second test kit (UX lecture, Canvas Module 4)

**Goal:** can a first-time viewer tell what the overview is about, which number matters and where to go next,
after seeing it for five seconds?

## Protocol (about 3 minutes per tester, at least 5 testers outside the group)

1. Open the Streamlit overview (role Head of Real Estate) full screen, or `app_snapshots/overview.png`.
2. Show it for exactly 5 seconds, then hide it.
3. Ask the three questions below, in order. Write the answers down word for word. Do not help.
4. Then show it again and ask: "What would you change?" (optional, one sentence).

## Questions and accepted answers

| # | Question | Accepted as correct |
| --- | --- | --- |
| Q1 | What is this screen about? | Rent at risk / vacancy / leases ending at Allreal (any of these) |
| Q2 | Which number needs attention? | CHF 1.26m rent at risk, or 8.29 % vacancy above the 3 % target |
| Q3 | Where would you click next? | Early warning, or the building with the most rent at risk (ALL-003) |

## Score sheet

| Tester (role, no name) | Q1 | Q2 | Q3 | Comment |
| --- | --- | --- | --- | --- |
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |
| **Correct** | /5 | /5 | /5 | |

Pass mark we set ourselves: at least 4 of 5 correct on each question. Report the result in the deck, and one
change the test caused (or say that it caused none).

## Result (run by Renato on 20–21.12.2026, live overview, role Head of Real Estate)

Four testers outside the group (friends, no real estate background required). Scored from Renato's notes; Q3 was
not asked, so it is not scored. Below our own pass mark of 5 testers.

| Tester | Q1 topic | Q2 number that needs attention | Q3 next click | Target recalled | What they remembered |
| --- | --- | --- | --- | --- | --- |
| 1 | ✓ rent at risk | ✓ CHF 1.26m | not asked | no | Title, CHF 1.26m, bar chart, "6.x %" |
| 2 | ✓ title | partly: vacancy fell Nov → Dec, no figure | not asked | no | Did not know how large ALL-003's vacant part was; wanted numbers on the bars |
| 3 | ✓ rent at risk | ✓ CHF 1.26m | not asked | no | All four figures, but not what they mean (marketing background, terms like vacancy unfamiliar) |
| 4 | ✓ title | partly: 12 units need action, first by January 2027 | not asked | no | Zurich and Geneva; unsure why Zurich appeared twice |
| **Correct** | **4/4** | **2/4 (+2 partly)** | – | **0/4** | |

## What the test changed

| Finding | Change | Status |
| --- | --- | --- |
| Bar segments had no values (tester 2) | CHF labels inside every bar segment | Implemented 21.12.2026 |
| "Zurich twice" was unclear (tester 4) | Building name next to every ID on the chart axis | Implemented 21.12.2026 |
| Figures remembered without their meaning (tester 3) | One plain-language line under each KPI | Implemented 21.12.2026 |
| No tester recalled a target (0/4) | Target status as a bold coloured line: ✕ OFF TARGET / ✓ ON TARGET · target ≤ 3 % by 2028 | Implemented 21.12.2026 |
| Q3 not asked; only 4 testers, none an asset manager | Re-test with at least 5 people incl. asset managers, all three questions | Next step |
