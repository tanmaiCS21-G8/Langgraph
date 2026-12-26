# Knowledge Base: Stores information about common customer issues

KNOWLEDGE_BASE = [
    {
        "id": "KB001",
        "category": "billing",
        "content": "Refund requests are reviewed before approval. Never promise an immediate refund."
    },
    {
        "id": "KB002",
        "category": "billing",
        "content": "For duplicate charges, verify transaction details before giving a solution."
    },
    {
        "id": "KB003",
        "category": "bug",
        "content": "For technical issues, ask for the error message and steps to reproduce the problem."
    },
    {
        "id": "KB004",
        "category": "access",
        "content": "For login issues, guide customers through password reset and account verification."
    },
    {
        "id": "KB005",
        "category": "access",
        "content": "Never ask customers to share their passwords or OTPs."
    },
    {
        "id": "KB006",
        "category": "other",
        "content": "For general queries, provide clear information and contact the relevant support team."
    }
]


# Retrieve documents related to the ticket category
def retrieve_documents(category, message, limit=3):

    results = []

    # Find documents matching the category
    for doc in KNOWLEDGE_BASE:
        if doc["category"] == category:
            results.append(doc)

    # Return only the required number of documents
    return results[:limit]