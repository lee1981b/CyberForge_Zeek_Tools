# CyberForge Telnet Stream Inspector 0.3.0
# Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
# Offline PCAP analysis: escaped originator payload on TCP destination port 23.

module CyberForgeTelnetStream;

export {
    const version = "0.3.0";
    const output_path = "cf_telnet_stream.txt" &redef;
    const max_bytes_per_session: count = 65536 &redef;
    # Total admitted sessions per invocation, not a rolling concurrency limit.
    const max_sessions: count = 1000 &redef;
}

redef tcp_content_delivery_ports_orig += { [23/tcp] = T };

type SessionState: record {
    id: conn_id;
    first_seen: time;
    data: string &default="";
    limited: bool &default=F;
    gap_bytes: count &default=0;
};

global sessions: table[string] of SessionState = table();
global report: file;
global admitted: count = 0;
global skipped_payload_chunks: count = 0;
global warned_session_limit = F;

function admit(c: connection): bool
    {
    if ( c$uid in sessions )
        return T;

    if ( admitted >= max_sessions )
        {
        if ( !warned_session_limit )
            {
            Reporter::warning("CyberForge Telnet Stream: session limit reached; later sessions are omitted");
            warned_session_limit = T;
            }
        return F;
        }

    sessions[c$uid] = [$id=c$id, $first_seen=network_time()];
    ++admitted;
    return T;
    }

function write_session(uid: string, reason: string)
    {
    local st = sessions[uid];
    print report, fmt("TELNET UID: %s", uid);
    print report, fmt("CONNECTION: %s:%s -> %s:%s",
        st$id$orig_h, st$id$orig_p, st$id$resp_h, st$id$resp_p);
    print report, fmt("FIRST_OBSERVED_TS: %.6f", st$first_seen);
    print report, fmt("CLIENT_BYTES_KEPT: %d", |st$data|);
    print report, fmt("CLIENT_LIMITED: %s", st$limited);
    print report, fmt("CLIENT_GAP_BYTES: %d", st$gap_bytes);
    print report, fmt("FINISH_REASON: %s", reason);
    print report, "PAYLOAD (escaped; observed bytes concatenated):";
    print report, escape_string(st$data);
    print report, "========================================";
    print report, "";
    delete sessions[uid];
    }

event zeek_init() &priority=5
    {
    if ( max_bytes_per_session == 0 || max_sessions == 0 || output_path == "" )
        Reporter::fatal("CyberForge Telnet Stream: limits must be positive and output_path non-empty");

    report = open(output_path);
    print report, fmt("CYBERFORGE | TELNET STREAM INSPECTOR %s", version);
    print report, "Offline TCP/23 originator payload. Sensitive content may be present.";
    print report, "A missing gap flag does not establish a complete capture.";
    print report, "========================================";
    print report, "";
    }

event tcp_contents(c: connection, is_orig: bool, seq: count, contents: string)
    {
    if ( !is_orig || c$id$resp_p != 23/tcp )
        return;

    if ( !admit(c) )
        {
        ++skipped_payload_chunks;
        return;
        }

    local st = sessions[c$uid];
    local remaining = max_bytes_per_session - |st$data|;
    local n = |contents|;
    if ( n > remaining )
        {
        n = remaining;
        st$limited = T;
        }
    if ( n > 0 )
        st$data += contents[:n];
    }

event content_gap(c: connection, is_orig: bool, seq: count, length: count)
    {
    if ( is_orig && c$id$resp_p == 23/tcp && c$uid in sessions )
        sessions[c$uid]$gap_bytes += length;
    }

event connection_state_remove(c: connection)
    {
    if ( c$uid in sessions )
        write_session(c$uid, "connection_state_remove");
    }

event zeek_done() &priority=5
    {
    for ( uid in sessions )
        write_session(uid, "shutdown");

    print report, fmt("ADMITTED_SESSIONS: %d", admitted);
    print report, fmt("SKIPPED_PAYLOAD_CHUNKS: %d", skipped_payload_chunks);
    close(report);
    print fmt("[CyberForge Telnet Stream %s] Saved: %s", version, output_path);
    print fmt("[CyberForge Telnet Stream] Admitted sessions: %d; skipped payload chunks: %d",
        admitted, skipped_payload_chunks);
    }
