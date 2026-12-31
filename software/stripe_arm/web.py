"""Control page for phone and PC: http://<name of the Raspberry Pi>.local:8080 in the same network."""
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import config as C
from .arm import ArmError
from .kinematics import Joints, forward

PAGE = os.path.join(os.path.dirname(__file__), 'page.html')


def serve(arm, port=C.WEB_PORT, simulated=False):
    low, high = forward(Joints(0, 0, 0, 0)), forward(Joints(0, C.LIFT[1], C.LIFT[1], C.SLIDE[1]))
    limits = dict(height=[20, 560], reach=[205, round(high.reach)], tilt=list(C.TILT), turn=list(C.TURN), claw=[0, C.CLAW_OPEN_WIDTH], simulated=simulated)
    limits['level'] = [round(low.height), round(high.height)]

    def in_background(job):
        def run():
            try:
                job()
            except ArmError as e:
                if arm.state in ('off', 'ready'):
                    arm.message = str(e)
        threading.Thread(target=run, daemon=True).start()

    def command(c):
        k = c.get('cmd')
        if k == 'goto':
            values = {a: float(c[a]) for a in ('height', 'reach', 'tilt', 'turn') if c.get(a) is not None}
            return arm.goto(**values, speed=float(c.get('speed', 1)))
        if k == 'claw':
            return arm.grip(float(c['width']), wait=False)
        if k == 'stop':
            return arm.stop()
        if k == 'emergency':
            return arm.emergency_stop()
        if k == 'park':
            return arm.park()
        if k == 'jog':
            return arm.jog(str(c['motor']), float(c['by']))
        if k == 'zero':
            return arm.zero_here(str(c['motor']))
        if k in ('home', 'off', 'reset'):
            if arm.state == 'homing':
                return 'Homing is running'
            return in_background({'home': arm.home, 'off': arm.off, 'reset': arm.reset}[k])
        return 'Unknown command'

    class Handler(BaseHTTPRequestHandler):
        def answer(self, body, kind='application/json', code=200):
            self.send_response(code)
            self.send_header('Content-Type', kind)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == '/':
                with open(PAGE, 'rb') as f:
                    self.answer(f.read(), 'text/html; charset=utf-8')
            elif self.path == '/state':
                self.answer(json.dumps({**arm.info(), 'limits': limits}).encode())
            else:
                self.answer(b'{}', code=404)

        def do_POST(self):
            # only JSON from the same page: keeps other web pages from moving the arm
            if self.path != '/cmd' or 'application/json' not in self.headers.get('Content-Type', ''):
                return self.answer(b'{}', code=404)
            try:
                why = command(json.loads(self.rfile.read(min(4096, int(self.headers.get('Content-Length', 0))))))
            except ArmError as e:
                why = str(e)
            except (ValueError, TypeError, KeyError, AttributeError) as e:
                why = f'Bad command: {e}'
            self.answer(json.dumps({'error': why}).encode())

        def log_message(self, *a):
            pass

    server = ThreadingHTTPServer(('0.0.0.0', port), Handler)
    server.daemon_threads = True
    return server
