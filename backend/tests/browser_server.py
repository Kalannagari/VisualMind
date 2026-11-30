"""Browser integration server with isolated S3 and a deterministic inference endpoint."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

import boto3
import uvicorn
from moto import mock_aws
from test_generation import EXPLANATION, INTENT
from test_scenes import SCENE


class Inference(BaseHTTPRequestHandler):
    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        system = req["messages"][0]["content"]
        if "Identify the learning goal" in system:
            result = INTENT
        elif "Build one scene per chapter" in system:
            result = {
                "scenes": [
                    SCENE,
                    {**SCENE, "id": "motion", "sequence": 2, "title": "Forward motion"},
                ]
            }
        elif "Answer the question" in system:
            result = {
                "answer": "Gravity changes direction.",
                "quiz": [
                    {
                        "kind": "short_answer",
                        "question": "What bends the path?",
                        "choices": [],
                        "answer": "Gravity",
                        "explanation": "Gravity accelerates objects inward.",
                    }
                ],
            }
        else:
            result = {
                **EXPLANATION,
                "chapters": [
                    *EXPLANATION["chapters"],
                    {**EXPLANATION["chapters"][0], "sequence": 2, "title": "Velocity"},
                ],
            }
        raw = json.dumps(
            {
                "choices": [{"message": {"content": json.dumps(result)}}],
                "usage": {"total_tokens": 8},
            }
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    if not os.getenv("TEST_DATABASE_URL"):
        raise SystemExit("Set TEST_DATABASE_URL to a disposable migrated database")
    fake = ThreadingHTTPServer(("127.0.0.1", 0), Inference)
    Thread(target=fake.serve_forever, daemon=True).start()
    os.environ.update(
        DATABASE_URL=os.environ["TEST_DATABASE_URL"],
        OPENAI_API_KEY="test",
        AI_SCENE_PLANNING="model",
        AI_BASE_URL=f"http://127.0.0.1:{fake.server_port}",
        S3_BUCKET="visualmind-e2e",
        REQUESTS_PER_MINUTE="10000",
        STATIC_DIR=str(Path("../frontend/out").resolve()),
    )
    with mock_aws():
        boto3.client("s3", region_name="us-east-1").create_bucket(
            Bucket="visualmind-e2e"
        )
        uvicorn.run(
            "app.main:create_app",
            factory=True,
            host="127.0.0.1",
            port=3199,
            access_log=False,
        )
