from flask import Flask, request, jsonify
from pymongo import MongoClient
from dotenv import load_dotenv
import os
from flask_cors import CORS
import certifi

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")
if not MONGO_URL:
    raise RuntimeError("MONGO_URL is not set in .env")


app = Flask(__name__)
CORS(app)
try:
    client = MongoClient(MONGO_URL)
    db = client["github_events"]
    collection = db["events"]

    # simple ping to verify connection
    client.admin.command("ping")
    print("Connected to MongoDB")

except Exception as e:
    raise RuntimeError(f"MongoDB connection failed: {e}")


def handle_push(payload):
    """
    Handles GitHub PUSH event
    """
    head_commit = payload.get("head_commit")

    doc = {
        "event_type": "PUSH",
        "author": payload["pusher"]["name"],
        "from_branch": None,
        "to_branch": payload["ref"].split("/")[-1],
        "timestamp": head_commit["timestamp"] if head_commit else payload["created_at"]
    }

    collection.insert_one(doc)


def handle_pull_request(payload):
    """
    Handles GitHub PULL REQUEST & MERGE events
    """
    pr = payload["pull_request"]
    action = payload["action"]

    if action == "opened":
        doc = {
            "event_type": "PULL_REQUEST",
            "author": pr["user"]["login"],
            "from_branch": pr["head"]["ref"],
            "to_branch": pr["base"]["ref"],
            "timestamp": pr["created_at"]
        }
        collection.insert_one(doc)

    elif action == "closed" and pr.get("merged"):
        doc = {
            "event_type": "MERGE",
            "author": pr["merged_by"]["login"],
            "from_branch": pr["head"]["ref"],
            "to_branch": pr["base"]["ref"],
            "timestamp": pr["merged_at"]
        }
        collection.insert_one(doc)

@app.route("/webhook/github", methods=["POST"])
def github_webhook():
    try:
        event = request.headers.get("X-GitHub-Event")
        payload = request.get_json()

        if not event or not payload:
            return jsonify({"error": "Invalid webhook payload"}), 400

        if event == "push":
            handle_push(payload)

        elif event == "pull_request":
            handle_pull_request(payload)

        return jsonify({"status": "ok"}), 200

    except Exception as e:
        print("Webhook error:", str(e))
        return jsonify({"error": "Internal server error"}), 500


@app.route("/events", methods=["GET"])
def get_events():
    events = list(
        collection.find({}, {"_id": 0})
        .sort("timestamp", -1)
        .limit(10)
    )
    return jsonify(events), 200


@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)


