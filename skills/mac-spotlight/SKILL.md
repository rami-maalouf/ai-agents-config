---
name: mac-spotlight
description: Audit Spotlight on a development Mac and narrow indexing to keep generated files out of search while preserving documents and debug symbols.
---

# Spotlight on a development Mac

Confirm the target with `scutil --get ComputerName`. When connected to a remote Mac, run the checks on that host. Start with `mdutil -as` and identify where the user keeps disposable worktrees, build outputs, and simulator logs. For each existing candidate, count indexed items with `mdfind -0 -onlyin "$folder" 'kMDItemContentType == "*"' | tr -cd '\000' | wc -c`. This measures indexed entries, not CPU usage. A zero count alone does not establish that an exclusion exists.

Inspect each candidate's immediate children. Preserve folders used for documents, vaults, and source the user searches. Check for dSYM bundles and keep Xcode archives and build products that hold them searchable for crash symbolication. Resolve symlinks before choosing the boundary. Prefer a dedicated disposable worktree directory over a parent that also contains long-lived projects.

Use the Mac's Spotlight Search Privacy settings to add the selected directories. If an installed Spotlight utility supports exclusion previews, preview the exact directories before applying them. Record which exclusions already existed. Verify the new entries in the exclusion list and spot-check a known searchable file outside them. Report the machine, paths changed, and how to undo the change by removing just those entries. Keep volume-wide indexing enabled for ordinary development cleanup.
