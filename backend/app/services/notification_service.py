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
