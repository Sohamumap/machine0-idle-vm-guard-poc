from guard import plan, forecast, execute
idle = [{"cpu": 1.0, "net_kbps": 2.0}] * 60
busy = [{"cpu": 40.0, "net_kbps": 900.0}] * 60
quiet_ssh = [{"cpu": 0.5, "net_kbps": 1.0, "ssh_sessions": 1}] * 60
rates = {"gpu-a10": 0.0125, "cpu-4x": 0.0012}  # dollars per minute, made up
vms = [{"name": "train-box", "profile": "gpu-a10", "state": "running", "samples": idle},
       {"name": "api-dev", "profile": "cpu-4x", "state": "running", "samples": busy},
       {"name": "notebook", "profile": "gpu-a10", "state": "running", "samples": quiet_ssh},
       {"name": "demo-server", "profile": "cpu-4x", "state": "running", "samples": idle, "tags": ["keep-alive"]}]
acts = plan(vms, 0, rates)
for a in acts:
    print(f"{a['vm']:12} {a['action']:19} {a['why']}" + (f"  saves ${a['saves_per_hour']}/h" if 'saves_per_hour' in a else ""))
print("\nBefore:", forecast(180.0, vms, rates, 60 * 24 * 10, 300))
class FakeAPI:
    def snapshot(self, n): return f"snap-{n}-001"
    def stop(self, n): [v.update(state="stopped") for v in vms if v["name"] == n]
print("\nExecuted:", execute(acts, FakeAPI()))
print("After: ", forecast(180.0, vms, rates, 60 * 24 * 10, 300))
