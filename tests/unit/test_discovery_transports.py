"""Transport behaviour that needs no network: nothing is announced or scanned."""
import logging
import socket
import sys

import pytest
from zeroconf import ServiceStateChange

from hivemind_presence import ssdp
from hivemind_presence.discovery import LocalDiscovery
from hivemind_presence.presence import LocalPresence
from hivemind_presence.zero import ZeroConfAnnounce


class _Records:
    """Stand-in for Zeroconf: hands out the record an announcer built."""

    def __init__(self, info):
        self.info = info

    def get_service_info(self, service_type, name):
        return self.info


@pytest.mark.parametrize("ssl", [True, False])
def test_mdns_node_keeps_the_announced_ssl(ssl):
    info = ZeroConfAnnounce(host="127.0.0.1", ssl=ssl).info
    discovery = LocalDiscovery(upnp=False, zeroconf=True)
    found = []
    discovery.on_new_node = found.append

    discovery.zero.on_service_state_change(
        _Records(info), info.type, info.name, ServiceStateChange.Added)

    assert [node.ssl for node in found] == [ssl]


def test_default_on_new_node_accepts_a_node():
    info = ZeroConfAnnounce(host="127.0.0.1").info
    discovery = LocalDiscovery(upnp=False, zeroconf=True)

    discovery.zero.on_service_state_change(
        _Records(info), info.type, info.name, ServiceStateChange.Added)

    assert list(discovery.nodes) == ["127.0.0.1:5678"]


def test_byebye_sends_a_datagram(monkeypatch):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver, \
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(5)
        # loopback in place of the multicast group
        monkeypatch.setattr(ssdp, "SSDP_ADDR", "127.0.0.1")
        monkeypatch.setattr(ssdp, "SSDP_PORT", receiver.getsockname()[1])
        monkeypatch.setattr(ssdp.SSDPServer, "known", {})
        server = ssdp.SSDPServer()
        server.register("local", "uuid:x", "upnp:x", "http://127.0.0.1/d.xml")
        server.sock = sender

        server.do_byebye("uuid:x")

        assert b"NTS: ssdp:byebye" in receiver.recv(1024)


@pytest.mark.parametrize("cls", [LocalPresence, LocalDiscovery])
def test_missing_zeroconf_is_logged(cls, monkeypatch, caplog):
    monkeypatch.setitem(sys.modules, "hivemind_presence.zero", None)

    with caplog.at_level(logging.WARNING, logger="HiveMind-presence"):
        obj = cls(upnp=False, zeroconf=True)

    assert obj.zero is None
    assert "zeroconf is not available" in caplog.text
