"""Talks to Klipper through its local socket. Klipper turns the commands into step pulses on the motor board."""
import json
import queue
import socket
import threading
import time

END = b'\x03'       # Klipper ends every message with this byte


class KlipperError(Exception):
    pass


class Klipper:
    """Real connection. The simulated one in sim.py has the same methods."""

    now = staticmethod(time.monotonic)
    sleep = staticmethod(time.sleep)

    def __init__(self, path):
        self.path = path
        self.sock = None
        self.next_id = 0
        self.waiting = {}
        self.lock = threading.Lock()

    def connect(self):
        self.close()
        s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            s.connect(self.path)
        except OSError as e:
            s.close()
            raise KlipperError('Klipper is not running') from e
        self.sock = s
        threading.Thread(target=self._read, args=(s,), daemon=True).start()

    def close(self):
        s, self.sock = self.sock, None
        if s:
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            s.close()

    def _read(self, s):
        rest = b''
        while True:
            try:
                data = s.recv(65536)
            except OSError:
                data = b''
            if not data:
                break
            *messages, rest = (rest + data).split(END)
            for m in messages:
                answer = json.loads(m)
                box = self.waiting.pop(answer.get('id'), None)
                if box:
                    box.put(answer)
        if self.sock is s:
            self.sock = None
        for box in list(self.waiting.values()):
            box.put({'error': {'message': 'the connection to Klipper was lost'}})

    def call(self, method, timeout=30.0, **params):
        if not self.sock:
            self.connect()
        box = queue.Queue()
        with self.lock:
            self.next_id += 1
            n = self.next_id
            self.waiting[n] = box
            try:
                self.sock.sendall(json.dumps({'id': n, 'method': method, 'params': params}).encode() + END)
            except (OSError, AttributeError) as e:
                self.waiting.pop(n, None)
                self.close()
                raise KlipperError('the connection to Klipper was lost') from e
        try:
            answer = box.get(timeout=timeout)
        except queue.Empty:
            self.waiting.pop(n, None)
            raise KlipperError(f'no answer from Klipper to {method}') from None
        if 'error' in answer:
            e = answer['error']
            raise KlipperError(e.get('message', str(e)) if isinstance(e, dict) else str(e))
        return answer.get('result') or {}

    def state(self):
        """('ready' | 'startup' | 'shutdown' | 'error' | 'offline', text)"""
        try:
            r = self.call('info', 5.0)
        except KlipperError as e:
            return 'offline', str(e)
        return r.get('state', 'offline'), r.get('state_message', '').strip()

    def position(self):
        """Positions of the four motors at this moment."""
        return self.call('objects/query', 5.0, objects={'stripe_arm': ['position']})['status']['stripe_arm']['position']

    def board_temperature(self):
        try:
            r = self.call('objects/query', 5.0, objects={'temperature_sensor motor_board': ['temperature']})
            return r['status']['temperature_sensor motor_board']['temperature']
        except (KlipperError, KeyError):
            return None
