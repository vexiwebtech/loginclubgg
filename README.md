# ClubGG Login / Session Worker

Windows worker that takes **login, join-club and logout** tasks from the dashboard
and carries them out in the ClubGG desktop client. Every result is backed by evidence
from the running app. A click alone never counts as success.

- **Login** is confirmed from the ClubGG/GGPass authentication response, captured by a
  local MITM proxy that forwards to the account's dashboard proxy.
- **Club joins** are confirmed by decoding ClubGG's native join response, captured through
  Windows `netsh trace`, plus a lobby check.
- Missing or unclear evidence is reported as `unconfirmed`. It never counts as success.

Registration (`register_animator`) lives in the separate registration worker. This repo
keeps `registration_flow/` only because the shared bot module and tests use it.

## Layout

```
clubgg_bot.py              Main bot: task loop, ClubGG UI automation, login/join/logout flows
login_flow/                Login worker entry point (run_login_worker.py) + dashboard contract
session_flow/              Session worker entry point used by the scheduled task
registration_flow/         Registration worker entry point + MITM result addon (shared code)
mitm_system_proxy.py       Local MITM proxy / Windows system-proxy management
auth_capture.py            Login verdicts from captured auth responses
login_verification.py      Login confirmation logic
join_verification.py       Club-join verdicts from decoded native events
club_native_decoder.py     ClubGG native protocol decoder (build-pinned)
native_codec.py            Native frame transform + checksum
native_capture.py          netsh capture around a join attempt
native_logout.py           Logout flow
tcp_capture.py             PCAPNG parser used by the decoder
proxy_preflight.py         Upstream proxy checks before launching ClubGG
session_preflight.py       Session readiness checks
session_checkpoint.py      Session state between tasks
verification_flow.py       Email-code flow (dashboard-supplied codes, resend)
coordinates.json           Click coordinates for the ClubGG window (resolution-specific)
screenshots/               UI templates for image matching (login/, club/, registration)
ops/                       Setup, launch, readiness and diagnostic scripts
tools/                     Coordinate / button recording helpers
tests/                     Unit tests (+ tests/fixtures)
```

## Requirements

- Windows Server / Windows 10+ x64, Python 3.11 x64
- ClubGG desktop client installed at `C:\Program Files\ClubGG`. The build must match
  the decoder: see `native_decoder_build_matches` in the readiness check.
- A real interactive console session and a GPU-backed primary display. On a VM with no
  GPU, use a Virtual Display Driver as the primary display. See `ops/NEW_SERVER_SETUP.md`.
- The worker must run **elevated**: synthetic input and `netsh trace` both need it.

## Setup

Full checklist: **[ops/NEW_SERVER_SETUP.md](ops/NEW_SERVER_SETUP.md)**. In short:

```powershell
# Administrator PowerShell, repo root
powershell -ExecutionPolicy Bypass -File ops\bootstrap_new_server.ps1   # .venv, deps, mitmproxy CA, .env
notepad .env                                                            # fill in from .env.example
.\.venv\Scripts\python.exe ops\check_session_setup.py --allow-non-admin  # expect "ready": true
```

Key `.env` values (see `.env.example`):

| Variable | Purpose |
|---|---|
| `API_BASE_URL`, `API_KEY` | Dashboard bot API |
| `SUPABASE_URL` | Realtime endpoint for instant task pickup (polling is the fallback) |
| `USE_MITM=1` | Required: login confirmation comes from the captured auth response |
| `USE_DASHBOARD_PROXY=1`, `REQUIRE_DASHBOARD_PROXY=1` | Each account runs through its dashboard proxy; never a direct connection |
| `NATIVE_CAPTURE_ENABLED=1` | Native join evidence (needs elevation) |
| `MANUAL_CODE_ENTRY=0`, `ENABLE_IMAP_CODE_POLLING=0` | Email codes come from the dashboard |
| `CLUBGG_EXE_PATH` | Only if ClubGG is not in the default location |

No proxy or account credentials go in `.env`. The dashboard sends them with each task.

## Running

```powershell
# interactive (asks for elevation if needed)
.\.venv\Scripts\python.exe login_flow\run_login_worker.py

# unattended, single instance, auto-restart (what the scheduled task runs)
ops\start_session_worker_forever.cmd
ops\register_worker_startup_task.ps1     # registers it as an elevated startup task
```

The worker runs in `WORKER_MODE=session`. It takes `login_animator`, `join_club`,
`resend_login_code` and `logout_animator`, and ignores registration tasks. Run only
**one** worker and **one** ClubGG per machine.

Task payloads, result fields and the backend's status rules are in
**[login_flow/DASHBOARD_INTEGRATION.md](login_flow/DASHBOARD_INTEGRATION.md)**.

### Login flow (summary)

1. The account and its proxy are fetched again. The proxy is checked, and the local MITM
   starts with that proxy upstream.
2. ClubGG launches. The bot waits for the Sign In screen, then enters email and password.
   It re-clicks Sign In if the email screen doesn't appear.
3. If GGPass asks for an email code, the bot polls the dashboard for it. It handles
   wrong or expired codes and resend requests.
4. Login is confirmed only by the captured authentication response. The post-login
   promotion is dismissed first, then `logged_in` is reported.
5. An optional `join_club` in the payload runs as a separate, separately verified step.

## Tests

```powershell
$env:PYTHONPATH = (Get-Location).Path
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

The tests are offline. No ClubGG, network or dashboard is needed. Captured protocol and
auth fixtures are in `tests/fixtures/`. They contain no credentials or tokens.

## Diagnostics

| Script | Use |
|---|---|
| `ops/check_session_setup.py` | Readiness report: CA trust, client build, coordinates, capture helpers, elevation |
| `ops/smoke_mitm_chain.py` | MITM → upstream proxy chain smoke test |
| `ops/watch_worker.ps1` | Watchdog that keeps the worker alive |
| `ops/capture_club_netsh.ps1` | Native capture used by the worker; also usable by hand |
| `ops/decode_club_capture.py`, `ops/verify_join_events.py` | Offline decode / verdict of a capture |
| `ops/analyze_club_tcp.py`, `ops/capture_receive_health.py` | Capture completeness diagnostics |
| `ops/set_vdd_primary.py`, `ops/set_vdd_dpi.py` | Make the virtual display primary / set its scale |
| `tools/record_login_button.py`, `tools/record_coords.py` | Re-record coordinates for a new resolution |

## Native join verification (notes)

- `club_native_decoder.py` decodes ClubGG's native club messages. Search is 1041/1042,
  join is 1051/1052, approval info is 1053 and join info is 1054. Only frames with a valid
  native checksum are accepted.
- The decoder is pinned to the analyzed client build by SHA-256. A ClubGG update needs
  renewed analysis before joins can be auto-confirmed again.
- A join counts as `confirmed` only when a correlated `Club_Join_RES` has `err_cd=0` and
  `is_auto_approve=true`. With auto-approval off, the result is `pending`.
- Missing replies and incomplete captures stay `unconfirmed`. A click never overrides
  the verdict.
- This only reads traffic. It does not patch, attach to or send commands to the client.
- `requirements-analysis.txt` lists optional offline tools (capstone, pefile). The
  worker doesn't need them at runtime.
