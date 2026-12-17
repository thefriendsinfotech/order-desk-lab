# Friends Infotech / order and booking lab

Run `python3 setup.py` to download or verify the public portfolio assets against their SHA-256 digests. The downloadable studio bundle includes these assets. From this folder, run `bash start.command` with PHP 8 and PDO SQLite. Enter a fresh password at the prompt. Open http://127.0.0.1:8874/ and try an order. The Order desk requires the password for this run. A restart changes the login password and preserves local SQLite data. End with Control+C.

Nine shops post line identifiers, choices, quantities and fulfillment to the PHP endpoint. The server calculates totals from catalog.json. Pine Latitude locks the SQLite write transaction while testing availability. Cancel a booking from the desk to release its dates. Customer tracking is a local simulation independent of the desk. All ten share one database. The front end still uses tab storage for temporary selections.

This is a local test system. Keep the server on loopback. Only public/ is the web root. Never publish desk.sqlite or use live customer, payment or identity data. Production would need operational hardening, backup, access controls, payment integration and traffic limits.

## Test

Run `python3 test.py` after setup. Tests use a temporary copy and a temporary administrator password, verify order totals and reject negative quantities. They also check conflicting stays, cancellation and access before and after login.

## Review a booking with your team

Use the [two-session walkthrough](https://github.com/thefriendsinfotech/studio-examples/blob/main/field-notes/cabin-booking-checks.md) to check overlapping dates and a one-off breakfast charge. See the [hospitality design brief](https://thefriendsinfotech.com/agency/hospitality.html) for guest capacity, date and pricing requirements.
