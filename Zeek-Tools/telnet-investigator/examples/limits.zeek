# Load cyberforge-telnet-investigator.zeek before this configuration file.
# Copyright (c) 2026 The CyberForge. SPDX-License-Identifier: MIT
redef CyberForgeTelnet::max_bytes_per_direction = 262144;
redef CyberForgeTelnet::max_line_length = 8192;
redef CyberForgeTelnet::max_sessions = 100;
redef CyberForgeTelnet::interesting_input = /(sudo|curl|wget)/;
