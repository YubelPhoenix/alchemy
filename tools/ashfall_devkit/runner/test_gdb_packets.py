"""RSP transport regressions; no emulator or gameplay claim."""
import unittest
from qt_driver import Gdb

def frame(s):
    b = s.encode('ascii')
    return b'$' + b + b'#' + f'{sum(b)&255:02x}'.encode()

class Wire:
    def __init__(self, chunks): self.chunks, self.sent = list(chunks), []
    def recv(self, n): return self.chunks.pop(0) if self.chunks else b''
    def sendall(self, b): self.sent.append(b)

def stub(*chunks):
    g = Gdb.__new__(Gdb); g.s = Wire(chunks); g._rx = b''; g._running = False
    return g

class Transport(unittest.TestCase):
    def test_fragmented_and_coalesced(self):
        p = frame('S02'); q = frame('3412')
        g = stub(b'+'+p[:4], p[4:]+q)
        self.assertEqual(g.read(0x02000000, 2), b'\x34\x12')
        self.assertEqual(g.s.sent.count(b'+'), 2)
    def test_bad_checksum_retransmit(self):
        g = stub(b'$abcd#00', frame('abcd'))
        self.assertEqual(g.read(0x02000000, 2), bytes.fromhex('abcd'))
        self.assertIn(b'-', g.s.sent)
    def test_interrupt_and_resume(self):
        g = stub(b'+', frame('T02thread:1;'), frame('ff'))
        g.resume(); g.resume(); g.halt(); g.halt()
        self.assertEqual(g.s.sent.count(b'$c#63'), 1)
        self.assertEqual(g.s.sent.count(b'\x03'), 1)
        self.assertEqual(g.read(0x02000000, 1), b'\xff')
    def test_invalid_length(self):
        g = stub(frame('01'))
        with self.assertRaisesRegex(IOError, 'invalid response'): g.read(0x02000000, 2)
    def test_closed_transport(self):
        with self.assertRaises(ConnectionError): stub().read(0, 1)

if __name__ == '__main__': unittest.main()
