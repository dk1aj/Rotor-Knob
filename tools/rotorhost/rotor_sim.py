#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Local UDP stand-in for the accepted Yaesu-G1000DXC-Remote contract.

It returns a configured geographic AZ? reading and records explicit commands.
It deliberately does not simulate mechanics, movement, command acknowledgements,
or controller-side WSJT-X priority.
"""
from __future__ import annotations

import argparse
import socketserver
import threading
from dataclasses import dataclass

COMMANDS = {
    b"<PST><STOP>1</STOP></PST>": "STOP",
    b"<PST><PARK>1</PARK></PST>": "PARK",
}


def parse_az_reply(packet: bytes) -> float | None:
    """Strictly parse the controller's geographic-only AZ:x.y CR reply."""
    if not (packet.endswith(b"\r") or packet.endswith(b"\r\n")):
        return None
    body = packet[:-2] if packet.endswith(b"\r\n") else packet[:-1]
    if not body.startswith(b"AZ:"):
        return None
    try:
        value = float(body[3:].decode("ascii"))
    except (UnicodeDecodeError, ValueError):
        return None
    if not 0.0 <= value < 360.0:
        return None
    return value


@dataclass(frozen=True)
class Command:
    name: str
    payload: bytes
    peer: tuple[str, int]


class RotorSimulator:
    def __init__(self, host: str = "127.0.0.1", port: int = 12000,
                 azimuth: float = 72.0, authorized_ip: str | None = None,
                 drop_position: bool = False, malformed_position: bool = False):
        if not 0.0 <= azimuth < 360.0:
            raise ValueError("simulated geographic azimuth must be in [0, 360)")
        self.azimuth = azimuth
        self.authorized_ip = authorized_ip
        self.drop_position = drop_position
        self.malformed_position = malformed_position
        self.commands: list[Command] = []
        self.refused: list[tuple[bytes, tuple[str, int]]] = []
        self._lock = threading.Lock()
        owner = self

        class Handler(socketserver.BaseRequestHandler):
            def handle(self):
                packet, server_socket = self.request
                peer = (self.client_address[0], self.client_address[1])
                owner.handle(packet, peer, server_socket)

        self._server = socketserver.ThreadingUDPServer((host, port), Handler)
        self._server.daemon_threads = True
        self._thread: threading.Thread | None = None

    @property
    def address(self) -> tuple[str, int]:
        return self._server.server_address

    def start(self) -> "RotorSimulator":
        if self._thread is None:
            self._thread = threading.Thread(target=self._server.serve_forever,
                                           name="rotor-simulator", daemon=True)
            self._thread.start()
        return self

    def close(self) -> None:
        if self._thread is not None:
            self._server.shutdown()
            self._thread.join(timeout=2)
            self._thread = None
        self._server.server_close()

    def handle(self, packet: bytes, peer: tuple[str, int], server_socket) -> None:
        if packet == b"<PST>AZ?</PST>":
            if self.drop_position:
                return
            reply = (b"AZ:invalid\r" if self.malformed_position else
                     f"AZ:{(int(self.azimuth * 10 + 0.5) % 3600) / 10:.1f}\r".encode("ascii"))
            server_socket.sendto(reply, (peer[0], 12001))
            return

        name = COMMANDS.get(packet)
        if name is None and packet.startswith(b"<PST><AZIMUTH>") and packet.endswith(b"</AZIMUTH></PST>"):
            value = packet[len(b"<PST><AZIMUTH>"):-len(b"</AZIMUTH></PST>")]
            if value.isdigit() and 0 <= int(value) <= 450:
                name = "GO"

        if name is None:
            with self._lock:
                self.refused.append((packet, peer))
            return

        # STOP is handled before authorization in the inspected controller.
        if name in ("GO", "PARK"):
            if peer[1] != 12001 or (self.authorized_ip and peer[0] != self.authorized_ip):
                with self._lock:
                    self.refused.append((packet, peer))
                return

        with self._lock:
            self.commands.append(Command(name, packet, peer))

    def snapshot(self) -> tuple[Command, ...]:
        with self._lock:
            return tuple(self.commands)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="0.0.0.0", help="interface to listen on")
    parser.add_argument("--port", type=int, default=12000)
    parser.add_argument("--azimuth", type=float, default=72.0,
                        help="fixed simulated geographic AZ? response")
    parser.add_argument("--authorized-ip", help="IP permitted for GO/PARK from UDP 12001")
    parser.add_argument("--drop-position", action="store_true", help="time out AZ? queries")
    parser.add_argument("--malformed-position", action="store_true", help="send an invalid AZ? reply")
    args = parser.parse_args()
    sim = RotorSimulator(args.host, args.port, args.azimuth, args.authorized_ip,
                         args.drop_position, args.malformed_position).start()
    print(f"Rotor simulator listening on {sim.address[0]}:{sim.address[1]}; "
          f"geographic AZ={sim.azimuth:.1f}; no mechanical state or motion simulation")
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        sim.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
