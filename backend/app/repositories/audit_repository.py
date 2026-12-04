from app.database import get_database

def write_audit(document):
    get_database()["audit_logs"].insert_one(document)
