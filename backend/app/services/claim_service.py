import logging

from fastapi import HTTPException
from postgrest.exceptions import APIError

from app.core.database import get_database
from app.services.matching_service import evaluate_claim_pair

logger = logging.getLogger(__name__)


ACTIVE_STATUSES = ["open", "matched", "claim_pending"]


def execute_rpc(function, parameters):

    db = get_database()

    try:
        response = db.rpc(function, parameters).execute()

        return response.data

    except APIError as error:
        allowed_errors = {"PT400": 400, "PT403": 403, "PT404": 404, "PT409": 409}

        code = getattr(error, "code", None)

        if code in allowed_errors:
            raise HTTPException(status_code=allowed_errors[code], detail=error.message)

        logger.exception("Claim database operation failed")

        raise HTTPException(status_code=500, detail="Claim operation failed")


def get_report(report_id):

    db = get_database()

    response = (
        db.table("reports")
        .select("id,user_id,title,category,status,report_type")
        .eq("id", str(report_id))
        .limit(1)
        .execute()
    )

    if not response.data:
        raise HTTPException(status_code=404, detail="Report not found")

    return response.data[0]


def save_questions(user_id, report_id, data):

    return execute_rpc(
        "set_claim_questions",
        {
            "p_actor": str(user_id),
            "p_report": str(report_id),
            "p_questions": [
                question.model_dump(mode="json") for question in data.questions
            ],
        },
    )


def get_questions(report_id, user_id):

    db = get_database()

    report = get_report(report_id)

    is_owner = report["user_id"] == str(user_id)

    if report["report_type"] != "found":
        raise HTTPException(status_code=400, detail="Not a found item")

    if not is_owner and report["status"] not in ACTIVE_STATUSES:
        raise HTTPException(status_code=404, detail="Report not found")

    fields = "id,question"

    if is_owner:
        fields += ",expected_answer"

    response = (
        db.table("verification_questions")
        .select(fields)
        .eq("report_id", str(report_id))
        .order("created_at")
        .order("id")
        .execute()
    )

    return {"questions": response.data, "is_owner": is_owner}


def create_claim(user_id, data):

    db = get_database()

    found = (
        db.table("reports").select("*").eq("id", str(data.report_id)).limit(1).execute()
    ).data

    lost = (
        db.table("reports")
        .select("*")
        .eq("id", str(data.lost_report_id))
        .limit(1)
        .execute()
    ).data

    if not found or not lost:
        raise HTTPException(status_code=404, detail="Report not found")

    found = found[0]
    lost = lost[0]

    if found["report_type"] != "found":
        raise HTTPException(status_code=400, detail="Claims must target a found item")

    if lost["report_type"] != "lost":
        raise HTTPException(status_code=400, detail="Select a valid lost report")

    if lost["user_id"] != str(user_id):
        raise HTTPException(
            status_code=403, detail="You can only link your own lost report"
        )

    if lost["status"] not in ACTIVE_STATUSES:
        raise HTTPException(
            status_code=409, detail="The lost report is no longer active"
        )

    if found["status"] not in ACTIVE_STATUSES:
        raise HTTPException(
            status_code=409, detail="The found report is no longer active"
        )

    if lost["item_date"] > found["item_date"]:
        raise HTTPException(
            status_code=400, detail="The loss date cannot be after the found date"
        )

    return execute_rpc(
        "submit_item_claim",
        {
            "p_actor": str(user_id),
            "p_report": str(data.report_id),
            "p_lost_report": str(data.lost_report_id),
            "p_message": data.message,
            "p_answers": [answer.model_dump(mode="json") for answer in data.answers],
        },
    )


def get_claim(claim_id):

    db = get_database()

    response = db.table("claims").select("*").eq("id", str(claim_id)).limit(1).execute()

    if not response.data:
        raise HTTPException(status_code=404, detail="Claim not found")

    return response.data[0]


def get_claim_details(claim_id, user_id):

    db = get_database()

    claim = get_claim(claim_id)

    report = get_report(claim["report_id"])

    is_finder = report["user_id"] == str(user_id)

    is_claimant = claim["claimant_id"] == str(user_id)

    if not is_finder and not is_claimant:
        raise HTTPException(status_code=404, detail="Claim not found")

    answers = (
        db.table("claim_answers")
        .select("question_id,answer")
        .eq("claim_id", str(claim_id))
        .execute()
    ).data

    fields = "id,question"

    if is_finder:
        fields += ",expected_answer"

    questions = (
        db.table("verification_questions")
        .select(fields)
        .eq("report_id", report["id"])
        .execute()
    ).data

    question_map = {question["id"]: question for question in questions}

    verification = []

    for answer in answers:
        question = question_map.get(answer["question_id"])

        if question is None:
            continue

        verification.append({**question, "submitted_answer": answer["answer"]})

    evaluation = {
        "available": False,
        "reason": "No lost report linked",
    }

    if claim.get("lost_report_id"):
        try:
            evaluation = evaluate_claim_pair(
                claim["lost_report_id"],
                claim["report_id"],
            )
        except Exception:
            logger.exception("Claim evaluation failed")

            evaluation = {
                "available": False,
                "reason": "ML evaluation temporarily unavailable",
            }

    claim.pop("claimant_id", None)

    return {
        **claim,
        "report": {
            "id": report["id"],
            "title": report["title"],
            "category": report["category"],
            "status": report["status"],
        },
        "is_finder": is_finder,
        "is_claimant": is_claimant,
        "verification": verification,
    }


def list_submitted_claims(user_id, limit=20, offset=0):

    db = get_database()

    response = (
        db.table("claims")
        .select("id")
        .eq("claimant_id", str(user_id))
        .order("created_at", desc=True)
        .order("id")
        .range(offset, offset + limit - 1)
        .execute()
    )

    return [get_claim_details(claim["id"], user_id) for claim in response.data]


def list_received_claims(user_id, report_id, limit=20, offset=0):

    db = get_database()

    report = get_report(report_id)

    if report["user_id"] != str(user_id):
        raise HTTPException(status_code=404, detail="Report not found")

    response = (
        db.table("claims")
        .select("id")
        .eq("report_id", str(report_id))
        .order("created_at", desc=True)
        .order("id")
        .range(offset, offset + limit - 1)
        .execute()
    )

    return [get_claim_details(claim["id"], user_id) for claim in response.data]


def update_claim(user_id, claim_id, data):

    return execute_rpc(
        "transition_item_claim",
        {
            "p_actor": str(user_id),
            "p_claim": str(claim_id),
            "p_action": data.action,
            "p_note": data.note,
        },
    )
