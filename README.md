# Calendar File Checkup

A planned local-first tool that helps people understand calendar files before importing them.

## Status
Planning stage. This repository contains documentation only; there is no working app or published release yet.

## Who it is for
People moving calendars between apps, volunteer organizers sharing schedules, and anyone confused by incorrect event times or duplicate imports.

## Planned first version
- Open an .ics file locally and show an understandable event summary.
- Explain missing or ambiguous time zones and dates.
- Flag duplicate event identifiers and malformed event fields.
- Provide a downloadable report without changing the original file.
- Include synthetic examples and automated tests.

## Design boundaries
Calendar contents should stay on the user's device. No account, analytics, or calendar-provider credentials are planned. Repairs must be previewed and explicitly chosen; never silently change event times. Full RFC compliance and compatibility with every calendar app are not promised.

## Existing work
Calendar validation already exists. Projects worth evaluating before implementation include [ical.js](https://github.com/kewisch/ical.js) and [icalendar-validator](https://github.com/faph/icalendar-validator). The intended focus here is approachable explanations and local inspection, not a claim of inventing calendar validation.

## Roadmap
1. Gather anonymized examples of import problems.
2. Choose a maintained parser and document supported checks.
3. Build a read-only prototype with synthetic fixtures.
4. Test accessibility, time zones, and recurrence edge cases.
5. Publish a release only after the documented checks work.

## Contributing
Ideas and reproducible examples are welcome through Issues. Use fictional events only; do not post private calendars, meeting links, credentials, or personal information. There are no adoption or impact claims at this stage.

## License
MIT. See LICENSE.
