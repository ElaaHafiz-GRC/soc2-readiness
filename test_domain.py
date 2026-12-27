from datetime import date
import domain as d


def test_expired_evidence():
    rows = [
        dict(id=i, kind=k, data=dict(zip(d.forms[k], vals)))
        for i, (k, *vals) in enumerate(d.seed, 1)
    ]
    rows[5]["data"]["Expires"] = "2000-01-01"
    d.analyze(rows)
    assert rows[0]["label"] == "Evidence gap"
    rows[5]["data"]["Expires"] = "2099-01-01"
    d.analyze(rows)
    assert rows[0]["label"] == "Ready" and rows[1]["label"] == "Failed"
