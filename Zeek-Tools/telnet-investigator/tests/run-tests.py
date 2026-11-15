#!/usr/bin/env python3
"""Regression tests for the Telnet Investigator.
Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
"""
import json

from fixtures import Capture, Session, demo
from support import ToolTests, main, rows


class InvestigatorTests(ToolTests):
    script = "cyberforge-telnet-investigator.zeek"
    module = "CyberForgeTelnet"

    def capture(self, parts, server=b"SERVER\r\n", close=True):
        capture = Capture()
        session = Session(capture)
        if server:
            session.send(server, orig=False)
        for part in parts:
            session.send(part)
        if close:
            session.close()
        return capture

    def commands(self, work):
        return rows(work / "cf_telnet_commands.log")

    def sessions(self, work):
        return rows(work / "cf_telnet_sessions.log")

    def streams(self, work):
        return rows(work / "cf_telnet_stream.log")

    def test_demo_outputs_and_correlation(self):
        work = self.execute(demo())
        commands = self.commands(work)
        self.assertEqual([r["input"] for r in commands],
                         ["lab-user", "DEMO_ONLY", "id", "pwd",
                          "curl https://example.invalid/demo", "whoami"])
        self.assertEqual(commands[-1]["complete"], "F")
        self.assertEqual(commands[-1]["reason"], "connection_state_remove")
        self.assertEqual([r["interesting"] for r in commands], ["F", "F", "F", "F", "T", "F"])
        sessions, streams = self.sessions(work), self.streams(work)
        self.assertEqual(len(sessions), 1)
        self.assertEqual({r["direction"] for r in streams}, {"client_to_server", "server_to_client"})
        self.assertEqual({r["uid"] for r in streams + commands + sessions}, {sessions[0]["uid"]})
        self.assertEqual(int(sessions[0]["client_bytes"]), sum(
            int(r["payload_bytes"]) for r in streams if r["direction"] == "client_to_server"))
        self.assertEqual(int(sessions[0]["server_bytes"]), sum(
            int(r["payload_bytes"]) for r in streams if r["direction"] == "server_to_client"))

    def test_empty_capture(self):
        work = self.execute(Capture())
        self.assertEqual(self.sessions(work), [])
        self.assertEqual(self.commands(work), [])
        self.assertEqual(self.streams(work), [])

    def test_other_port_ignored(self):
        capture = Capture()
        session = Session(capture, dport=2323)
        session.send(b"OTHER_PORT\r\n")
        session.close()
        work = self.execute(capture)
        self.assertEqual(self.sessions(work), [])
        self.assertEqual(self.streams(work), [])

    def test_server_only_is_logged_without_commands(self):
        work = self.execute(self.capture([], server=b"SERVER_ONLY\r\n"))
        self.assertEqual(len(self.sessions(work)), 1)
        self.assertEqual(self.commands(work), [])
        self.assertEqual(self.sessions(work)[0]["client_bytes"], "0")

    def test_commands_split_across_chunks(self):
        work = self.execute(self.capture([b"wh", b"oa", b"mi\r", b"\n"]))
        self.assertEqual([r["input"] for r in self.commands(work)], ["whoami"])

    def test_cr_lf_crnul_and_blank_lines(self):
        work = self.execute(self.capture([b"\r\n\r\x00id\r\x00pwd\nwhoami\r\n"]))
        self.assertEqual([r["input"] for r in self.commands(work)], ["id", "pwd", "whoami"])
        self.assertTrue(all(r["complete"] == "T" for r in self.commands(work)))

    def test_backspace_and_delete(self):
        work = self.execute(self.capture([b"\x08pwX\x08d\r\n", b"abx\x7fc\r\n"]))
        self.assertEqual([r["input"] for r in self.commands(work)], ["pwd", "abc"])

    def test_split_iac_option_negotiation(self):
        work = self.execute(self.capture([b"i\xff", b"\xfb", b"\x01d\r\n"]))
        self.assertEqual([r["input"] for r in self.commands(work)], ["id"])

    def test_subnegotiation_split_and_escaped_iac(self):
        work = self.execute(self.capture([b"pw\xff\xfa\x18HIDDEN", b"\xff\xffHIDDEN",
                                          b"\xff", b"\xf0d\r\n"]))
        self.assertEqual([r["input"] for r in self.commands(work)], ["pwd"])
        self.assertTrue(any("HIDDEN" in r["payload"] for r in self.streams(work)))

    def test_iac_erase_character_and_line(self):
        work = self.execute(self.capture([b"pwX\xff\xf7d\r\n", b"discard\xff\xf8id\r\n"]))
        self.assertEqual([r["input"] for r in self.commands(work)], ["pwd", "id"])

    def test_non_ascii_and_controls_preserved_in_stream(self):
        work = self.execute(self.capture([b"i\x00\x01\x80d\r\n"]))
        self.assertEqual([r["input"] for r in self.commands(work)], ["id"])
        self.assertIn(r"\x00\x01\x80", self.streams(work)[1]["payload"])

    def test_tabs_escaped_in_tsv(self):
        work = self.execute(self.capture([b"echo\tDEMO\r\n"]))
        self.assertEqual(self.commands(work)[0]["input"], r"echo\x09DEMO")

    def test_partial_line_preserved_at_eof(self):
        work = self.execute(self.capture([b"unfinished"], close=False))
        commands = self.commands(work)
        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0]["input"], "unfinished")
        self.assertEqual(commands[0]["complete"], "F")
        self.assertEqual(len(self.sessions(work)), 1)

    def test_line_limit_and_fresh_next_line(self):
        work = self.execute(self.capture([b"abcdefgh\r\nid\r\n"]), {"max_line_length": 5})
        commands = self.commands(work)
        self.assertEqual([r["input"] for r in commands], ["abcde", "id"])
        self.assertEqual([r["truncated"] for r in commands], ["T", "F"])
        self.assertEqual(commands[0]["complete"], "T")

    def test_backspace_after_line_overflow_keeps_correct_prefix(self):
        work = self.execute(self.capture([b"abcdeXYZ\x08\x08\x08\x08Q\r\n"]),
                            {"max_line_length": 5})
        self.assertEqual(self.commands(work)[0]["input"], "abcdQ")
        self.assertEqual(self.commands(work)[0]["truncated"], "T")

    def test_byte_limit_cuts_inside_line(self):
        work = self.execute(self.capture([b"abcdefghij"]), {"max_bytes_per_direction": 5})
        command, session = self.commands(work)[0], self.sessions(work)[0]
        self.assertEqual(command["input"], "abcde")
        self.assertEqual((command["complete"], command["truncated"], command["reason"]),
                         ("F", "T", "byte_limit"))
        self.assertEqual((session["client_bytes"], session["server_bytes"]), ("5", "5"))
        self.assertEqual((session["client_limited"], session["server_limited"]), ("T", "T"))

    def test_byte_limit_exact_boundary_without_excess(self):
        work = self.execute(self.capture([b"abcde"], server=b"12345"),
                            {"max_bytes_per_direction": 5})
        session = self.sessions(work)[0]
        self.assertEqual((session["client_limited"], session["server_limited"]), ("F", "F"))
        self.assertEqual(self.commands(work)[0]["truncated"], "F")

    def test_byte_limit_reached_before_later_chunk(self):
        work = self.execute(self.capture([b"abcde", b"DROP", b"MORE"]),
                            {"max_bytes_per_direction": 5})
        self.assertEqual([r["input"] for r in self.commands(work)], ["abcde"])
        self.assertEqual(self.commands(work)[0]["reason"], "byte_limit")
        self.assertEqual(sum(int(r["payload_bytes"]) for r in self.streams(work)
                             if r["direction"] == "client_to_server"), 5)

    def test_session_isolation(self):
        capture = Capture()
        first, second = Session(capture), Session(capture, sport=40001)
        first.send(b"fir")
        second.send(b"second\r\n")
        first.send(b"st\r\n")
        first.close()
        second.close()
        work = self.execute(capture)
        self.assertEqual(sorted(r["input"] for r in self.commands(work)), ["first", "second"])
        self.assertEqual(len(self.sessions(work)), 2)
        self.assertEqual(len({r["uid"] for r in self.commands(work)}), 2)

    def test_total_session_limit_survives_cleanup(self):
        capture = Capture()
        first = Session(capture)
        first.send(b"FIRST\r\n")
        first.close()
        second = Session(capture, sport=40001)
        second.send(b"SECOND\r\n")
        second.close()
        work = self.execute(capture, {"max_sessions": 1}, warning="session limit")
        self.assertEqual([r["input"] for r in self.commands(work)], ["FIRST"])
        self.assertEqual(len(self.sessions(work)), 1)
        self.assertIn("skipped payload chunks: 1", (work / "stdout.txt").read_text())

    def test_client_capture_gap_breaks_line(self):
        capture = Capture()
        session = Session(capture)
        session.send(b"BEFORE")
        session.gap(5)
        session.send(b"AFTER\r\nid\r\n")
        session.close()
        work = self.execute(capture)
        commands = self.commands(work)
        self.assertEqual([r["input"] for r in commands], ["BEFORE", "AFTER", "id"])
        self.assertEqual([r["gap_affected"] for r in commands], ["T", "T", "F"])
        self.assertEqual(commands[0]["complete"], "F")
        self.assertEqual(commands[0]["reason"], "capture_gap")
        self.assertEqual(self.sessions(work)[0]["client_gap_bytes"], "5")

    def test_server_capture_gap_is_reported(self):
        capture = Capture()
        session = Session(capture)
        session.send(b"BEFORE", orig=False)
        session.gap(7, orig=False)
        session.send(b"AFTER", orig=False)
        session.send(b"id\r\n")
        session.close()
        work = self.execute(capture)
        self.assertEqual(self.sessions(work)[0]["server_gap_bytes"], "7")
        self.assertEqual(self.commands(work)[0]["gap_affected"], "F")

    def test_case_insensitive_interest_flag_is_only_a_hint(self):
        work = self.execute(self.capture([b"CURL example.invalid\r\n", b"echo curl\r\n", b"id\r\n"]))
        self.assertEqual([r["interesting"] for r in self.commands(work)], ["T", "T", "F"])

    def test_ipv6(self):
        capture = Capture()
        session = Session(capture, ipv6=True)
        session.send(b"id\r\n")
        session.close()
        work = self.execute(capture)
        self.assertEqual(self.commands(work)[0]["id.orig_h"], "2001:db8::10")

    def test_json_output_option(self):
        work = self.execute(self.capture([b"id\r\n"]), extra=["LogAscii::use_json=T"])
        data = [json.loads(line) for line in (work / "cf_telnet_commands.log").read_text().splitlines()]
        self.assertEqual(data[0]["input"], "id")
        self.assertIs(data[0]["complete"], True)

    def test_invalid_zero_byte_limit(self):
        self.execute(Capture(), {"max_bytes_per_direction": 0}, expected=1)

    def test_invalid_zero_line_limit(self):
        self.execute(Capture(), {"max_line_length": 0}, expected=1)

    def test_invalid_zero_session_limit(self):
        self.execute(Capture(), {"max_sessions": 0}, expected=1)

    def test_missing_capture_fails(self):
        self.execute(Capture(), expected=1, extra=["-r", "missing.pcap"])


if __name__ == "__main__":
    main(InvestigatorTests)
