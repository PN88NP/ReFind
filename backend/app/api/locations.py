from fastapi import APIRouter, Depends

from app.core.database import get_database
from app.core.security import get_current_user

router = APIRouter(prefix="/locations", tags=["Campus Locations"])


@router.get("")
def list_locations(user=Depends(get_current_user)):

    database = get_database()

    response = (
        database.table("campus_locations")
        .select("id,name,building,floor,latitude,longitude")
        .order("name")
        .execute()
    )

    return {"locations": response.data}
