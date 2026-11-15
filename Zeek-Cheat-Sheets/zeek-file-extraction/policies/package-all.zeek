# CyberForge file extraction guide 0.2.0. SPDX-License-Identifier: MIT
# Requires the separately installed hosom/file-extraction package.
@load base/files/extract
@load file-extraction/plugins/extract-all-files

redef FileExtraction::path = "";
redef FileExtract::prefix = "./extracted_files/";
redef FileExtract::default_limit = 10485760;
redef FileExtract::default_limit_includes_missing = T;
