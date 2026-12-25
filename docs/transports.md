# Transports
<!-- agent-hint
covers: the mDNS record, the UPnP and SSDP exchange, ports and limits
source: hivemind_presence/zero.py, hivemind_presence/ssdp.py, hivemind_presence/upnp_server.py, hivemind_presence/utils.py
generated: no
verify: python3 docs/check_examples.py
see: command-line.md
-->

This page tells what each transport sends, for firewall rules and for other
clients.

| Transport | Command line default | Class default | Needs |
| --- | --- | --- | --- |
| mDNS | on | on | the `zeroconf` library |
| UPnP and SSDP | off | off in `LocalPresence`, on in `LocalDiscovery` | the `upnpclient` library, which the package installs |

The announced host is the local address that the machine uses to reach
`10.255.255.255`. This is usually the address of the interface of the default
route. A more specific route to `10.255.255.255`, for example a VPN route for
`10.0.0.0/8`, can change it. The host is `127.0.0.1` when the socket call to that
address fails, for example when the machine has no route to it.

## mDNS

The announcer registers one service of type `_http._tcp.local.`. mDNS uses UDP
port 5353. The instance name is ` - <name>._http._tcp.local.`, so give each
announcer its own name. The record has these properties:

<!-- table: mdns -->
| Property | Value |
| --- | --- |
| `type` | the service type, `HiveMind-websocket` by default |
| `name` | the friendly name |
| `ssl` | `True` or `False` |
| `host` | the host address |
| `port` | the server port |

The `--service-type` value is the `type` property, not the mDNS service type. The
scanner keeps a record when `type` matches. A record with no `ssl` property is a
node without TLS.

## UPnP and SSDP

The announcer runs an SSDP server and a small HTTP server. The scanner searches
with `upnpclient`. It reads the description file of each device whose model name
holds `HiveMind`. It keeps the device when the service type matches.

<!-- table: upnp -->
| Item | Value |
| --- | --- |
| SSDP multicast group | `239.255.255.250` |
| SSDP UDP port | `1900` |
| HTTP TCP port | `8088` |
| Description file | `/device.xml` |
| Service description file | `/scpd.xml` |
| SSDP search target | `upnp:<service type>` |
| Model name | `HiveMind` |
| Service type in the description | `urn:jarbasAi:HiveMind:service:<service type>` |

The HTTP port is fixed. The service entry in `device.xml` holds the host, the port
and the TLS flag. The repository has no active end-to-end test of UPnP discovery.

## Limits of a scan

- `LocalDiscovery` keeps a node in `nodes` after the node leaves the network.
- `LocalDiscovery` does not take an mDNS update of a record that it has.

---
[← Python API](python.md) · [Home](index.md)
