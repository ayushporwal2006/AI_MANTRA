import os
from datetime import datetime, timezone
from urllib.parse import quote_plus

from pymongo import MongoClient


def mongo_uri():
    uri = os.getenv("MONGO_URI")
    if uri:
        return uri
    password = os.getenv("MONGO_PASSWORD")
    if not password:
        return None
    user = os.getenv("MONGO_USER", "aayu71986_db_user")
    return (
        f"mongodb+srv://{quote_plus(user)}:{quote_plus(password)}"
        "@cluster0.u9iplrj.mongodb.net/"
    )


def get_database():
    uri = mongo_uri()
    if not uri:
        return None
    client = MongoClient(
        uri,
        serverSelectionTimeoutMS=int(os.getenv("MONGO_TIMEOUT_MS", "5000")),
    )
    database_name = os.getenv("MONGO_DB", "sample_mflix")
    return client[database_name]


def ping_database():
    database = get_database()
    if database is None:
        return False, "MongoDB is not configured"
    try:
        database.command("ping")
        return True, "MongoDB connected"
    except Exception as exc:
        return False, f"MongoDB connection failed: {exc}"


def save_workflow_run(run):
    database = get_database()
    if database is None:
        return None
    document = {
        "created_at": datetime.now(timezone.utc),
        "dataset_id": run["dataset_id"],
        "objective": run["objective"],
        "task": run["task"],
        "target": run["target"],
        "best": run["best"],
        "metrics": run["metrics"],
        "scores": run["scores"],
        "logs": run["logs"],
    }
    return database["workflow_runs"].insert_one(document).inserted_id
