from datetime import date

title = "SOC 2 readiness"
accent = "#46469c"
base = {"Name": "text", "Owner": "text"}
link = {**base, "Control ID": (1, 999999)}
forms = {
    "Controls": {
        **base,
        "Criterion": "text",
        "Procedure": "memo",
        "Gap action": "text",
        "Due": "date",
    },
    "Evidence": {**link, "Excerpt": "memo", "Expires": "date"},
    "Tests": {
        **link,
        "Test date": "date",
        "Sample size": (1, 10000),
        "Exceptions": (0, 10000),
        "Workpaper": "memo",
    },
}
seed = [
    ("Controls", a, b, c, d, e, "2027-05-01")
    for a, b, c, d, e in [
        (
            "Logical access approval",
            "Identity",
            "CC6.1",
            "Match grants to approvals",
            "Request authorization records",
        ),
        (
            "Monitoring exceptions",
            "Operations",
            "CC7.2",
            "Inspect alert handling",
            "Resolve unassigned alerts",
        ),
        (
            "Change authorization",
            "Engineering",
            "CC8.1",
            "Sample release tickets",
            "Collect release register",
        ),
        (
            "Supplier oversight",
            "Procurement",
            "CC9.2",
            "Inspect review dates",
            "Refresh assurance report",
        ),
        (
            "Recovery testing",
            "Resilience",
            "A1.3",
            "Inspect exercises",
            "Schedule walkthrough",
        ),
    ]
]
seed += [
    ("Evidence", n, "Assurance", str(i), v, expiry)
    for i, n, v, expiry in [
        (1, "Approval log", "12 grants with approvals", "2030-04-01"),
        (2, "Alert summary", "Two late assignments", "2030-06-01"),
        (4, "Supplier attestation", "Historical review", "2024-01-01"),
        (5, "Exercise log", "One tabletop completed", "2030-01-01"),
    ]
]
seed += [
    ("Tests", "Grant sample", "Assurance", "1", "2026-02-15", "12", "0", "All matched"),
    (
        "Tests",
        "Queue review",
        "Assurance",
        "2",
        "2026-02-16",
        "20",
        "2",
        "Two late assignments",
    ),
]


def analyze(rows):
    controls = {x["id"]: x for x in rows if x["kind"] == "Controls"}
    valid = set()
    latest = {}
    for x in rows:
        a = x["data"]
        if x["kind"] == "Controls":
            continue
        i = int(a["Control ID"])
        if i not in controls:
            raise ValueError("Unknown control ID")
        if x["kind"] == "Evidence":
            ok = date.fromisoformat(a["Expires"]) >= date.today()
            if ok:
                valid.add(i)
            label = "Current" if ok else "Expired"
        else:
            if int(a["Exceptions"]) > int(a["Sample size"]):
                raise ValueError("Exceptions exceed sample")
            if date.fromisoformat(a["Test date"]) > date.today():
                raise ValueError("Future test")
            ok = int(a["Exceptions"]) == 0
            label = "Passed" if ok else "Failed"
            latest[i] = max(
                latest.get(i, ("", 0, False)), (a["Test date"], x["id"], ok)
            )
        x.update(
            label=label,
            score=0 if ok else 100,
            note=f"Control #{i} · " + controls[i]["data"]["Criterion"],
        )
    for i, x in controls.items():
        a = x["data"]
        label = (
            "Evidence gap"
            if i not in valid
            else "Untested"
            if i not in latest
            else "Ready"
            if latest[i][2]
            else "Failed"
        )
        x.update(
            label=label,
            score={"Evidence gap": 90, "Failed": 100, "Untested": 60, "Ready": 0}[
                label
            ],
            note=a["Criterion"] + " · " + a["Gap action"],
        )
    ready = sum(x["label"] == "Ready" for x in controls.values())
    return {
        "Ready for review": f"{ready}/{len(controls)}",
        "Evidence gaps": len(controls) - len(valid),
        "Latest tests failed": sum(not t[2] for t in latest.values()),
        "Untested": len(controls) - len(latest),
    }
