from app.core.database import get_database


def list_all_reports(status=None, report_type=None, limit=20, offset=0):

    db = get_database()

    query = db.table("reports").select(
        "id,user_id,title,description,"
        "report_type,category,status,"
        "processing_status,item_date,"
        "created_at,updated_at",
        count="exact",
    )

    if status:
        query = query.eq("status", status)

    if report_type:
        query = query.eq("report_type", report_type)

    response = (
        query.order("created_at", desc=True)
        .order("id")
        .range(offset, offset + limit - 1)
        .execute()
    )

    return {"reports": response.data, "total": response.count or 0}


def list_users(limit=20, offset=0):

    db = get_database()

    response = (
        db.table("profiles")
        .select(
            "id,full_name,department,semester,created_at,user_roles(role)",
            count="exact",
        )
        .order("created_at", desc=True)
        .order("id")
        .range(offset, offset + limit - 1)
        .execute()
    )

    return {"users": response.data, "total": response.count or 0}


def list_audit_logs(limit=20, offset=0):

    db = get_database()

    response = (
        db.table("audit_logs")
        .select(
            "id,actor_id,action,entity_type,entity_id,details,created_at", count="exact"
        )
        .order("created_at", desc=True)
        .order("id")
        .range(offset, offset + limit - 1)
        .execute()
    )

    return {"logs": response.data, "total": response.count or 0}
