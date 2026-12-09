"""Tiny Flask API used as the demo application for the CI/CD pipeline."""
import os
from flask import Flask, jsonify, request

app = Flask(__name__)

# In-memory store (kept simple on purpose - the focus is the pipeline, not the DB)
TASKS = []
APP_VERSION = os.getenv("APP_VERSION", "dev")


@app.get("/")
def index():
    return jsonify(message="Hello from the DevOps CI/CD mini project!", version=APP_VERSION)


@app.get("/health")
def health():
    """Used by Docker HEALTHCHECK and by the pipeline smoke test."""
    return jsonify(status="ok"), 200


@app.get("/api/tasks")
def list_tasks():
    return jsonify(TASKS)


@app.post("/api/tasks")
def add_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify(error="title is required"), 400
    task = {"id": len(TASKS) + 1, "title": title, "done": False}
    TASKS.append(task)
    return jsonify(task), 201


if __name__ == "__main__":
    # Container must listen on all interfaces
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))  # nosec B104
