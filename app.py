#!/usr/bin/env python3
"""Flask Web UI for RAG Agentic Retrieval System"""

import sys
import time
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Flask, render_template, request, jsonify
from src.agents.react_controller import ReactController
from src.utils.logger import get_logger

app = Flask(__name__)
logger = get_logger("flask_app")

controller = ReactController()


@app.route("/")
def index():
    """Serve the main UI page"""
    return render_template("index.html")


@app.route("/api/query", methods=["POST"])
def query():
    """Process a user query and return the answer with thinking process"""
    data = request.get_json()
    query_text = data.get("query", "").strip()

    if not query_text:
        return jsonify({"error": "Query is required"}), 400

    start_time = time.time()
    thinking = []

    # Use a custom response handler to capture the thinking process
    class ResponseCapture:
        def __init__(self):
            self.accumulated_response = ""

        def write(self, text):
            self.accumulated_response += text

    # Override print in the controller to capture thinking
    original_stdout = sys.stdout
    sys.stdout = capture = ResponseCapture()

    try:
        answer = controller.process(query_text)
    finally:
        sys.stdout = original_stdout

    elapsed_time = time.time() - start_time

    # Parse the thinking from captured output
    thinking_blocks = capture.accumulated_response

    state = controller.get_state()

    return jsonify({
        "answer": answer,
        "thinking": thinking_blocks,
        "stats": {
            "iterations": state["iteration"],
            "actions": state["actions"],
            "total_time": f"{elapsed_time:.2f}s"
        }
    })


if __name__ == "__main__":
    print("=" * 60)
    print("RAG Agentic Retrieval Web UI")
    print("=" * 60)
    print("Open http://localhost:5000 in your browser")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    app.run(debug=True, port=5000, host="0.0.0.0")