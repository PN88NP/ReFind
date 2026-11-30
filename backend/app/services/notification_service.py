from app.core.database import get_database


def notify_match(match, lost, found):

    db = get_database()

    notifications = [
        {
            "user_id": lost["user_id"],
            "match_id": match["id"],
            "type": "match",
            "title": "Potential match found!",
            "message": (f"A found item may match your report: {lost['title']}"),
            "related_report_id": lost["id"],
        },
        {
            "user_id": found["user_id"],
            "match_id": match["id"],
            "type": "match",
            "title": "Possible owner identified",
            "message": (f"A lost item report may match your report: {found['title']}"),
            "related_report_id": found["id"],
        },
    ]

    (
        db.table("notifications")
        .upsert(notifications, on_conflict="user_id,match_id", ignore_duplicates=True)
        .execute()
    )


def list_notifications(user_id, unread_only=False, limit=20, offset=0):

    db = get_database()

    query = (
        db.table("notifications")
        .select(
            "id,type,title,message,"
            "related_report_id,match_id,"
            "claim_id,is_read,created_at"
        )
        .eq("user_id", str(user_id))
    )

    if unread_only:
        query = query.eq("is_read", False)

    response = (
        query.order("created_at", desc=True)
        .order("id", desc=True)
        .range(offset, offset + limit - 1)
        .execute()
    )

    return response.data


def get_unread_count(user_id):

    db = get_database()

    response = (
        db.table("notifications")
        .select("id", count="exact")
        .eq("user_id", str(user_id))
        .eq("is_read", False)
        .limit(1)
        .execute()
    )

    return response.count or 0


def mark_notification_read(user_id, notification_id):

    db = get_database()

    response = (
        db.table("notifications")
        .update({"is_read": True})
        .eq("id", str(notification_id))
        .eq("user_id", str(user_id))
        .execute()
    )

    return bool(response.data)


def mark_all_notifications_read(user_id):

    db = get_database()

    (
        db.table("notifications")
        .update({"is_read": True})
        .eq("user_id", str(user_id))
        .eq("is_read", False)
        .execute()
    )

    return {"message": "All notifications marked as read"}
