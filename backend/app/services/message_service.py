from fastapi import HTTPException

from app.core.database import get_database
from app.services.claim_service import execute_rpc, get_claim, get_report


def require_conversation_access(claim_id, user_id):

    claim = get_claim(claim_id)

    report = get_report(claim["report_id"])

    user_id = str(user_id)

    is_participant = claim["claimant_id"] == user_id or report["user_id"] == user_id

    if not is_participant:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if claim["status"] not in ("approved", "completed"):
        raise HTTPException(
            status_code=403, detail="Chat becomes available after claim approval"
        )

    return claim, report


def list_conversations(user_id, limit=20, offset=0):

    return execute_rpc(
        "list_claim_conversations",
        {"p_actor": str(user_id), "p_limit": limit, "p_offset": offset},
    )


def get_message_history(claim_id, user_id, limit=50, offset=0):

    claim, report = require_conversation_access(claim_id, user_id)

    db = get_database()

    response = (
        db.table("messages")
        .select("id,sender_id,message,created_at")
        .eq("claim_id", str(claim_id))
        .order("created_at", desc=True)
        .order("id", desc=True)
        .range(offset, offset + limit - 1)
        .execute()
    )

    messages = []

    for item in reversed(response.data):
        messages.append(
            {
                "id": item["id"],
                "message": item["message"],
                "created_at": item["created_at"],
                "is_mine": (item["sender_id"] == str(user_id)),
            }
        )

    return {
        "claim_id": str(claim_id),
        "item_title": report["title"],
        "claim_status": claim["status"],
        "can_send": claim["status"] == "approved",
        "messages": messages,
        "limit": limit,
        "offset": offset,
    }


def send_message(user_id, data):

    claim, report = require_conversation_access(data.claim_id, user_id)

    if claim["status"] != "approved":
        raise HTTPException(status_code=403, detail="This conversation is read-only")

    return execute_rpc(
        "send_claim_message",
        {
            "p_actor": str(user_id),
            "p_claim": str(data.claim_id),
            "p_message": data.message,
        },
    )
