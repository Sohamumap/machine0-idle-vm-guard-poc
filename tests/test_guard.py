from guard import is_idle, plan, forecast, execute
IDLE = [{"cpu": 1, "net_kbps": 1}] * 30

def test_idle_and_busy():
    assert is_idle(IDLE)
    assert not is_idle(IDLE[:-1] + [{"cpu": 50, "net_kbps": 1}])
    assert not is_idle(IDLE[:10])

def test_ssh_counts_as_active():
    assert not is_idle([{"cpu": 0, "net_kbps": 0, "ssh_sessions": 1}] * 30)

def test_protected_tag():
    a = plan([{"name": "x", "profile": "p", "state": "running", "samples": IDLE, "tags": ["keep-alive"]}], 0, {"p": 1})
    assert a[0]["action"] == "skip"

def test_no_stop_without_snapshot():
    class API:
        stopped = []
        def snapshot(self, n): return None
        def stop(self, n): self.stopped.append(n)
    api = API()
    r = execute([{"vm": "x", "action": "snapshot_then_stop"}], api)
    assert api.stopped == [] and "left running" in r[0][1]

def test_forecast():
    f = forecast(10, [{"profile": "p", "state": "running"}], {"p": 0.5}, 100, 50)
    assert f["projected"] == 60 and f["over_budget"]
