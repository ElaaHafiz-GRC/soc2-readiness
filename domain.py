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


def baseline(rows):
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
            ok = (
                date.fromisoformat(a["Expires"]) >= date.today()
                and a["Review"] == "Accepted"
            )
            if ok:
                valid.add(i)
            label = (
                ("Current" if ok else "Expired")
                if a["Review"] == "Accepted"
                else a["Review"]
            )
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


def dashboard(title, caption, scope, group, flag, chart, series, guidance):
    buckets = {}
    for x in scope:
        k = group(x)
        item = buckets.setdefault(k, dict(name=k, ids=[], total=0))
        item["total"] += 1
        if flag(x):
            item["ids"].append(x["id"])
    return dict(
        title=title,
        caption=caption,
        buckets=sorted(buckets.values(), key=lambda b: -len(b["ids"])),
        chart=chart,
        series=series,
        guidance=guidance,
    )


forms["Evidence"]["Review"] = ["Submitted", "Accepted", "Returned"]
forms["Exceptions"] = {
    **link,
    "Due": "date",
    "Disposition": ["Open", "Retest", "Resolved"],
    "Action": "memo",
}
seed = [(*r, "Accepted") if r[0] == "Evidence" else r for r in seed]
seed.append(
    (
        "Exceptions",
        "Assignment delay",
        "Operations",
        "2",
        "2027-03-21",
        "Retest",
        "Inspect subsequent queue sample",
    )
)
for j, scope in enumerate(
    [
        "Payroll",
        "Support",
        "Billing",
        "Dispatch",
        "Identity hub",
        "Client portal",
        "Warehouse",
        "Reporting",
        "Finance",
        "Order desk",
        "Archives",
    ]
):
    for k, (_, name, owner, criterion, procedure, action, _) in enumerate(seed[:5]):
        i = len(seed) + 1
        n = j * 5 + k
        due = f"2027-0{1 + n % 6}-{10 + n % 17:02}"
        seed.append(
            (
                "Controls",
                scope + " / " + name,
                owner,
                criterion,
                procedure + " for " + scope,
                action,
                due,
            )
        )
        seed.append(
            (
                "Evidence",
                scope + " / " + criterion,
                owner,
                str(i),
                "Walkthrough record " + str(i) + " · " + procedure,
                "2025-01-15" if n % 11 == 0 else "2030-05-01",
                "Returned"
                if n % 13 == 0
                else "Submitted"
                if n % 7 == 0
                else "Accepted",
            )
        )
        if n % 6:
            seed.append(
                (
                    "Tests",
                    scope + " sample " + criterion,
                    "Assurance",
                    str(i),
                    "2025-10-15",
                    str(10 + n),
                    "1" if n % 4 == 0 else "0",
                    "Inspect sample register " + str(i),
                )
            )
        if n % 4 == 0:
            seed.append(
                (
                    "Exceptions",
                    scope + " follow-up",
                    owner,
                    str(i),
                    due,
                    "Open",
                    "Obtain revised evidence then independently retest",
                )
            )


def analyze(rows):
    summary = baseline([x for x in rows if x["kind"] != "Exceptions"])
    controls = {x["id"]: x for x in rows if x["kind"] == "Controls"}
    issues = set()
    for x in rows:
        if x["kind"] != "Exceptions":
            continue
        a = x["data"]
        i = int(a["Control ID"])
        if i not in controls:
            raise ValueError("Link an existing control")
        closed = a["Disposition"] == "Resolved"
        if not closed:
            issues.add(i)
        x.update(
            label=a["Disposition"],
            note=f"Control #{i} · " + a["Due"],
            score=0 if closed else 95,
        )
    for i, c in controls.items():
        c["note"] += " · Due " + c["data"]["Due"]
        if i in issues:
            c["note"] += " · Open exception"
            if c["label"] == "Ready":
                c.update(label="Exception", score=95)
    summary["Ready for review"] = (
        str(sum(x["label"] == "Ready" for x in controls.values()))
        + "/"
        + str(len(controls))
    )
    summary.pop("Untested")
    summary["Controls with exceptions"] = len(issues)
    return summary


def insight(rows):
    from collections import Counter

    cs = [x for x in rows if x["kind"] == "Controls"]
    months = Counter(x["data"]["Due"][:7] for x in cs)
    return dashboard(
        "Readiness gaps",
        "Blocked scenarios / assessed scope by criterion",
        cs,
        lambda x: x["data"]["Criterion"],
        lambda x: x["label"] != "Ready",
        "Control deadlines · year-month",
        sorted(months.items()),
        "Return unsupported evidence to its owner. Confirm sample exceptions are addressed before marking a control ready.",
    )
