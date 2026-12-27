# SOC 2 readiness workpapers

## Business question

Why does an operating exception still matter after a successful retest?

## Walkthrough

Open control 2. Compare Type I with Type II. Request and accept a revised evidence reference. Record remediation and attempt 21 exceptions in a sample of 20. Correct the sample, record a clean result and resolve separately. Compare the original two exceptions with the current conclusion.

## Decision logic

Sixty assessment scenarios and four supplemental walkthroughs cover nine illustrative references. Design is assumed suitable on the original fixtures until reviewed. Type I is an as-of design exercise. Type II adds the latest in-period operating test. Both require accepted evidence current on 30 June 2026 and no open exception. The observation window starts 1 July 2025. Readiness uses the selected scope. All failed samples include historical failures even if a later test passes. Latest-failure and exception metrics count distinct affected controls across the full population.

## Challenge the conclusion

Sample selection and test observations are reviewer inputs. This lab does not draw a statistically representative population or issue an independent SOC report. A request reference is a simulated artifact identifier.

## References

[AICPA Trust Services Criteria](https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022) · [SOC 2 identifier examples in Microsoft’s implementation catalog](https://learn.microsoft.com/en-us/azure/governance/policy/samples/soc-2)

References identify relevant subject matter. The policy thresholds, scoring weights, record associations and scenarios are original illustrations. They do not constitute framework equivalence or an assurance opinion.

## Reproduce

Run the [setup and tests](README.md). [Workspace implementation](workspace.tsx) · [Persistent register logic](domain.py) · [Scenario assertions](scenario_test.py) · [Example deliverable](case-report.pdf)
