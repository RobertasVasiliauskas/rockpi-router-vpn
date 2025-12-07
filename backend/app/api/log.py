from fastapi import APIRouter, Depends, HTTPException, Query
from app.models.user import User
from app.core.auth import get_current_user
import os
from app.api.responses.log import *

user_router = APIRouter()

LOG_FILE_PATH = "logs/router_api.log"


@user_router.get(
    "/logs",
    summary="Get logs from the router",
    response_model=list[str],
    responses={**log_400_response, **log_404_response, **log_500_response},
)
async def get_router_logs(
        user: User = Depends(get_current_user),
        n: int = Query(-100, description="Number of last log lines to return (negative for last N lines)")
):
    if not os.path.exists(LOG_FILE_PATH):
        raise HTTPException(status_code=404, detail="Log file not found")

    try:
        with open(LOG_FILE_PATH, "r") as f:
            lines = f.readlines()[n:]
        return [line.strip() for line in lines]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading logs: {str(e)}")
