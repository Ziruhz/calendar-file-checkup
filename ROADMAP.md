# Roadmap

## Next milestone: clearer calendar import diagnostics

- Add synthetic VTIMEZONE fixtures from at least two calendar exporters, including daylight-saving boundaries. Acceptance: documented expected behavior, no private appointments, tests for resolved and unresolved zones.
- Distinguish missing UTC designators from explicitly UTC-offset timezone definitions in DTSTAMP. Acceptance: RFC references and regression tests before changing validation.
- Improve parse-error categories without echoing private properties into reports.
- Evaluate a recurrence expansion library separately; bound date ranges and occurrence counts before enabling expansion.

## Feedback wanted

Does the report explain which event needs review without exposing its title? Which export problem would be most useful to explain next? Use fictional examples only.

## Deferred

Automatic repairs, provider credentials, uploads, hosted processing, and broad compliance claims. Changes to an original calendar always require explicit user choice.

## Maintenance

Reproduce a reported problem, add a failing synthetic regression test, fix the smallest relevant behavior, and rerun CI before release. No usage tracking is installed. Adoption must be established from real voluntary feedback or publicly verifiable downstream usage.

