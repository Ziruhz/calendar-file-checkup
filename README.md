# Calendar File Checkup

Inspect calendar exports before importing them. A local, read-only Python command-line tool with plain-language findings.

## Status

Version 0.1.0: experimental first implementation. Source installation is supported; no package-registry release is published. There is no independent security audit, adoption claim, or standards-certification claim.

## Install and try

Requires Python 3.10 or newer. In an isolated Python environment:

```sh
git clone https://github.com/Ziruhz/calendar-file-checkup.git
cd calendar-file-checkup
python -m pip install .
python -m calendar_file_checkup review.ics
```

The fictional example intentionally produces a warning and exit code 1.

```sh
python -m calendar_file_checkup review.ics --json --output report.json
```

The output must be a new file. Existing files, including the input, are never overwritten.

## What it checks

Missing event identifiers and timestamps, unresolved start time zones, duplicate event identities, inconsistent start/end dates, repeated core properties, and parser errors. Recurrence overrides are distinguished by UID plus RECURRENCE-ID.

Reports contain positions, finding codes, and explanations. They omit titles, identifiers, attendees, URLs, locations, and event dates. Metadata such as counts and positions remains; review reports before sharing.

## Limits

Not full RFC 5545 validation. Recurrence rules are not expanded or semantically validated. No repair, cross-calendar conflict detection, time-zone conversion, or calendar-provider integration. Scheduling METHOD rules are not fully validated. Report event numbers follow file order.

Inputs must be UTF-8 (a UTF-8 BOM is accepted), at most 5 MiB. At most 10,000 events and 32 component nesting levels are supported. Only the first 1,000 findings are displayed, but total findings and warning counts include all detected findings. A clean report is not a guarantee.

## Exit codes

- 0: inspection completed with no warnings (informational findings may remain).
- 1: inspection completed with warnings.
- 2: input, parsing, or output error; inspection did not complete.

The tool makes no network requests. Installing dependencies requires internet access. Files are read into memory; nothing is uploaded or automatically modified.

## Python API

```python
from calendar_file_checkup import inspect_calendar

from pathlib import Path
report = inspect_calendar(Path("review.ics").read_bytes())
```

Reports have `schema_version: 1`. This is an experimental API; review release notes before upgrading.

## Test

```sh
python -m unittest discover -s . -v
```

Tests cover synthetic valid and malformed inputs, privacy-conscious reporting, and output overwrite prevention. The initial suite passed locally and in GitHub Actions on Windows and Linux with Python 3.10 and 3.14. See the Actions tab for results on later commits.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md). Helpful next work: compatibility fixtures using fictional data, clearer error explanations, and feedback from people who regularly import these files. Open an issue before substantial changes. No private files, invented usage metrics, or artificial contributions.

## Prior art and references

- [icalendar parser](https://github.com/collective/icalendar)
- [RFC 5545](https://www.rfc-editor.org/rfc/rfc5545)
- [ical.js](https://github.com/kewisch/ical.js): another established calendar library.

## License

MIT. See [LICENSE](LICENSE).

## Project documents

- [Release notes](CHANGELOG.md)
- [Roadmap and feedback](ROADMAP.md)
- [Security and privacy](SECURITY.md)
