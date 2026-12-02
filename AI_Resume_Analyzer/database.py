
import os
from pymongo import MongoClient, DESCENDING
from pymongo.errors import PyMongoError

MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/"
)

_client = None


def get_database():
    global _client

    if _client is None:
        _client = MongoClient(
            MONGO_URI,
            serverSelectionTimeoutMS=3000
        )

    _client.admin.command("ping")

    return _client["AIResumeAnalyzer"]


def get_users_collection():
    collection = get_database()["users"]

    # Email must be unique
    collection.create_index("email", unique=True)

    return collection


def get_analyses_collection():
    return get_database()["analyses"]


# CREATE NEW USER
def create_user(username, email, password_hash):

    result = get_users_collection().insert_one({
        "username": username,
        "email": email,
        "password_hash": password_hash
    })

    return result.inserted_id


# FIND USER
def get_user_by_email(email):

    return get_users_collection().find_one({
        "email": email
    })


# SAVE RESUME ANALYSIS
def save_analysis(result, user_id):

    try:
        document = result.copy()
        document["user_id"] = str(user_id)

        get_analyses_collection().insert_one(document)

        return True

    except PyMongoError as error:
        print("MongoDB save error:", error)
        return False


# GET USER'S OWN HISTORY
def get_history(user_id):

    try:
        return list(
            get_analyses_collection()
            .find(
                {"user_id": str(user_id)},
                {"_id": 0, "user_id": 0}
            )
            .sort("_id", DESCENDING)
            .limit(20)
        )

    except PyMongoError as error:
        print("MongoDB history error:", error)
        return []
