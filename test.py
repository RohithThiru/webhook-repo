from pymongo import MongoClient
from dotenv import load_dotenv
import os
import certifi
load_dotenv()
MONGO_URL = os.getenv("MONGO_URL")
client = MongoClient(
    MONGO_URL,
    tls=True,
    tlsCAFile=certifi.where(),   # 🔥 THIS FIXES IT
    serverSelectionTimeoutMS=5000
)
db = client["github_events"]
collection = db["events"]

collection.insert_one({"test": "ok"})
print("Insert successful")
