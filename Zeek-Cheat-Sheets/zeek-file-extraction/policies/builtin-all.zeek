# CyberForge file extraction guide 0.2.0. SPDX-License-Identifier: MIT
# Uses only the policy shipped with Zeek.
@load policy/frameworks/files/extract-all-files

redef FileExtract::prefix = "./extracted_files/";
redef FileExtract::default_limit = 10485760;
redef FileExtract::default_limit_includes_missing = T;
