"""A UPnP announcer releases its thread and ports on stop().

Each case runs in a process of its own, with a time limit, on loopback only.
"""
import socket
import subprocess
import sys

import pytest

ANNOUNCER = '''
import socket, sys, time, types

from hivemind_presence import ssdp, upnp_server
from hivemind_presence.presence import LocalPresence

receiver, started = ("127.0.0.1", int(sys.argv[1])), sys.argv[2] == "started"


class Loopback(socket.socket):
    """Stays off the network: no multicast group, every datagram local."""

    def setsockopt(self, level, option, value):
        if option != socket.IP_ADD_MEMBERSHIP:
            super().setsockopt(level, option, value)

    def bind(self, address):
        super().bind(("127.0.0.1", 0))

    def sendto(self, data, address):
        return super().sendto(data, receiver)


ssdp.socket = types.SimpleNamespace(**vars(socket))
ssdp.socket.socket = Loopback


def bind_loopback(server):
    server.server_address = ("127.0.0.1", 0)
    server.socket.bind(server.server_address)
    server.server_address = server.socket.getsockname()


upnp_server.UPNPHTTPServerBase.server_bind = bind_loopback

presence = LocalPresence(upnp=True, zeroconf=False)
announcer = presence.upnp
ports = [(socket.SOCK_STREAM, announcer.upnp.server.server_address[1])]
if started:
    presence.start()
    while not announcer.ssdp.running:
        time.sleep(0.01)
    ports.append((socket.SOCK_DGRAM, announcer.ssdp.sock.getsockname()[1]))

presence.stop()
presence.stop()

assert not announcer.ssdp.is_alive()
for kind, port in ports:
    with socket.socket(socket.AF_INET, kind) as again:
        again.bind(("127.0.0.1", port))
print("stopped", flush=True)
'''


@pytest.mark.parametrize("state", ["started", "never-started"])
def test_stop_ends_the_process_and_frees_the_ports(state):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as receiver:
        receiver.bind(("127.0.0.1", 0))
        receiver.settimeout(5)

        done = subprocess.run(
            [sys.executable, "-c", ANNOUNCER,
             str(receiver.getsockname()[1]), state],
            capture_output=True, text=True, timeout=30)

        assert done.returncode == 0, done.stderr
        assert "stopped" in done.stdout
        if state == "started":
            assert b"NTS: ssdp:byebye" in receiver.recv(1024)
