import { useState } from "react";
import {
  Shell,
  Stats,
  useLab,
  Queue,
  Facts,
  Choose,
  Input,
  Badge,
  Bar,
  Props,
  Row,
} from "./lab";
const extra: Row[] = [
  [
    "New account authorization",
    "CC6.2",
    "Match account creation dates to authorized requests",
  ],
  [
    "Quarterly entitlement changes",
    "CC6.3",
    "Compare role changes to manager approvals",
  ],
  [
    "Transfer safeguards",
    "CC6.7",
    "Inspect approval and protection of outbound files",
  ],
  [
    "Exposure monitoring",
    "CC7.1",
    "Inspect periodic configuration reviews and follow-up",
  ],
].map(([Name, Criterion, Procedure], i) => ({
  id: 900001 + i,
  kind: "Controls",
  data: {
    Name,
    Criterion,
    Procedure,
    Owner: "Platform assurance",
    Due: "2026-06-30",
    "Gap action": "Request walkthrough and dated population",
  },
  label: "",
  score: 0,
  note: "",
}));
const end = "2026-06-30",
  start = "2025-07-01";
export default function Audit(p: Props) {
  const lab = useLab(2),
    { id, get, update } = lab,
    [type, T] = useState("Type II"),
    [page, P] = useState("Workpaper"),
    [criterion, C] = useState(""),
    [ref, R] = useState(""),
    [size, S] = useState("20"),
    [exceptions, X] = useState("0"),
    [method, M] = useState("Systematic"),
    [notes, N] = useState("");
  const cs = [...p.rows.filter((x) => x.kind === "Controls"), ...extra].map(
    (c) => {
      const a = c.data,
        b = get(c.id),
        linked = p.rows.filter((x) => +x.data["Control ID"] === c.id);
      const ev = linked.filter(
        (x) =>
          x.kind === "Evidence" &&
          x.data.Review === "Accepted" &&
          x.data.Expires >= end,
      );
      const tests = linked
        .filter(
          (x) =>
            x.kind === "Tests" &&
            x.data["Test date"] >= start &&
            x.data["Test date"] <= end,
        )
        .sort(
          (a, b) =>
            b.data["Test date"].localeCompare(a.data["Test date"]) ||
            b.id - a.id,
        );
      const first = tests[0]?.data,
        design = b.design || (c.id > 900000 ? "Unassessed" : "Suitable"),
        evidence = b.evidence || (ev.length ? "Accepted" : "Requested");
      const result =
        b.result ||
        (first ? (+first.Exceptions ? "Failed" : "Passed") : "Untested");
      const issue =
        b.issue ||
        (linked.some(
          (x) => x.kind === "Exceptions" && x.data.Disposition !== "Resolved",
        ) || tests.some((x) => +x.data.Exceptions)
          ? "Open"
          : "None");
      const status =
        design !== "Suitable"
          ? "Design gap"
          : evidence !== "Accepted"
            ? "Evidence gap"
            : type === "Type II" && result !== "Passed"
              ? result
              : issue === "Open"
                ? "Exception"
                : "Ready";
      return {
        a,
        b,
        first,
        tests,
        linked,
        issue,
        evidence,
        design,
        result,
        criterion: a.Criterion,
        name: a.Name,
        id: c.id,
        status,
        rank: status === "Ready" ? 0 : result === "Failed" ? 100 : 80,
        meta: a.Criterion + " · " + a.Owner + " · " + issue + " exception",
      };
    },
  );
  const x = cs.find((c) => c.id === id)!,
    { a, b, first } = x;
  const scoped = cs.filter((c) => !criterion || criterion === c.criterion),
    tested = cs.reduce((n, c) => n + c.tests.length + Number(c.b.runs || 0), 0),
    failed = cs.reduce(
      (n, c) =>
        n +
        c.tests.filter((t) => +t.data.Exceptions).length +
        Number(c.b.failures || 0),
      0,
    );
  const ready = scoped.filter((c) => c.status === "Ready").length;
  const scope = type === "Type II" ? start + " to " + end : "As of " + end;
  const data = {
    Control: "#" + id + " · " + a.Name,
    Criterion: a.Criterion,
    Owner: a.Owner,
    Scope: "Northstar services · " + scope,
    Approach: type,
    Design: x.design,
    "Evidence request": x.evidence,
    "Evidence reference":
      b.ref ||
      x.linked
        .filter((y) => y.kind === "Evidence")
        .map(
          (y) => y.data.Name + " · " + y.data.Review + " · " + y.data.Expires,
        )
        .join(", ") ||
      "Missing",
    Procedure: a.Procedure,
    "Original workpaper": first
      ? first.Workpaper +
        " / " +
        first.Exceptions +
        " exceptions in " +
        first["Sample size"]
      : "No eligible test",
    Sample: b.sample || "See original workpaper",
    Test: x.result,
    Finding: x.issue,
    Response: b.response || a["Gap action"],
    Conclusion: x.status,
    "Scoped readiness":
      ready + "/" + scoped.length + " · " + (criterion || "All criteria"),
    "All failed samples": failed + "/" + tested,
  };
  function run() {
    if (
      type !== "Type II" ||
      x.design !== "Suitable" ||
      x.evidence !== "Accepted"
    )
      return lab.fail(
        "Select Type II with accepted evidence and suitable design.",
      );
    if (
      !/^\d+$/.test(size) ||
      !/^\d+$/.test(exceptions) ||
      +size < 1 ||
      +size > 1000 ||
      +exceptions > +size ||
      !notes.trim()
    )
      return lab.fail(
        "Document results, select 1–1000 items and keep exceptions within the sample.",
      );
    const sample =
      method + " · " + exceptions + " of " + size + " exceptions · " + notes;
    update(
      id,
      {
        result: +exceptions ? "Failed" : "Passed",
        issue: +exceptions ? "Open" : x.issue,
        sample,
        runs: String(+(b.runs || 0) + 1),
        failures: String(+(b.failures || 0) + Number(+exceptions > 0)),
      },
      "#" + id + " " + sample,
    );
  }
  return (
    <Shell
      {...p}
      lab={lab}
      title="Audit workpapers"
      area="assurance"
      record={data}
      report="Readiness workpaper"
      guide="Inspect control 2. Compare Type I design with Type II sampling. Document remediation, select a fresh sample, retest and resolve the exception separately. The original failure remains in the test denominator."
    >
      <article className="scope">
        <section>
          <div>
            <strong>NORTHSTAR SERVICES · SECURITY + AVAILABILITY</strong>
            <h2>{scope}</h2>
          </div>
          <div className="tools3">
            {["Type I", "Type II"].map((k) => (
              <button aria-pressed={type === k} key={k} onClick={() => T(k)}>
                {k}
              </button>
            ))}
          </div>
        </section>
        <p>
          {type === "Type I"
            ? "Point-in-time design review. Operating samples are excluded from the readiness gate."
            : "Period review. Require a suitable design, accepted evidence, passing test and no open exception."}{" "}
          Internal exercise only.
        </p>
      </article>
      <Stats
        items={[
          [
            "Ready scenarios",
            ready + "/" + scoped.length,
            criterion || "All criteria",
          ],
          ["Failed samples", failed + "/" + tested, "All period tests"],
          [
            "Latest test failed",
            cs.filter((c) => c.result === "Failed").length + "/" + cs.length,
            "All controls",
          ],
          [
            "Open exceptions",
            cs.filter((c) => c.issue === "Open").length + "/" + cs.length,
            "Controls affected",
          ],
        ]}
      />
      <div className="trio">
        <article>
          <h2>Criteria index</h2>
          <p>Blocked / total · select to scope</p>
          {[...new Set(cs.map((c) => c.criterion))].map((k) => {
            const group = cs.filter((t) => t.criterion === k);
            return (
              <Bar
                key={k}
                label={k}
                total={group.length}
                value={group.filter((t) => t.status !== "Ready").length}
                pressed={criterion === k}
                on={() => {
                  C(k === criterion ? "" : k);
                  lab.select(group[0].id);
                  N("");
                  R("");
                }}
              />
            );
          })}
          <small>
            60 register records plus four supplementary walkthroughs. Design
            suitability for the original fixtures is assumed until challenged.
          </small>
        </article>
        <article id="inspect" tabIndex={-1}>
          <section>
            <h2>{data.Control}</h2>
            <Badge text={x.status} />
          </section>
          <p>
            {x.criterion} · {a.Owner} · Target {a.Due}
          </p>
          <div className="notice">{a.Procedure}</div>
          <nav className="labnav">
            {["Workpaper", "Evidence", "Testing"].map((t) => (
              <button key={t} aria-pressed={page === t} onClick={() => P(t)}>
                {t}
              </button>
            ))}
          </nav>
          {page === "Workpaper" ? (
            <>
              <Choose
                name="Control design"
                options={["Unassessed", "Suitable", "Deficient"]}
                value={x.design}
                on={(s) => update(id, { design: s }, "#" + id + " design " + s)}
              />
              <Facts
                data={{
                  Evidence: x.evidence,
                  Original: data["Original workpaper"],
                  Latest: x.result,
                  Sample: data.Sample,
                  Exception: x.issue,
                  Response: data.Response,
                }}
              />
              <p>
                One failed sample remains in test history even after a passing
                retest. Readiness counts each control once.
              </p>
            </>
          ) : page === "Evidence" ? (
            <>
              <p>{data["Evidence reference"]}</p>
              <Input name="Request or artifact reference" value={ref} on={R} />
              <div className="tools3">
                {["Requested", "Accepted", "Returned"].map((s) => (
                  <button
                    key={s}
                    onClick={() =>
                      ref.trim()
                        ? update(
                            id,
                            { ref, evidence: s, result: "Untested" },
                            "#" + id + " " + s + " " + ref,
                          )
                        : lab.fail(
                            "Enter a reference before changing evidence.",
                          )
                    }
                  >
                    {s}
                  </button>
                ))}
              </div>
              <p>{x.evidence} · A change requires fresh testing.</p>
            </>
          ) : (
            <>
              <Choose
                name="Selection"
                value={method}
                options={["Systematic", "Random", "Risk targeted"]}
                on={M}
              />
              <div className="pair">
                <Input name="Sample size" value={size} on={S} />
                <Input name="Exceptions found" value={exceptions} on={X} />
              </div>
              <Input name="Workpaper note" value={notes} on={N} />
              <div className="tools3">
                <button
                  onClick={() =>
                    notes.trim()
                      ? update(
                          id,
                          {
                            response: notes,
                            result: "Untested",
                            issue: "Open",
                          },
                          "#" + id + " remediation " + notes,
                        )
                      : lab.fail("Enter remediation notes.")
                  }
                >
                  Record remediation
                </button>
                <button className="go" onClick={run}>
                  Run sample
                </button>
                <button
                  onClick={() =>
                    x.issue === "Open" &&
                    b.response &&
                    x.result === "Passed" &&
                    x.evidence === "Accepted"
                      ? update(
                          id,
                          { issue: "Resolved" },
                          "#" + id + " resolved after retest",
                        )
                      : lab.fail(
                          "Document remediation and a clean retest before resolution.",
                        )
                  }
                >
                  Resolve exception
                </button>
              </div>
              <Facts
                data={{
                  Test: x.result,
                  Exception: x.issue,
                  Sample: data.Sample,
                }}
              />
            </>
          )}
        </article>
        <Queue
          title="Controls"
          list={scoped}
          id={id}
          select={(i) => {
            lab.select(i);
            N("");
            R("");
            lab.fail("");
          }}
        />
      </div>
    </Shell>
  );
}
