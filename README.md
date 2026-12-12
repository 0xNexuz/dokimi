# Dokimi

**Say what would count as a win before the test starts. Then prove you did not move the bar.**

Dokimi is a public record for experiments such as A/B tests, built on [Gno.land](https://gno.land). You lock a plan
on-chain before the test begins. Results are added later and judged only against that plan.

**Live on Gno.land mainnet (chain `gnoland-1`):**

- Registry: https://gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1
- Rules package: https://gno.land/p/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1

The mainnet registry was deployed on 12 Dec 2026 from the same account and the same code as the testnet one. The
experiments described below were recorded on the Onyx testnet, and their links point there.

**On the Gno.land Onyx testnet (chain `onyx-1`):**

- Registry: https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1
- Experiment 1, a replay of a published trial: https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1:1
- Experiment 2, a live pre-registered test: https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1:2
- Rules package: https://onyx.testnets.gno.land/p/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1
- Backed, an example realm that reads Dokimi verdicts: https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/backed/v1

**Demo video (3 minutes):** https://youtu.be/gIVTKB0Bhzs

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

## How Dokimi uses Gno.land

Everything runs on-chain. There is no server and no database, and the pages you see are drawn by the contract.

| What | Where in the code | What Gno.land does |
|---|---|---|
| The rules | `p/dokimi`, a pure package | Holds the plan checks, the fingerprint and the verdict maths. The registry imports it, and any other realm can import it too. |
| The record | `r/dokimi`, a realm | Plans, reports, notes and verdicts are ordinary Gno variables in the realm. The Gno VM saves them after every transaction. |
| Who may write | `cur.Previous().Address()` in each crossing function | Gives the realm the real caller, so only the account or realm that locked a plan can report on it or close it. |
| Proof of order | `runtime.ChainHeight()` and block time | Every plan, report, note and verdict is stored with the block it was written in. This is the evidence that the plan came first. |
| The pages | `Render(path)` in `r/dokimi/render.gno` | gnoweb calls it to draw the home page and each experiment page. There is no separate front end. |
| The forms | `<gno-form>` tags returned by `Render` | gnoweb turns them into transactions that you approve in the Adena wallet. |
| Events | `chain.Emit` | `PlanLocked`, `ReportAdded`, `CorrectionAdded`, `NoteAdded` and `ExperimentClosed`, for indexers and other tools. |
| The fingerprint | `crypto/sha256` from the Gno standard library | Lets anyone check that a plan they were shown is the one that was locked. |
| Tests | `gno test` | Tests run inside the Gno VM and switch caller with `testing.SetRealm`, including a realm acting as owner. |

The only thing outside the chain is `web/`, a one-page tool used once to deploy the two packages from a wallet.

## Try it yourself

### Read the record (no wallet needed)

1. Open the [registry](https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1).
2. Open [experiment 1](https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1:1) or
   [experiment 2](https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1:2). Each page shows the
   locked plan, every report with its block, the owner's notes and the verdict.
3. Press **Source** at the top of the page to read the deployed code. It is the same as `p/dokimi` and `r/dokimi` in
   this repo.

You can also ask the chain directly with `gnokey`, the Gno command-line tool:

```sh
gnokey query -remote "https://rpc.onyx.testnets.gno.land" \
  -data "gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1.Status(1)" vm/qeval
# ("met" string)

gnokey query -remote "https://rpc.onyx.testnets.gno.land" \
  -data "gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1.Status(2)" vm/qeval
# ("inconclusive" string)
```

`Matches` checks a plan you were shown against the one that was locked. This call returns `(true bool)` for
experiment 2, and `(false bool)` if you change a single character, for example the target from `30` to `20`:

```sh
gnokey query -remote "https://rpc.onyx.testnets.gno.land" -data 'gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1.Matches(2,"Problem-first vs product-first X post","A post that opens with the problem gets more link clicks per view than a post that opens with the product. Counts are read from X post analytics 72 hours after each post.","link clicks per view at 72h (X analytics)","Product-first post","Problem-first post","increase","30",300)' vm/qeval
```

### Run your own experiment (about five minutes)

1. Install the [Adena wallet](https://www.adena.app) and create an account.
2. Add the Onyx testnet to Adena as a custom network: chain ID `onyx-1`, RPC URL
   `https://rpc.onyx.testnets.gno.land`. If you prefer, open https://dokimi-pi.vercel.app/?net=onyx and press only the first
   two buttons, **Connect Adena** and **Switch to Onyx**, which add it for you. The other two buttons deploy the
   packages and are not needed.
3. Get free test GNOT for Onyx from the [faucet](https://faucet.gno.land).
4. Open the [registry](https://onyx.testnets.gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1), fill in
   **Lock a new plan** and approve the transaction in Adena. For a quick run use a target of `15` and a minimum
   sample of `3800`.
5. Your plan appears at the top of the list. Open it and use **Add a report** with control `4000` and `700`, and
   variant `4000` and `784`. The page now says the verdict would be **Target missed**, because the change is +12.00%
   and the plan asked for +15.00%.
6. Press **Close the experiment**. The verdict is stored and the report form disappears.

Things that should be refused, each with a plain message:

| Try this | The chain answers |
|---|---|
| Add a report to experiment 1 or 2, which you do not own | `only the owner can do this` |
| Report a total lower than your last one | `totals cannot go down` |
| Close an experiment that has no report | `add at least one report before closing` |

## What is in this repo

| Path | On-chain path | What it is |
|---|---|---|
| `p/dokimi` | `gno.land/p/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1` | Pure package with the rules: plan checks, the fingerprint and the verdict maths. No state, no coins. |
| `r/dokimi` | `gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1` | The registry realm: stores plans, reports, notes and verdicts, and renders the pages. |
| `r/backed` | `gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/backed/v1` | An example realm built on Dokimi: a board of claims that are marked as backed only when their experiment met its target. |

`web/` holds a one-page deployer that sends the packages to Onyx through the Adena wallet. `web/pack.py` rebuilds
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

### An example built on Dokimi

`r/backed` is a second realm that uses the first. It is a public board of claims. Each claim points at one Dokimi
experiment, and the board marks it as **Backed** only when that experiment was closed with its locked target met.
The board stores no verdicts. It asks the registry every time, so a claim can never look better than the record
behind it.

```go
import (
	core "gno.land/p/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1"
	registry "gno.land/r/g1v9mz7rtgkvwkw90ey6496h5fk6pj6cgyawkvft/dokimi/v1"
)

// Only the owner of an experiment can post a claim about it.
if registry.OwnerOf(experiment) != cur.Previous().Address() {
	panic("only the owner can post a claim about it")
}

// A claim is backed only by a "met" verdict.
backed := core.Outcome(registry.Status(experiment)) == core.Met
```

![The Backed board on the Onyx testnet, showing one backed claim and one that is not backed](docs/backed.png)

It is live on Onyx with one claim for each experiment on the record. The claim about experiment 1 shows as
**Backed**, because that verdict is "met". The claim about experiment 2 shows as **Not backed**, because that verdict
is "inconclusive". Both standings are read from the registry when the page is drawn.

It holds no coins. Other realms can call `IsBacked(id)` on it before acting on a claim.

## What Dokimi does not do

- **It does not check that reported numbers are true.** The owner types them in. Dokimi proves the plan was fixed
  first and that the totals were never lowered or rewritten. It cannot see your analytics.
- **It does not run a statistical significance test.** The verdict compares the measured change with the target
  and the sample size you promised. Choosing a sensible sample size is still your job.
- **It handles two versions and one metric.** Tests with more arms or several metrics are out of scope for now.
- **It does not fix the moment a test stops.** The plan locks the target and the minimum sample, but the owner
  still chooses when to send the last report and close. Once the minimum is reached, an owner could keep the test
  running and close at a moment when the numbers happen to look good. Every report is permanent and carries its
  block, so the pattern is visible, but nothing prevents it. A stopping rule in the plan, such as a fixed end date,
  would close this gap and is the next thing to add.
- **It cannot prove the test started after the plan was locked.** The chain shows that the plan came before the
  first report, and how long before. It cannot see when the test itself began, so someone could run a test, look at
  the result and only then lock a plan. Each experiment page states the gap so readers can judge: 4 minutes for
  experiment 1, which is a replay, and 4 days for experiment 2. For experiment 2 there is an outside check as well.
  The two X posts linked in its notes were created at 09:08 UTC on 30 Nov and 10:08 UTC on 1 Dec, both after the
  plan was locked at 08:38 UTC on 30 Nov. The creation time is encoded in each post's ID.

## Run the tests

You need the [Gno tools](https://docs.gno.land/builders/install) v1.8.0 or later, installed from source so that
`gno` can find its standard library. Run the commands from the root of this repo. The first run downloads the
standard packages the code imports, so it needs an internet connection.

```sh
gno test ./p/dokimi
gno test ./r/dokimi
gno test ./r/backed
gno lint ./p/dokimi ./r/dokimi ./r/backed
```

There are 20 tests for the rules package, 26 for the registry and 7 for the example realm. They cover the verdict maths at its limits, the
owner-only checks, the rule that totals cannot go down, a realm acting as owner, and escaping of user text on the
rendered pages.

## Licence

MIT. See [LICENSE](LICENSE).
