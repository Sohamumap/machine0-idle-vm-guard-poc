# Idle VM guard with snapshot-then-stop

**An independent proof of concept for machine0, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with machine0. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

machine0 offers cloud machines, including GPU machines, billed by the minute, with machine profiles and snapshots so developers and agents can spin up compute quickly.

## The problem I think you face

Per-minute billing is only cheap if machines get turned off. People forget a GPU box after an experiment, and agents that launch machines are even worse at cleaning up. The obvious fix, auto-stopping idle machines, is risky: stop the wrong one and you lose someone's work or kill a quiet SSH session. Users also want to know early when the month's bill is heading past their budget.

## What this proof of concept does

- Decides a machine is idle only when CPU, network and SSH sessions have all been quiet for a full window, never on a short gap.
- Plans snapshot-then-stop for idle machines and never stops one if the snapshot fails.
- Respects a keep-alive tag for machines that must stay up.
- Forecasts the month's spend from the current burn rate and shows how much the plan saves against the user's budget.

## How it works

```mermaid
flowchart TD
    A[Per-minute metrics for each running VM] --> B{Protected by keep-alive tag?}
    B -->|yes| S[Skip]
    B -->|no| C{CPU, network and SSH quiet for the whole window?}
    C -->|no| K[Keep running]
    C -->|yes| D[Take snapshot]
    D --> E{Snapshot OK?}
    E -->|no| K2[Leave running and alert]
    E -->|yes| F[Stop VM]
    F --> G[Recompute burn rate and month forecast]
    G --> H{Over budget?}
    H -->|yes| I[Notify owner]
    H -->|no| J[Done]
```

## Architecture

```mermaid
flowchart LR
    MET[(Metrics per minute)] --> PL[guard.plan]
    RT[(Profile rates)] --> PL
    PL --> EX[guard.execute]
    EX --> API[machine0 API: snapshot, stop]
    PL --> FC[guard.forecast]
    FC --> UI[Dashboard / email alert]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
train-box    snapshot_then_stop  idle for last 30 min  saves $0.75/h
api-dev      keep                active
notebook     keep                active
demo-server  skip                protected by tag

Before: {'burn_per_hour': 1.64, 'projected': 574.56, 'budget': 300, 'over_budget': True}

Executed: [('train-box', 'stopped, snapshot snap-train-box-001')]
After:  {'burn_per_hour': 0.89, 'projected': 394.56, 'budget': 300, 'over_budget': True}
```

## What's in the repo

| File | What it does |
|---|---|
| `guard.py` | Idle detection, planning, safe execution and budget forecast |
| `demo.py` | Four machines: one stopped, one busy, one with an SSH session, one protected |
| `tests/` | Tests for idleness, SSH, tags, snapshot safety and forecasting |

## What I inferred, and the limits

I inferred this from machine0's per-minute billing, profiles and snapshots. I don't know whether you already offer auto-stop. The thresholds and prices here are made up; a real version would read your actual metrics and let users set their own windows.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
