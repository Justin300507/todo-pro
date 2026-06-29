from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.utils.auth import get_current_user
from app.models.user import User
from app.models.team import Team
from app.models.lists import List
from app.models.task import Task
from app.models.memberships import Memberships

stats_router = APIRouter()

@stats_router.get("/stats/summary")
def get_stats_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Return aggregate counts for dashboard overview."""
    total_users = db.query(User).count()
    total_teams = db.query(Team).count()
    total_lists = db.query(List).count()
    total_tasks = db.query(Task).count()
    total_memberships = db.query(Memberships).count()
    revenue_this_month = 0
    return {
        "total_users": total_users,
        "total_teams": total_teams,
        "total_lists": total_lists,
        "total_tasks": total_tasks,
        "total_memberships": total_memberships,
        "revenue_this_month": revenue_this_month,
    }
