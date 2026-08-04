import os
from datetime import datetime, timezone
from bson import ObjectId
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import DuplicateKeyError
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI"))

db = client[os.getenv("DB_NAME", "helpdesk_ai")]

# databases
users = db.users
tickets = db.tickets
email_logs = db.email_logs
counters = db.counters


def ping_db():
    return client.admin.command("ping")


def create_user(employee_id: str, email: str, hashed_password: str, name: str | None = None):
    display_name = name or email.split("@")[0].replace(".", " ").replace("_", " ").title()
    doc = {
        "employee_id": employee_id,
        "email": email,
        "hashed_password": hashed_password,
        "name": display_name,
        "department": "Engineering",
        "role": "employee",
        "created_at": datetime.now(),
    }
    try:
        users.insert_one(doc)
    except DuplicateKeyError:
        raise ValueError("An account with that employee ID or email already exists.")
    return doc

# just email
def get_user_by_email(email: str):
    return users.find_one({"email": email})

# USER
def get_user_profile(employee_id :str):
    return users.find_one({"employee_id":employee_id},{"_id":0})

# TICKET
def get_recent_tickets(employee_id:str, limit:int = 3):
    cursor = tickets.find({"employee_id":employee_id},{"_id":0}).sort("created_at",-1).limit(limit)
    return list(cursor)


def next_ticket_id():
    doc = counters.find_one_and_update(
        {"_id":"ticket_id"},
        {"$inc":{"seq": 1}},
        upsert = True,
        return_document=ReturnDocument.AFTER
    )
    return f"TKT-{doc['seq']:06d}"

def create_ticket(employee_id : str, email: str, draft: dict):
    ticket_id = next_ticket_id()
    ticket={
        "ticket_id": ticket_id,
        "employee_id":employee_id,
        "email": email,
        "category": draft["category"],
        "subcategory": draft["subcategory"],
        "priority": draft["priority"],
        "summary":draft["summary"],
        "description": draft["description"],
        "status":"New",
        "created_at": datetime.now()
    }
    result = tickets.insert_one(ticket)

    ticket["_id"] = str(result.inserted_id)

    return ticket

 
def log_email(ticket_id:str, email:str,status :str,error :str =""):
    email_logs.insert_one({
        "ticket_id":ticket_id,
        "email":email,
        "status":status,
        "error":error,
        "created_at":datetime.now(timezone.utc)
    })
