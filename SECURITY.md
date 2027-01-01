# Security policy

## Reporting a vulnerability
Please **do not open a public issue**. Use GitHub's private vulnerability reporting (Security → Report a vulnerability) on this repository.

## Design principles
- **Local only.** The bridge talks only to Home Assistant, to the configured Miniserver and, if you pair it, to your Hue bridge in the local network. No cloud, no telemetry.
- **No Miniserver credentials.** The bridge never logs in to the Miniserver. States go to Loxone over UDP only; HTTP to Loxone is not offered.
- **Sender filter.** UDP commands are accepted only from the configured Miniserver address. The receiver listens on one address of Home Assistant (default: the main address). *All interfaces* is an option that you must select.
- **Webhook (optional, off by default).** Random 128-bit id, `local_only`, accepts only the Miniserver address by default, GET/POST only, body limited to 1 KB.
- **Strict input validation.** Datagrams are limited to 4 KB and 32 lines. Prefix and names must match allow-lists (`[A-Za-z0-9_-]`). Values must be numbers inside the Loxone light ranges. Only lights that the user mapped can be switched; unknown names are counted and ignored. Nothing is ever executed.
- **Least privilege for the export.** The action that creates Loxone Config templates (they contain the webhook id) is for administrators only.
- **No secrets in logs or diagnostics.** The webhook id, the Hue key, the Miniserver address and the receiver address are redacted.
- **No dependencies.** The logic uses the Python standard library only.

## Threat model (short)
| Threat | Mitigation |
|---|---|
| A device in the LAN sends fake UDP commands | Only the Miniserver address is accepted; only mapped lights can be switched |
| Spoofed sender address on UDP | UDP has no authentication: keep the bridge in a trusted network or VLAN; the worst case is switching mapped lights |
| A device in the LAN calls the webhook | Random id, local only, Miniserver address only (default) |
| Flood of datagrams | Size and line limits; messages are counted, not stored (the last 100 lines stay in memory for the page) |
| Feedback loop between Loxone and Home Assistant | Changes caused by Loxone are not sent back (default); at most one state per light per interval |
| Webhook id leak | Redacted in diagnostics; export for administrators only; change it by removing and adding the integration |
| Private data in the repository | Examples use invented names; captures are git-ignored; secret scan in CI |

UDP has no authentication. Use the sender filter and keep the ports closed to the internet.

## Updates

Known gaps in packages: critical and high within 7 days, all others within 30 days. A weekly check looks for them.
Every scanner must first find a planted error (`.github/scripts/security_check.py`). If it does not, the check is red.
