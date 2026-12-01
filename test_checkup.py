import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from calendar_file_checkup import inspect_calendar
from calendar_file_checkup import main

def wrap(*events, method=""):
    return ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nPRODID:-//Synthetic tests//EN\r\n" + method +
            "".join("BEGIN:VEVENT\r\n"+e+"\r\nEND:VEVENT\r\n" for e in events) +
            "END:VCALENDAR\r\n").encode()

BASE = "UID:example\r\nDTSTAMP:20260101T120000Z\r\nDTSTART:20261203T150000Z"

class CalendarTests(unittest.TestCase):
    def codes(self, data):
        return {f["code"] for f in inspect_calendar(data)["findings"]}

    def test_clean_utc(self):
        self.assertEqual(inspect_calendar(wrap(BASE))["warning_count"], 0)

    def test_all_day(self):
        report = inspect_calendar(wrap(BASE.replace("DTSTART:20261203T150000Z", "DTSTART;VALUE=DATE:20261203")))
        self.assertEqual(report["events"][0]["kind"], "all-day")
        self.assertEqual(report["warning_count"], 0)

    def test_floating(self):
        self.assertIn("floating-time", self.codes(wrap(BASE.replace("150000Z", "150000"))))

    def test_duplicate_identity_and_valid_override(self):
        self.assertIn("duplicate-identity", self.codes(wrap(BASE, BASE)))
        override = BASE + "\r\nRECURRENCE-ID:20261204T150000Z"
        self.assertNotIn("duplicate-identity", self.codes(wrap(BASE, override)))

    def test_recurrence_disclosed(self):
        self.assertIn("recurrence-not-expanded", self.codes(wrap(BASE+"\r\nRRULE:FREQ=DAILY")))

    def test_bad_end_and_mixed_date_types(self):
        self.assertIn("end-order", self.codes(wrap(BASE+"\r\nDTEND:20261203T140000Z")))
        self.assertIn("date-type-mismatch", self.codes(wrap(BASE+"\r\nDTEND;VALUE=DATE:20261204")))
        self.assertIn("end-and-duration", self.codes(wrap(BASE+"\r\nDTEND:20261203T160000Z\r\nDURATION:PT1H")))

    def test_repeated_property(self):
        self.assertIn("repeated-property", self.codes(wrap(BASE+"\r\nDTSTART:20261203T170000Z")))

    def test_missing_fields(self):
        codes = self.codes(wrap("SUMMARY:Example"))
        self.assertTrue({"missing-uid", "missing-or-invalid-stamp", "missing-or-invalid-start"} <= codes)

    def test_broken_envelope_and_encoding(self):
        for data in (b"", b"\xff", wrap(BASE)[:-15], wrap(BASE)+wrap(BASE), b"BEGIN:VEVENT\nEND:VEVENT"):
            with self.assertRaises((ValueError, UnicodeError)):
                inspect_calendar(data)

    def test_reports_omit_private_properties(self):
        report = json.dumps(inspect_calendar(wrap(BASE+"\r\nSUMMARY:PRIVATE_TITLE\r\nLOCATION:PRIVATE_LOCATION")))
        self.assertNotIn("PRIVATE_", report)
        self.assertNotIn("example", report)

    def test_valid_timezone_and_folded_summary(self):
        event = BASE.replace("DTSTART:20261203T150000Z", "DTSTART;TZID=America/Chicago:20261203T090000")
        self.assertNotIn("floating-time", self.codes(wrap(event+"\r\nSUMMARY:Some long\r\n  fictional title")))

    def test_cli_json_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder)/"input.ics"
            output = Path(folder)/"report.json"
            source.write_bytes(wrap(BASE))
            self.assertEqual(main([str(source), "--json", "--output", str(output)]), 0)
            self.assertEqual(json.loads(output.read_text())["event_count"], 1)
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(source), "--output", str(source)]), 2)
            self.assertEqual(source.read_bytes(), wrap(BASE))

if __name__ == "__main__":
    unittest.main()

