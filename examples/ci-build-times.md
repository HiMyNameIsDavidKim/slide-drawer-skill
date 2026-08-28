# CI build times: where the twelve minutes went

Platform team · Q3 review

## Background

Every deploy in the twelve product repositories waits on the same CI pipeline.
Over Q2 the median run drifted from just under seven minutes to twelve, and the
complaint that reached us was not about any single slow job — it was that
shipping a one-line fix had stopped feeling like a small act.

We spent six weeks measuring the pipeline rather than guessing at it. This is
what the measurements showed and what we changed.

## Method

We instrumented all four stages on every run for two weeks before touching
anything, across all twelve repositories. That gave 3,140 runs. All figures
below are p50 unless stated otherwise; p95 is noted where the two diverge in a
way that changes the conclusion.

We deliberately did not optimise anything during the measurement window. An
earlier attempt in Q1 had tuned three things at once and left us unable to say
which one helped.

## Where the time went

The pipeline has four stages, and they are not close to each other in cost.

| Stage | p50 | Share |
|---|---|---|
| install | 8m 30s | 71% |
| build | 1m 40s | 14% |
| test | 1m 20s | 11% |
| publish | 0m 30s | 4% |

Install dominates. It restores dependencies for twelve workspaces, and it was
missing its cache on roughly two runs out of three — a 31% hit rate over the
measurement window. When the cache misses, the stage reinstalls every workspace
from the registry, which is where the eight and a half minutes come from.

The other three stages are behaving. Build already does incremental compilation
and only recompiles what changed. Test is sharded four ways and the shards
finish within twenty seconds of each other. Publish is mostly network wait on
artifact upload, and its p95 of 1m 10s is upload variance, not our code.

So there was one problem, not four. That mattered for what we did next.

## Why the cache kept missing

The cache key was a hash of the lockfile.

There is one lockfile at the root of the monorepo. It covers all twelve
workspaces. Any change to any dependency in any workspace rewrites it — so a
version bump in the internal logging package invalidated the install cache for
the eleven workspaces that had nothing to do with logging.

The rate of lockfile churn explains the hit rate almost exactly. Over the
measurement window the lockfile changed on 68% of runs. The cache hit rate was
31%. Those two numbers are the same fact stated twice.

The lockfile was never the right cache key. It is a document about the
repository; the cache needs a key about the workspace.

## What we changed

We replaced the key with a hash of the resolved dependency list for each
workspace — the actual set of packages that workspace pulls in, with versions,
after resolution. A change in the logging package now invalidates the cache for
the workspaces that depend on logging, and for no others.

The rollout ran in four steps:

1. Landed the new key behind a flag on one repository, with the old key still
   populating its cache so a rollback would be warm.
2. Measured hit rate for two weeks on that one repository. It settled at 91%,
   close enough to the 93% ceiling implied by genuine dependency churn.
3. Rolled out to the remaining eleven repositories over three days, two or three
   at a time.
4. Added a p50 gate at six minutes. The pipeline fails the weekly health check
   if the median crosses it, which stops this from drifting back unnoticed.

Step 4 is the part that is easy to skip and the part that keeps the result.

## Result

Six weeks after the rollout, measured over 2,890 runs:

- p50 run time: **4m 40s**, from 12m 00s
- install cache hit rate: **93%**, from 31%
- install p50: **1m 10s**, from 8m 30s
- p95 run time: 7m 20s, from 19m 50s

The other three stages were not touched and did not move.

## What we would tell another team

Measure before changing anything, and measure one thing at a time. Our Q1
attempt failed not because the changes were wrong but because we could not
attribute the outcome to any of them.

Look for the stage that dominates before optimising the one that annoys you.
Test was the stage engineers complained about, because it is the stage whose
failures they read. It was 11% of the run.

A cache key is a claim about what invalidates the work. If the key is coarser
than the work, the cache will miss in proportion to how much coarser it is —
and that ratio is measurable before you change anything.
