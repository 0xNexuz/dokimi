# Dokimi

**Say what would count as a win before the test starts. Then prove you did not move the bar.**

Dokimi is a public record for experiments such as A/B tests, built on [Gno.land](https://gno.land). You lock a plan
on-chain before the test begins. Results are added later and judged only against that plan.

**Live on the Gno.land Onyx testnet (chain `onyx-1`):**

- Registry: https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1
- Experiment 1, a replay of a published trial: https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1:1
- Experiment 2, a live pre-registered test: https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1:2
- Rules package: https://onyx.testnets.gno.land/p/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1

Built for the Gnome Tavern Hackathon.

## The problem

After a test ends, it is easy to change the story. The target gets lowered to match the result, the test is stopped
the moment the numbers look good, or a different metric is picked because it happened to move. Nobody can check,
because the original plan lived in someone's head or in a document that can be edited.

Researchers solve this with pre-registration: write the plan down somewhere public before collecting data. Dokimi
does the same for product and growth experiments, with a blockchain as the place that cannot be edited.

## How it works

1. **Lock.** You record the hypothesis, the one metric that decides it, the size of change that counts as a win and
   how many people each version must reach. The plan is stored with the block it was written in and a SHA-256
   fingerprint of its text. After that it cannot be changed by anyone, including you.
2. **Report.** While the test runs you add running totals for both versions. Every report is kept, and no total can
   go down. A mistake is fixed with a correction, which is marked as one and never replaces the report it corrects.
3. **Close.** The last report is judged against the locked plan. The verdict is one of:
   - **met**: the change reached the target in the expected direction
   - **missed**: the sample was large enough and the target was not reached
   - **inconclusive**: the numbers cannot answer the question

A test that stops before its planned sample is always **inconclusive**, however good its numbers look. The sample
check runs first on purpose.

## What is on the record so far

Experiment 1 is a replay of the 1954 Salk polio vaccine field trial, entered on 30 Nov 2026 with the published counts
from the placebo-controlled areas: 33 paralytic cases among 200,745 vaccinated children and 115 among 201,229 given a
placebo (Francis 1955, Tables 2 and 3, as adapted by Paul Meier). Dokimi computes a change of -71.23% against a
target of -50% and records **Target met**.

It is a replay, not a real pre-registration: the plan was written in 2026, long after the results were public, and
the target and minimum sample are ours, not the trial's. The page itself shows this. It says the first report came
4 minutes after the plan was locked.

Experiment 2 is a real pre-registration. On 30 Nov 2026, before either post existed, the plan was locked at block
1,520,311: a post on X that opens with the problem gets more link clicks per view than one that opens with the
product, measured 72 hours after each post, with a target of +30% and at least 300 views per post. The two posts went
out on 30 Nov and 1 Dec, and their links were added as notes before any result was read.

At 72 hours the product-first post had 8 link clicks from 411 views and the problem-first post had 2 from 275. The
second post fell short of the 300 views the plan promised, so Dokimi records **Inconclusive**. The numbers lean
against the hypothesis (a change of -62.63%), and the plan does not allow that to be claimed as a result either. The
test was not a randomised split: the posts went out a day apart to overlapping audiences, and the counts are
self-reported from X analytics. Both limits are stated on the experiment's page.

An earlier rehearsal copy lives at `.../dokimi/v0`. During that rehearsal two group sizes were recorded wrongly
because number boxes in the form changed value when the page was scrolled. That is why `v1` uses plain text boxes
and has a correction function.

## What is in this repo

| Path | On-chain path | What it is |
|---|---|---|
| `p/dokimi` | `gno.land/p/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1` | Pure package with the rules: plan checks, the fingerprint and the verdict maths. No state, no coins. |
| `r/dokimi` | `gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1` | The registry realm: stores plans, reports, notes and verdicts, and renders the pages. |

`web/` holds a one-page deployer that sends both packages to Onyx through the Adena wallet. `web/pack.py` rebuilds
its bundle after any change to the Gno files.

### The registry realm

| Function | Who can call it | What it does |
|---|---|---|
| `Register(title, hypothesis, metric, control, variant, direction, target, minSample)` | anyone | Locks a plan and returns its number. The caller becomes the owner. |
| `AddReport(id, controlExposures, controlConversions, variantExposures, variantConversions, source)` | owner | Adds running totals. Refused if any total goes down or the experiment is closed. |
| `AddCorrection(id, controlExposures, controlConversions, variantExposures, variantConversions, reason)` | owner | Replaces the totals after a mistake. It may lower a total, needs a reason, and is shown as a correction. The mistaken report stays on the record. |
| `AddNote(id, text)` | owner | Adds a public remark, for example that a test ended early. Notes are never edited or removed. |
| `Close(id)` | owner | Stores the verdict of the last report. Works once. |
| `Status(id)`, `OwnerOf(id)`, `DigestOf(id)`, `LiftOf(id)`, `Count()` | anyone, read-only | Let people and other realms read the record. |
| `Matches(id, ...plan fields)` | anyone, read-only | Says whether a plan you were shown is exactly the one that was locked. |

`direction` is `increase` or `decrease`. `target` is a percentage such as `15` or `12.5`.

The owner is whoever called `Register`. That can be a person's account or another realm, so a contract can put its
own experiments on the record and other contracts can act on `Status(id)`.

### The rules package

Any realm can import the rules without using the registry:

```go
import dokimi "gno.land/p/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1"

plan := dokimi.Plan{
	Title:      "Short signup page vs current page",
	Hypothesis: "A shorter signup page gets more visitors to finish signing up.",
	Metric:     "signup_completed",
	Control:    "Current page",
	Variant:    "Short page",
	Direction:  dokimi.Increase,
	TargetBps:  1500, // 15%
	MinSample:  3800,
}

verdict := dokimi.Judge(plan,
	dokimi.Tally{Exposures: 4000, Conversions: 700},
	dokimi.Tally{Exposures: 4000, Conversions: 784},
)
// verdict.Outcome == dokimi.Missed, verdict.LiftBps == 1200 (+12.00%)
```

All rates and lifts are whole numbers in basis points (1% = 100), so every node computes the same verdict. The lift
is computed from the raw counts, not from rounded rates.

## What Dokimi does not do

- **It does not check that reported numbers are true.** The owner types them in. Dokimi proves the plan was fixed
  first and that the totals were never lowered or rewritten. It cannot see your analytics.
- **It does not run a statistical significance test.** The verdict compares the measured change with the target
  and the sample size you promised. Choosing a sensible sample size is still your job.
- **It handles two versions and one metric.** Tests with more arms or several metrics are out of scope for now.

## Run the tests

You need the [Gno tools](https://docs.gno.land/builders/install) v1.8.0 or later.

```sh
gno test ./p/dokimi
gno test ./r/dokimi
gno lint ./p/dokimi ./r/dokimi
```

There are 20 tests for the rules package and 26 for the realm. They cover the verdict maths at its limits, the
owner-only checks, the rule that totals cannot go down, a realm acting as owner, and escaping of user text on the
rendered pages.

## Licence

MIT. See [LICENSE](LICENSE).
