# Load cyberforge-telnet-stream.zeek before this configuration file.
# Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
redef CyberForgeTelnetStream::max_bytes_per_session = 131072;
redef CyberForgeTelnetStream::max_sessions = 100;
redef CyberForgeTelnetStream::output_path = "telnet-review.txt";
