#!/usr/bin/env python3
"""Regression tests for the Telnet Stream Inspector.
Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
"""
from fixtures import Capture, Session, demo
from support import ToolTests, main


class StreamTests(ToolTests):
    script = "cyberforge-telnet-stream.zeek"
    module = "CyberForgeTelnetStream"

    def test_demo_client_only_and_context(self):
        work = self.execute(demo())
        text = (work / "cf_telnet_stream.txt").read_text()
        self.assertIn("lab-user", text)
        self.assertIn("DEMO_ONLY", text)
        self.assertIn("whoami", text)
        self.assertIn("192.0.2.10:40000/tcp -> 198.51.100.23:23/tcp", text)
        self.assertNotIn("login:", text)
        self.assertNotIn("lab$", text)
        self.assertIn("CLIENT_LIMITED: F", text)
        self.assertIn("CLIENT_GAP_BYTES: 0", text)
        self.assertEqual(text.count("TELNET UID:"), 1)

    def test_empty_capture(self):
        work = self.execute(Capture())
        self.assertIn("ADMITTED_SESSIONS: 0", (work / "cf_telnet_stream.txt").read_text())

    def test_other_port_ignored(self):
        capture = Capture()
        session = Session(capture, dport=2323)
        session.send(b"PORT2323_SHOULD_NOT_APPEAR\r\n")
        session.close()
        work = self.execute(capture)
        text = (work / "cf_telnet_stream.txt").read_text()
        self.assertNotIn("PORT2323_SHOULD_NOT_APPEAR", text)
        self.assertIn("ADMITTED_SESSIONS: 0", text)

    def test_server_only_not_admitted(self):
        capture = Capture()
        session = Session(capture)
        session.send(b"SERVER_ONLY\r\n", orig=False)
        session.close()
        work = self.execute(capture)
        self.assertIn("ADMITTED_SESSIONS: 0", (work / "cf_telnet_stream.txt").read_text())

    def test_exact_cap_with_excess_in_same_chunk(self):
        capture = Capture()
        session = Session(capture)
        session.send(b"abcdefghijk")
        session.close()
        work = self.execute(capture, {"max_bytes_per_session": 8})
        text = (work / "cf_telnet_stream.txt").read_text()
        self.assertIn("CLIENT_BYTES_KEPT: 8", text)
        self.assertIn("CLIENT_LIMITED: T", text)
        self.assertIn("\nabcdefgh\n", text)
        self.assertNotIn("abcdefghi", text)

    def test_exact_cap_without_observed_excess(self):
        capture = Capture()
        session = Session(capture)
        session.send(b"abcdefgh")
        session.close()
        work = self.execute(capture, {"max_bytes_per_session": 8})
        self.assertIn("CLIENT_LIMITED: F", (work / "cf_telnet_stream.txt").read_text())

    def test_cap_across_chunks(self):
        capture = Capture()
        session = Session(capture)
        session.send(b"abc")
        session.send(b"defgh")
        session.send(b"EXCESS")
        session.close()
        work = self.execute(capture, {"max_bytes_per_session": 6})
        text = (work / "cf_telnet_stream.txt").read_text()
        self.assertIn("\nabcdef\n", text)
        self.assertIn("CLIENT_LIMITED: T", text)
        self.assertNotIn("EXCESS", text)

    def test_session_isolation(self):
        capture = Capture()
        first, second = Session(capture), Session(capture, sport=40001)
        first.send(b"FIRST_SESSION")
        second.send(b"SECOND_SESSION")
        first.close()
        second.close()
        work = self.execute(capture)
        text = (work / "cf_telnet_stream.txt").read_text()
        self.assertEqual(text.count("TELNET UID:"), 2)
        self.assertIn("\nFIRST_SESSION\n", text)
        self.assertIn("\nSECOND_SESSION\n", text)

    def test_total_session_limit_survives_cleanup(self):
        capture = Capture()
        first = Session(capture)
        first.send(b"FIRST_SESSION")
        first.close()
        second = Session(capture, sport=40001)
        second.send(b"SECOND_SESSION")
        second.close()
        work = self.execute(capture, {"max_sessions": 1}, warning="session limit")
        text = (work / "cf_telnet_stream.txt").read_text()
        self.assertIn("FIRST_SESSION", text)
        self.assertNotIn("SECOND_SESSION", text)
        self.assertIn("SKIPPED_PAYLOAD_CHUNKS: 1", text)
        self.assertIn("session limit", (work / "reporter.log").read_text())

    def test_ipv6(self):
        capture = Capture()
        session = Session(capture, ipv6=True)
        session.send(b"IPV6_CLIENT")
        session.close()
        work = self.execute(capture)
        self.assertIn("IPV6_CLIENT", (work / "cf_telnet_stream.txt").read_text())

    def test_unclosed_session_flushed(self):
        capture = Capture()
        session = Session(capture)
        session.send(b"NO_FIN")
        work = self.execute(capture)
        text = (work / "cf_telnet_stream.txt").read_text()
        self.assertIn("NO_FIN", text)
        self.assertEqual(text.count("TELNET UID:"), 1)

    def test_gap_is_reported(self):
        capture = Capture()
        session = Session(capture)
        session.send(b"BEFORE")
        session.gap(5)
        session.send(b"AFTER\r\n")
        session.close()
        work = self.execute(capture)
        self.assertIn("CLIENT_GAP_BYTES: 5", (work / "cf_telnet_stream.txt").read_text())

    def test_control_bytes_and_backslashes_escaped(self):
        capture = Capture()
        session = Session(capture)
        session.send(b"A\x1b\x00\\B\r\n")
        session.close()
        work = self.execute(capture)
        text = (work / "cf_telnet_stream.txt").read_text()
        self.assertIn(r"A\x1b\x00\\B\x0d\x0a", text)
        self.assertNotIn("\x1b", text)
        self.assertNotIn("\x00", text)

    def test_custom_output_path(self):
        work = self.execute(demo(), {"output_path": "custom-report.txt"})
        self.assertTrue((work / "custom-report.txt").exists())
        self.assertFalse((work / "cf_telnet_stream.txt").exists())

    def test_invalid_zero_byte_limit(self):
        self.execute(Capture(), {"max_bytes_per_session": 0}, expected=1)

    def test_invalid_zero_session_limit(self):
        self.execute(Capture(), {"max_sessions": 0}, expected=1)

    def test_missing_capture_fails(self):
        self.execute(Capture(), expected=1, extra=["-r", "missing.pcap"])


if __name__ == "__main__":
    main(StreamTests)
