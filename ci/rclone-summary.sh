#!/bin/sh
# Print the counts from rclone's final stats block, never a file path.
#
# The job log must not carry Drive file paths (the repo is public; the job log is visible to
# members only, and this is the backstop if that setting is ever changed). rclone's per-file
# lines carry paths; its stats block carries counts. The block follows a timestamped line with
# an empty message, at INFO level (NOTICE on a dry run). Only known count lines are printed.
set -eu
log="${1:?usage: rclone-summary.sh <rclone log file>}"

if [ ! -f "$log" ]; then
    echo "No rclone log at $log: the sync did not start."
    exit 0
fi

awk '
    /^[0-9][0-9][0-9][0-9]\/[0-9][0-9]\/[0-9][0-9] / {
        in_block = ($0 ~ /^[^ ]+ [^ ]+ [A-Z]+ *: *$/)
        if (in_block) n = 0
        next
    }
    in_block { block[++n] = $0 }
    END { for (i = 1; i <= n; i++) print block[i] }
' "$log" \
    | grep -E '^(Transferred|Errors|Checks|Deleted|Renamed|Updated dirs|Server-side copies|Elapsed time):' \
    || echo "No stats in the rclone log."
