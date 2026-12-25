# AGENTS.md

HiveMind-presence announces a HiveMind server on the local network and finds it
from another device. It gives the host, the port, the name and the TLS flag. It
does not implement the HiveMind protocol.

## Map

| Path | Content |
| --- | --- |
| `hivemind_presence/presence.py` | `LocalPresence`, the announce side |
| `hivemind_presence/discovery.py` | `LocalDiscovery`, the scan side |
| `hivemind_presence/devices.py` | `HiveMindNode` and `connect()` |
| `hivemind_presence/zero.py` | mDNS announcer and scanner |
| `hivemind_presence/ssdp.py` | SSDP server |
| `hivemind_presence/upnp_server.py` | UPnP HTTP server, announcer and scanner |
| `hivemind_presence/scripts.py` | the `hivemind-presence` command |
| `hivemind_presence/version.py` | version, written by the release workflows |
| `tests/unit/` | tests that stay off the network |
| `tests/e2e/` | hivescope tests and a real mDNS announce and scan |
| `scripts/` | version bump scripts |
| `docs/` | user documentation and `check_examples.py` |

## Commands

```bash
uv venv .venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest tests/ -v                          # build-tests.yml
uvx ruff@0.15.22 check . --exclude _gh_automations  # lint.yml
python3 docs/check_examples.py                      # pages against the source
```

`pyproject.toml` loads `hivescope.pytest_fixtures` through `addopts`, so a test
run needs the `test` extra. Call `pytest`, not `python -m pytest`, which puts the
working tree on the import path.

`coverage.yml` runs the same tests with a coverage report. `license_check.yml`,
`pip_audit.yml` and `repo-health.yml` check licenses, dependencies and repository
files. `release-preview.yml` shows the predicted next version on the pull
request.

## Rules that the tests enforce

- `LocalDiscovery` raises `ValueError` with both transports off.
- A missing `zeroconf` library gives a warning, not an error. Keep the import
  lazy.
- The announced `ssl` value is a bool. A record with no `ssl` means no TLS.
- `LocalPresence.stop()` ends the UPnP threads, sends the SSDP byebye and frees
  the ports. A second call is safe.
- Each `SSDPServer` keeps its own list of services.
- `HiveMindNode.connect()` uses the identity of the `hivemind-presence`
  application when the caller gives none.

`docs/check_examples.py` also fails when `zeroconf` is a required dependency. In
a table with a `<!-- table: ... -->` marker, it compares the names, the defaults,
the option types and the UPnP values with the source. It does not compare the
effect text, the mDNS values or the property values. In a table with no marker,
it compares only the default of `scan()`.

## Release files

`release_workflow.yml` and `publish_stable.yml` write `version.py`, and
`release_workflow.yml` also writes `CHANGELOG.md`. Do not edit either by hand.
`conventional-label.yaml` labels a pull request from its conventional title.
