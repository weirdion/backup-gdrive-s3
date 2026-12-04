#!/bin/sh
# Install rclone at the release and checksum pinned in .gitlab-ci.yml, into the directory given
# (default /usr/local/bin).
#
# PINNED_RCLONE_SHA256 is the linux-amd64 zip's line in that release's SHA256SUMS, which
# rclone signs with its release key (FBF737ECE9F8AB18604BD2AC93935E02FF3B54FA). Verify that
# signature when changing the version: the pinned sum is only as good as where it came from.
#
# The pins are not named RCLONE_*: rclone reads every RCLONE_<NAME> environment variable as
# its --<name> flag, so RCLONE_VERSION would turn every rclone command into `--version`.
set -eu
: "${PINNED_RCLONE_VERSION:?}" "${PINNED_RCLONE_SHA256:?}"
bin_dir="${1:-/usr/local/bin}"

zip="rclone-${PINNED_RCLONE_VERSION}-linux-amd64.zip"
tmp=$(mktemp -d)
curl -sSfL --proto '=https' -o "$tmp/$zip" "https://downloads.rclone.org/${PINNED_RCLONE_VERSION}/${zip}"
echo "${PINNED_RCLONE_SHA256}  $tmp/$zip" | sha256sum -c -
mkdir -p "$bin_dir"
unzip -q -j "$tmp/$zip" "*/rclone" -d "$bin_dir"
rm -rf "$tmp"
"$bin_dir/rclone" version
