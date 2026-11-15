#!/usr/bin/env python3
"""Create synthetic HTTP transfers in Ethernet PCAPs. Standard library only.

Never sends packets, starts a server, or executes the strings in the payload.
Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
"""
from __future__ import annotations

import argparse
import ipaddress
from pathlib import Path
import struct


def checksum(data: bytes) -> int:
    if len(data) % 2:
        data += b"\0"
    total = sum(struct.unpack(f"!{len(data) // 2}H", data))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return (~total) & 0xFFFF


class Capture:
    def __init__(self) -> None:
        self.frames: list[bytes] = []

    def packet(self, src: str, dst: str, sport: int, dport: int,
               seq: int, ack: int, flags: int, payload: bytes = b"") -> None:
        source, dest = ipaddress.ip_address(src), ipaddress.ip_address(dst)
        tcp = struct.pack("!HHIIBBHHH", sport, dport, seq, ack, 5 << 4,
                          flags, 65535, 0, 0) + payload
        if source.version == 4:
            pseudo = source.packed + dest.packed + struct.pack("!BBH", 0, 6, len(tcp))
            header = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(tcp),
                                 len(self.frames) % 65536, 0x4000, 64, 6, 0,
                                 source.packed, dest.packed)
            header = header[:10] + struct.pack("!H", checksum(header)) + header[12:]
            ethertype = 0x0800
        else:
            pseudo = source.packed + dest.packed + struct.pack("!I3xB", len(tcp), 6)
            header = struct.pack("!IHBB16s16s", 6 << 28, len(tcp), 6, 64,
                                 source.packed, dest.packed)
            ethertype = 0x86DD
        tcp = tcp[:16] + struct.pack("!H", checksum(pseudo + tcp)) + tcp[18:]
        ethernet = bytes.fromhex("020000000002020000000001") + struct.pack("!H", ethertype)
        self.frames.append(ethernet + header + tcp)

    def save(self, path: Path) -> None:
        with path.open("xb") as output:
            output.write(struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
            for i, frame in enumerate(self.frames):
                output.write(struct.pack("<IIII", 1794708000 + i // 100,
                                         (i % 100) * 10000, len(frame), len(frame)))
                output.write(frame)


class Session:
    def __init__(self, capture: Capture, sport: int = 40000, dport: int = 23,
                 ipv6: bool = False) -> None:
        self.capture, self.sport, self.dport = capture, sport, dport
        self.client = "2001:db8::10" if ipv6 else "192.0.2.10"
        self.server = "2001:db8::23" if ipv6 else "198.51.100.23"
        self.client_seq, self.server_seq = 1000, 5000
        self._packet(True, 0x02, b"", ack=0)
        self.client_seq += 1
        self._packet(False, 0x12, b"")
        self.server_seq += 1
        self._packet(True, 0x10, b"")

    def _packet(self, orig: bool, flags: int, payload: bytes,
                ack: int | None = None, seq: int | None = None) -> None:
        if orig:
            self.capture.packet(self.client, self.server, self.sport, self.dport,
                                self.client_seq if seq is None else seq,
                                self.server_seq if ack is None else ack, flags, payload)
        else:
            self.capture.packet(self.server, self.client, self.dport, self.sport,
                                self.server_seq if seq is None else seq,
                                self.client_seq if ack is None else ack, flags, payload)

    def send(self, payload: bytes, orig: bool = True) -> None:
        self._packet(orig, 0x18, payload)
        if orig:
            self.client_seq += len(payload)
        else:
            self.server_seq += len(payload)
        self._packet(not orig, 0x10, b"")

    def gap(self, length: int, orig: bool = True) -> None:
        # Advance the sequence space without capturing these bytes. A peer ACK
        # then supplies Zeek with evidence of the deliberate capture hole.
        if orig:
            self.client_seq += length
        else:
            self.server_seq += length
        self._packet(not orig, 0x10, b"")

    def close(self) -> None:
        self._packet(True, 0x11, b"")
        self.client_seq += 1
        self._packet(False, 0x10, b"")
        self._packet(False, 0x11, b"")
        self.server_seq += 1
        self._packet(True, 0x10, b"")


DEMO_BODY = b"CyberForge synthetic extraction demo.\nNo real account or case data.\n"

def http_capture(body=DEMO_BODY, gap=0):
    capture = Capture()
    session = Session(capture, dport=80)
    session.send(b"GET /demo.txt HTTP/1.1\r\nHost: example.invalid\r\nConnection: close\r\n\r\n")
    header = b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: " + str(len(body)).encode() + b"\r\nConnection: close\r\n\r\n"
    session.send(header, orig=False)
    position=0
    while position < len(body):
        if gap and position == 1460:
            session.gap(gap, orig=False)
            position += gap
        session.send(body[position:position+1460], orig=False)
        position += 1460
    session.close()
    return capture

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New directory for demo.pcap, original.txt and metadata")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output/"original.txt").write_bytes(DEMO_BODY)
    http_capture().save(args.output/"demo.pcap")
    import hashlib, json
    metadata = {"body_bytes": len(DEMO_BODY), "original_sha256": hashlib.sha256(DEMO_BODY).hexdigest(), "pcap_sha256": hashlib.sha256((args.output/"demo.pcap").read_bytes()).hexdigest(), "traffic_sent": False}
    (args.output/"fixture.json").write_text(json.dumps(metadata,indent=2)+"\n")
    print(json.dumps(metadata,indent=2))
