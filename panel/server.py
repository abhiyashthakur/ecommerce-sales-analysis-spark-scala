#!/usr/bin/env python3

import json
import os
import signal
import subprocess
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


PROJECT_DIR = Path(os.environ.get(
    "SPARK_PROJECT_DIR",
    "/home/arya/ecommerce-sales-analysis-spark-scala",
))
SBT_PATH = os.environ.get("SBT_PATH", "/usr/local/bin/sbt")
PANEL_ORIGIN = os.environ.get(
    "PANEL_ORIGIN",
    "https://marketday-store.centralindia.cloudapp.azure.com",
)
RUN_TIMEOUT_SECONDS = 600
MAX_OUTPUT_CHARS = 100_000

state_lock = threading.Lock()
state = {
    "run_id": 0,
    "running": False,
    "started_at": None,
    "finished_at": None,
    "exit_code": None,
    "output": "",
}


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def append_output(text):
    with state_lock:
        state["output"] = (state["output"] + text)[-MAX_OUTPUT_CHARS:]


def run_analysis():
    env = os.environ.copy()
    env["SPARK_LOCAL_IP"] = "127.0.0.1"

    try:
        process = subprocess.Popen(
            [SBT_PATH, "run"],
            cwd=PROJECT_DIR,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            start_new_session=True,
        )
    except (OSError, subprocess.SubprocessError) as error:
        append_output(f"Could not start the analysis: {error}\n")
        with state_lock:
            state["running"] = False
            state["finished_at"] = utc_now()
            state["exit_code"] = 127
        return

    def collect_output():
        if process.stdout is None:
            return
        try:
            for line in process.stdout:
                append_output(line)
        finally:
            process.stdout.close()

    reader = threading.Thread(target=collect_output, daemon=True)
    reader.start()
    deadline = time.monotonic() + RUN_TIMEOUT_SECONDS
    timed_out = False

    while process.poll() is None:
        if time.monotonic() >= deadline:
            timed_out = True
            try:
                os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
            except ProcessLookupError:
                process.wait()
            break
        time.sleep(0.2)

    exit_code = process.wait()
    reader.join(timeout=10)
    if timed_out:
        append_output("\nAnalysis stopped after the 10-minute time limit.\n")

    with state_lock:
        state["running"] = False
        state["finished_at"] = utc_now()
        state["exit_code"] = 124 if timed_out else exit_code


class PanelHandler(BaseHTTPRequestHandler):
    server_version = "SparkDemoPanel"

    def log_message(self, _format, *_args):
        return

    def send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except BrokenPipeError:
            pass

    def do_GET(self):
        if urlsplit(self.path).path != "/status":
            self.send_json(404, {"error": "Not found"})
            return
        with state_lock:
            payload = dict(state)
        self.send_json(200, payload)

    def do_POST(self):
        if urlsplit(self.path).path != "/run":
            self.send_json(404, {"error": "Not found"})
            return
        if self.headers.get("Origin") != PANEL_ORIGIN:
            self.send_json(403, {"error": "Request origin is not allowed"})
            return
        if self.headers.get("X-Panel-Request") != "1":
            self.send_json(403, {"error": "Panel request header is required"})
            return
        if self.headers.get("Transfer-Encoding") is not None:
            self.send_json(400, {"error": "Request body must be empty"})
            return
        if self.headers.get("Content-Length", "0") not in ("", "0"):
            self.send_json(400, {"error": "Request body must be empty"})
            return

        with state_lock:
            if state["running"]:
                self.send_json(409, {"error": "An analysis is already running"})
                return
            state["run_id"] += 1
            state["running"] = True
            state["started_at"] = utc_now()
            state["finished_at"] = None
            state["exit_code"] = None
            state["output"] = ""
            run_id = state["run_id"]

        worker = threading.Thread(target=run_analysis, daemon=True)
        try:
            worker.start()
        except RuntimeError as error:
            with state_lock:
                state["running"] = False
                state["finished_at"] = utc_now()
                state["exit_code"] = 127
            self.send_json(500, {"error": f"Could not queue analysis: {error}"})
            return
        self.send_json(202, {"accepted": True, "run_id": run_id})


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8765), PanelHandler)
    server.serve_forever()
