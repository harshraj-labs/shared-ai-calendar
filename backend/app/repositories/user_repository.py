from app.database import get_database

def save_credentials(email, data):
    get_database()["users"].update_one({"email": email}, {"$set": {"credentials": data}}, upsert=True)

def get_credentials(email):
    return get_database()["users"].find_one({"email": email}, {"_id": 0})
