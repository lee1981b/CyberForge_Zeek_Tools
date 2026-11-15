# CyberForge Telnet Investigator 0.2.0
# Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
# Offline PCAP analysis. Logs can contain plaintext credentials and content.

@load base/frameworks/logging

module CyberForgeTelnet;

export {
    const version = "0.2.0";
    const max_bytes_per_direction: count = 131072 &redef;
    const max_line_length: count = 4096 &redef;
    # Total admitted sessions per invocation, not a rolling concurrency limit.
    const max_sessions: count = 1000 &redef;
    const interesting_input = /(useradd|adduser|usermod|passwd|chpasswd|sudo|wget|curl|chmod|busybox)/ &redef;

    redef enum Log::ID += { STREAM_LOG, COMMAND_LOG, SESSION_LOG };

    type StreamInfo: record {
        ts: time &log;
        uid: string &log;
        id: conn_id &log;
        direction: string &log;
        seq: count &log;
        payload_bytes: count &log;
        payload: string &log;
    };

    type CommandInfo: record {
        ts: time &log;
        uid: string &log;
        id: conn_id &log;
        input: string &log;
        interesting: bool &log;
        complete: bool &log;
        truncated: bool &log;
        gap_affected: bool &log;
        reason: string &log;
    };

    type SessionInfo: record {
        ts: time &log;
        uid: string &log;
        id: conn_id &log;
        client_bytes: count &log;
        server_bytes: count &log;
        client_limited: bool &log;
        server_limited: bool &log;
        client_gap_bytes: count &log;
        server_gap_bytes: count &log;
        end_reason: string &log;
    };
}

redef tcp_content_delivery_ports_orig += { [23/tcp] = T };
redef tcp_content_delivery_ports_resp += { [23/tcp] = T };

type SessionState: record {
    id: conn_id;
    client_bytes: count &default=0;
    server_bytes: count &default=0;
    client_limited: bool &default=F;
    server_limited: bool &default=F;
    client_gap_bytes: count &default=0;
    server_gap_bytes: count &default=0;
    line: string &default="";
    line_limited: bool &default=F;
    line_gap: bool &default=F;
    # Tracks omitted printable bytes, so backspace cannot erase the wrong byte.
    line_overflow: count &default=0;
    # 0=data, 1=IAC, 2=option, 3=subnegotiation, 4=IAC in subnegotiation.
    iac_mode: count &default=0;
};

global sessions: table[string] of SessionState = table();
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
            Reporter::warning("CyberForge Telnet Investigator: session limit reached; later sessions are omitted");
            warned_session_limit = T;
            }
        return F;
        }
    sessions[c$uid] = [$id=c$id];
    ++admitted;
    return T;
    }

function write_input(uid: string, st: SessionState, complete: bool, reason: string)
    {
    if ( |st$line| > 0 || st$line_limited )
        Log::write(COMMAND_LOG,
            [$ts=network_time(), $uid=uid, $id=st$id,
             $input=st$line, $interesting=interesting_input in to_lower(st$line),
             $complete=complete, $truncated=st$line_limited,
             $gap_affected=st$line_gap, $reason=reason]);

    st$line = "";
    st$line_limited = F;
    st$line_gap = F;
    st$line_overflow = 0;
    }

function backspace(st: SessionState)
    {
    if ( st$line_overflow > 0 )
        --st$line_overflow;
    else if ( |st$line| > 0 )
        st$line = st$line[:|st$line|-1];
    }

