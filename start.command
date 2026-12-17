#!/bin/bash
set -eu
cd "$(dirname "$0")"
export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH
umask 077
read -rs -p "Choose an admin password for this run (12+ characters): " pass
echo
[ "${#pass}" -ge 12 ] || exit 1
export STUDIO_HASH="$(printf '%s' "$pass" | php -r 'echo password_hash(stream_get_contents(STDIN),PASSWORD_DEFAULT);')"
unset pass
echo "Open http://127.0.0.1:8874/ in Chrome. Press Control+C here to stop."
exec php -d display_errors=0 -S 127.0.0.1:8874 -t public
