# SPDX-License-Identifier: Apache-2.0
import socket
import unittest

from rotor_sim import RotorSimulator, parse_az_reply


class RotorSimulatorTests(unittest.TestCase):
    def setUp(self):
        self.sim = RotorSimulator(port=0, azimuth=72.4, authorized_ip="127.0.0.1").start()
        self.knob = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.knob.bind(("127.0.0.1", 12001))
        self.knob.settimeout(0.5)

    def tearDown(self):
        self.knob.close()
        self.sim.close()

    def test_geographic_query_reply_uses_udp_12001_and_does_not_move(self):
        self.knob.sendto(b"<PST>AZ?</PST>", self.sim.address)
        reply, peer = self.knob.recvfrom(128)
        self.assertEqual(peer[1], self.sim.address[1])
        self.assertEqual(parse_az_reply(reply), 72.4)
        self.assertEqual(self.sim.snapshot(), ())

    def test_bare_query_rejected_and_rounding_wraps(self):
        self.knob.sendto(b"AZ?", self.sim.address)
        with self.assertRaises(TimeoutError):
            self.knob.recvfrom(128)
        self.sim.azimuth = 359.99
        self.knob.sendto(b"<PST>AZ?</PST>", self.sim.address)
        reply, _ = self.knob.recvfrom(128)
        self.assertEqual(reply, b"AZ:0.0\r")
        self.assertEqual(self.sim.snapshot(), ())

    def test_explicit_commands_and_authorized_source(self):
        for count, packet in enumerate((b"<PST><AZIMUTH>128</AZIMUTH></PST>",
                                       b"<PST><STOP>1</STOP></PST>",
                                       b"<PST><PARK>1</PARK></PST>"), 1):
            self.knob.sendto(packet, self.sim.address)
            self._wait_commands(count)
        self.assertEqual([x.name for x in self.sim.snapshot()], ["GO", "STOP", "PARK"])
        self.assertTrue(all(x.peer[1] == 12001 for x in self.sim.snapshot()))

    def test_wrong_source_port_cannot_go_or_park_but_stop_is_accepted(self):
        other = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        other.bind(("127.0.0.1", 0))
        other.sendto(b"<PST><AZIMUTH>200</AZIMUTH></PST>", self.sim.address)
        other.sendto(b"<PST><PARK>1</PARK></PST>", self.sim.address)
        other.sendto(b"<PST><STOP>1</STOP></PST>", self.sim.address)
        other.close()
        self._wait_commands(1, refused=2)
        self.assertEqual([x.name for x in self.sim.snapshot()], ["STOP"])
        self.assertEqual(len(self.sim.refused), 2)

    def test_missing_and_malformed_position_are_not_zero(self):
        self.sim.drop_position = True
        self.knob.sendto(b"<PST>AZ?</PST>", self.sim.address)
        with self.assertRaises(TimeoutError):
            self.knob.recvfrom(128)
        self.sim.drop_position = False
        self.sim.malformed_position = True
        self.knob.sendto(b"<PST>AZ?</PST>", self.sim.address)
        reply, _ = self.knob.recvfrom(128)
        self.assertIsNone(parse_az_reply(reply))

    def test_parser_rejects_bad_or_out_of_range_data(self):
        for packet in (b"AZ:360.0\r", b"AZ:-1.0\r", b"AZ:nan\r", b"AZ:12.3", b"NO:12.3\r"):
            self.assertIsNone(parse_az_reply(packet), packet)
        self.assertEqual(parse_az_reply(b"AZ:359.9\r\n"), 359.9)

    def _wait_commands(self, count, refused=0):
        import time
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline and (len(self.sim.snapshot()) < count or len(self.sim.refused) < refused):
            time.sleep(0.005)


if __name__ == "__main__":
    unittest.main()
