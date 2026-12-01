"""Focused iCalendar checks using the maintained icalendar parser."""
from datetime import date, datetime
from icalendar import Calendar

MAX_BYTES = 5 * 1024 * 1024
MAX_EVENTS = 10000
MAX_FINDINGS = 1000

def inspect_calendar(data: bytes) -> dict:
    """Report selected problems without expanding recurrence or changing dates.

    Reports omit event titles, UIDs, attendees, URLs and locations.
    """
    if len(data) > MAX_BYTES:
        raise ValueError("File exceeds the 5 MiB limit.")
    text = data.decode("utf-8-sig")
    if "\x00" in text:
        raise ValueError("NUL bytes are unsupported.")
    # Validate balanced component envelopes before the permissive parser runs.
    stack = []
    roots = 0
    for line in text.splitlines():
        if line.startswith((" ", "\t")):
            continue  # folded continuation, not a new component marker
        upper = line.upper()
        if upper.startswith("BEGIN:"):
            name = upper[6:]
            if not stack:
                roots += 1
                if name != "VCALENDAR":
                    raise ValueError("Expected a VCALENDAR container.")
            stack.append(name)
            if len(stack) > 32:
                raise ValueError("Component nesting exceeds the supported limit.")
        elif upper.startswith("END:"):
            if not stack or stack.pop() != upper[4:]:
                raise ValueError("Mismatched calendar component boundaries.")
        elif line.strip() and not stack:
            raise ValueError("Content outside the calendar container.")
    if stack or roots != 1:
        raise ValueError("Expected one complete calendar container.")
    try:
        calendar = Calendar.from_ical(text)
    except Exception as exc:
        raise ValueError("Cannot parse calendar. Check its fields and formatting.") from exc
    findings, events, seen = [], [], set()
    total = 0
    warnings = 0

    def add(code, severity, event, message):
        nonlocal total, warnings
        total += 1
        warnings += severity == "warning"
        if len(findings) < MAX_FINDINGS:
            findings.append(dict(code=code, severity=severity, event=event, message=message))

    if str(calendar.get("VERSION", "")) != "2.0":
        add("version", "warning", None, "Expected VERSION:2.0.")
    if not calendar.get("PRODID"):
        add("missing-prodid", "warning", None, "Missing producer identifier.")
    for component in calendar.walk():
        if getattr(component, "errors", []):
            add("parse-error", "warning", None, "The parser reported an invalid property.")
    for index, event in enumerate(calendar.walk("VEVENT"), 1):
        if index > MAX_EVENTS:
            raise ValueError("Calendar exceeds the 10,000 event limit.")
        for key in ("UID", "DTSTAMP", "DTSTART", "DTEND", "RECURRENCE-ID", "DURATION"):
            if isinstance(event.get(key), list):
                add("repeated-property", "warning", index, f"{key} appears more than once.")
        uid = event.get("UID")
        recurrence_id = event.get("RECURRENCE-ID")
        if not uid:
            add("missing-uid", "warning", index, "Event has no identifier.")
        elif not isinstance(uid, list):
            # Recurrence overrides legitimately share their series UID.
            identity = (str(uid), str(recurrence_id) if recurrence_id else None)
            if identity in seen:
                add("duplicate-identity", "warning", index,
                    "Another event has the same identifier and recurrence instance.")
            seen.add(identity)
        stamp = event.get("DTSTAMP")
        stamp_dt = getattr(stamp, "dt", None)
        if not isinstance(stamp_dt, datetime):
            add("missing-or-invalid-stamp", "warning", index, "Missing or invalid DTSTAMP.")
        elif stamp_dt.utcoffset() is None or stamp_dt.utcoffset().total_seconds() != 0:
            add("non-utc-stamp", "warning", index, "DTSTAMP should be a UTC date-time.")
        start_prop = event.get("DTSTART")
        start = getattr(start_prop, "dt", None)
        end = getattr(event.get("DTEND"), "dt", None)
        kind = "unknown"
        if isinstance(start, datetime):
            kind = "timed"
            if start.tzinfo is None:
                add("floating-time", "warning", index,
                    "Start has no resolved time zone; it may display differently between devices.")
        elif isinstance(start, date):
            kind = "all-day"
        elif start_prop is not None or calendar.get("METHOD") is None:
            add("missing-or-invalid-start", "warning", index, "Missing or invalid DTSTART.")
        else:
            add("method-without-start", "info", index,
                "Scheduling message without DTSTART; method-specific validation is not implemented.")
        if start is not None and end is not None:
            if type(start) is not type(end):
                add("date-type-mismatch", "warning", index, "Start and end use different date types.")
            else:
                try:
                    if end <= start:
                        add("end-order", "warning", index, "End must be later than start.")
                except TypeError:
                    add("timezone-mismatch", "warning", index, "Start and end have incompatible time zones.")
        if event.get("DTEND") is not None and event.get("DURATION") is not None:
            add("end-and-duration", "warning", index, "Event specifies both DTEND and DURATION.")
        if event.get("RRULE") is not None:
            add("recurrence-not-expanded", "info", index,
                "Recurring series detected; occurrences and rule semantics were not validated.")
        events.append(dict(event=index, kind=kind, recurring=event.get("RRULE") is not None))
    return dict(schema_version=1, event_count=len(events), events=events,
                findings=findings, finding_count=total, truncated=total > MAX_FINDINGS,
                warning_count=warnings,
                limitation="Focused checks only; not full RFC validation or an import guarantee.")



"""Command-line interface; no network operations."""
import argparse
import json
import sys
from pathlib import Path

def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only calendar checkup. Reports never certify safety or compatibility.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--json", action="store_true", help="Print a machine-readable report.")
    parser.add_argument("--output", type=Path, help="Create a NEW UTF-8 report; existing paths are refused.")
    args = parser.parse_args(argv)
    try:
        with args.input.open("rb") as source:
            data = source.read(MAX_BYTES + 1)
        report = inspect_calendar(data)
        if args.json:
            rendered = json.dumps(report, indent=2, ensure_ascii=True)
        else:
            rendered = "calendar checkup\n" + report["limitation"] + "\n"
            rendered += f"Findings: {report['finding_count']}\n"
            for item in report["findings"]:
                position = f"event {item['event']}"
                rendered += f"- {item['severity'].upper()} [{item['code']}] {position}: {item['message']}\n"
            if report["truncated"]:
                rendered += "Report display limited to the first 1,000 findings.\n"
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="\n") as destination:
                destination.write(rendered + "\n")
        else:
            print(rendered)
        return 1 if report["warning_count"] else 0
    except (OSError, UnicodeError, ValueError) as exc:
        # Do not echo parser messages or filenames that may contain private data.
        reason = ("Output already exists; choose a new report path." if isinstance(exc, FileExistsError)
                  else "Cannot read/write file or parse supported input. Check path, permissions, encoding, size and format.")
        print(reason, file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())

