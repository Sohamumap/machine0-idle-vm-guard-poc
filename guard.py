"""Idle VM guard for per-minute-billed cloud machines.

Looks at recent per-minute metrics for each VM, decides whether it is idle, and plans a
snapshot-then-stop so the user stops paying for a machine nobody is using, without losing
state. Also forecasts the month's bill against the user's budget."""

def is_idle(samples, cpu_max=5.0, net_max_kbps=20.0, minutes=30):
    recent = samples[-minutes:]
    if len(recent) < minutes:
        return False
    busy = [s for s in recent if s["cpu"] > cpu_max or s["net_kbps"] > net_max_kbps or s.get("ssh_sessions", 0) > 0]
    return not busy


def plan(vms, now_min, rates, protect_tag="keep-alive"):
    actions = []
    for vm in vms:
        if protect_tag in vm.get("tags", []):
            actions.append({"vm": vm["name"], "action": "skip", "why": "protected by tag"}); continue
        if vm["state"] != "running":
            continue
        if is_idle(vm["samples"], minutes=vm.get("idle_minutes", 30)):
            rate = rates[vm["profile"]]
            actions.append({"vm": vm["name"], "action": "snapshot_then_stop", "saves_per_hour": round(rate * 60, 2),
                            "why": f"idle for last {vm.get('idle_minutes', 30)} min"})
        else:
            actions.append({"vm": vm["name"], "action": "keep", "why": "active"})
    return actions


def forecast(spent, vms, rates, minutes_left, budget):
    burn = sum(rates[v["profile"]] for v in vms if v["state"] == "running")
    projected = spent + burn * minutes_left
    return {"burn_per_hour": round(burn * 60, 2), "projected": round(projected, 2), "budget": budget,
            "over_budget": projected > budget}


def execute(actions, api):
    """api must offer snapshot(name) -> id and stop(name). Never stops without a snapshot."""
    done = []
    for a in actions:
        if a["action"] == "snapshot_then_stop":
            snap = api.snapshot(a["vm"])
            if not snap:
                done.append((a["vm"], "snapshot failed, left running")); continue
            api.stop(a["vm"]); done.append((a["vm"], f"stopped, snapshot {snap}"))
    return done
