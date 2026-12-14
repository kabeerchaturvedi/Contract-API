from pymongo import MongoClient

from .config import MONGO_URI

client = MongoClient(MONGO_URI)
db = client["mydb"]

# Collections
contracts_collection = db["contracts"]
analysis_collection = db["analysis"]


def init_db():
    # Create indexes for collections if needed
    contracts_collection.create_index("filename", unique=True)
    analysis_collection.create_index("contract_id")