function process_client(uid: string, payload: string, st: SessionState)
    {
    local i: count = 0;
    while ( i < |payload| )
        {
        local ch = payload[i];
        ++i;

        if ( st$iac_mode == 1 )
            {
            if ( ch == "\xfa" )
                st$iac_mode = 3;
            else if ( ch == "\xfb" || ch == "\xfc" || ch == "\xfd" || ch == "\xfe" )
                st$iac_mode = 2;
            else
                {
                st$iac_mode = 0;
                if ( ch == "\xf7" )
                    backspace(st);
                else if ( ch == "\xf8" )
                    {
                    st$line = "";
                    st$line_overflow = 0;
                    }
                }
            next;
            }
        if ( st$iac_mode == 2 )
            {
            st$iac_mode = 0;
            next;
            }
        if ( st$iac_mode == 3 )
            {
            if ( ch == "\xff" )
                st$iac_mode = 4;
            next;
            }
        if ( st$iac_mode == 4 )
            {
            if ( ch == "\xf0" )
                st$iac_mode = 0;
            else
                st$iac_mode = 3;
            next;
            }
        if ( ch == "\xff" )
            {
            st$iac_mode = 1;
            next;
            }
        if ( ch == "\r" || ch == "\n" )
            {
            write_input(uid, st, T, "delimiter");
            next;
            }
        if ( ch == "\x08" || ch == "\x7f" )
            {
            backspace(st);
            next;
            }
        # Deliberately ASCII only; this is not a terminal emulator.
        if ( /[\x20-\x7e]/ in ch || ch == "\t" )
            {
            if ( |st$line| < max_line_length && st$line_overflow == 0 )
                st$line += ch;
            else
                {
                ++st$line_overflow;
                st$line_limited = T;
                }
            }
        }
    }

function finish(uid: string, reason: string)
    {
    local st = sessions[uid];
    write_input(uid, st, F, reason);
    Log::write(SESSION_LOG,
        [$ts=network_time(), $uid=uid, $id=st$id,
         $client_bytes=st$client_bytes, $server_bytes=st$server_bytes,
         $client_limited=st$client_limited, $server_limited=st$server_limited,
         $client_gap_bytes=st$client_gap_bytes, $server_gap_bytes=st$server_gap_bytes,
         $end_reason=reason]);
    delete sessions[uid];
    }

event zeek_init() &priority=5
    {
    if ( max_bytes_per_direction == 0 || max_line_length == 0 || max_sessions == 0 )
        Reporter::fatal("CyberForge Telnet Investigator: all limits must be positive");

    Log::create_stream(STREAM_LOG, [$columns=StreamInfo, $path="cf_telnet_stream"]);
    Log::create_stream(COMMAND_LOG, [$columns=CommandInfo, $path="cf_telnet_commands"]);
    Log::create_stream(SESSION_LOG, [$columns=SessionInfo, $path="cf_telnet_sessions"]);
    }

event tcp_contents(c: connection, is_orig: bool, seq: count, contents: string)
    {
    if ( c$id$resp_p != 23/tcp )
        return;
    if ( !admit(c) )
        {
        ++skipped_payload_chunks;
        return;
        }

    local st = sessions[c$uid];
    local remaining = max_bytes_per_direction - st$server_bytes;
    local direction = "server_to_client";
    if ( is_orig )
        {
        remaining = max_bytes_per_direction - st$client_bytes;
        direction = "client_to_server";
        }

    local n = |contents|;
    if ( n > remaining )
        {
        n = remaining;
        if ( is_orig )
            st$client_limited = T;
        else
            st$server_limited = T;
        }

    if ( n > 0 )
        {
        local kept = contents[:n];
        Log::write(STREAM_LOG,
            [$ts=network_time(), $uid=c$uid, $id=c$id, $direction=direction,
             $seq=seq, $payload_bytes=n, $payload=kept]);
        if ( is_orig )
            {
            st$client_bytes += n;
            process_client(c$uid, kept, st);
            }
        else
            st$server_bytes += n;
        }

    if ( is_orig && st$client_limited )
        {
        st$line_limited = st$line_limited || |st$line| > 0;
        write_input(c$uid, st, F, "byte_limit");
        }
    }

event content_gap(c: connection, is_orig: bool, seq: count, length: count)
    {
    if ( c$id$resp_p != 23/tcp || c$uid !in sessions )
        return;
    local st = sessions[c$uid];
    if ( is_orig )
        {
        st$client_gap_bytes += length;
        st$line_gap = T;
        write_input(c$uid, st, F, "capture_gap");
        # Keep the next fragment marked until a delimiter is observed.
        st$line_gap = T;
        st$iac_mode = 0;
        }
    else
        st$server_gap_bytes += length;
    }

event connection_state_remove(c: connection)
    {
    if ( c$uid in sessions )
        finish(c$uid, "connection_state_remove");
    }

event zeek_done() &priority=5
    {
    for ( uid in sessions )
        finish(uid, "shutdown");
    print fmt("[CyberForge Telnet Investigator %s] Admitted sessions: %d; skipped payload chunks: %d",
        version, admitted, skipped_payload_chunks);
    }
