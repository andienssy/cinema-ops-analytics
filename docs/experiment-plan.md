# Experiment plan: reconciliation view pilot

## Hypothesis
If managers see a daily reconciliation view with drill-down, orphan sales are found and attached the same day, and the orphan rate falls over time.

## Why not a classic A/B test
Orphan sales are rare: about 2.1 per outlet per week in the synthetic data. At that rate an A/B test needs many months to show a significant difference. A staged rollout with control outlets gives a clearer signal sooner.

## Design
- **Pilot:** Outlet A for four weeks. **Controls:** Outlets B and C, unchanged.
- **Method:** difference-in-differences on the weekly orphan rate, comparing the pilot to the controls against their own earlier weeks.
- **Primary metric:** orphan sales found but unresolved after 24 hours.
- **Secondary metrics:** manager time to close the day (short timed observation), number of exceptions resolved in the view.
- **Guardrail:** time to complete a sale must not rise.

## Decision rule
Expand to all outlets if the pilot shows fewer unresolved exceptions than controls and managers report that the view saves time. Otherwise, interview the managers and revise R2 and R4 before expanding.

## Caveat
These numbers are synthetic. The plan shows the method, and real baselines must replace the synthetic ones.
