from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.utils.auth import get_password_hash, get_current_user

seed_router = APIRouter()

@seed_router.post("/seed", status_code=status.HTTP_201_CREATED)
def seed_database(
    db: Session = Depends(get_db),
    current_user: "User" = Depends(get_current_user),
):
    """Populate the database with demo data.
    Inserts at least five records for each major entity (users, teams, lists, tasks, memberships).
    Existing records are left untouched.
    """
    # Lazy imports to avoid duplicate table registration at module load time
    from app.models.users import User  # noqa: F401
    from app.models.teams import Team  # noqa: F401
    from app.models.lists import List  # noqa: F401
    from app.models.tasks import Task  # noqa: F401
    from app.models.memberships import Memberships  # noqa: F401

    # Helper: create object if a unique filter does not match an existing row
    def get_or_create(model, unique_kwargs, create_kwargs=None):
        obj = db.query(model).filter_by(**unique_kwargs).first()
        if not obj:
            data = {**unique_kwargs}
            if create_kwargs:
                data.update(create_kwargs)
            obj = model(**data)
            db.add(obj)
            db.flush()  # assign id before later relationships
        return obj

    try:
        # ---------- Users ----------
        demo_users = [
            {
                "email": "alex.chen@example.com",
                "username": "alexchen",
                "password": "StrongPass123",
                "display_name": "Alex Chen",
                "role": "member",
            },
            {
                "email": "maria.garcia@example.com",
                "username": "mariagarcia",
                "password": "StrongPass123",
                "display_name": "Maria Garcia",
                "role": "member",
            },
            {
                "email": "james.kim@example.com",
                "username": "jameskim",
                "password": "StrongPass123",
                "display_name": "James Kim",
                "role": "coach",
            },
            {
                "email": "linda.smith@example.com",
                "username": "lindasmith",
                "password": "StrongPass123",
                "display_name": "Linda Smith",
                "role": "admin",
            },
            {
                "email": "roberto.diaz@example.com",
                "username": "robertodiaz",
                "password": "StrongPass123",
                "display_name": "Roberto Diaz",
                "role": "member",
            },
        ]
        user_objs = []
        for u in demo_users:
            hashed = get_password_hash(u["password"])
            user = get_or_create(
                User,
                {"email": u["email"]},
                {
                    "username": u["username"],
                    "password": hashed,
                    "display_name": u.get("display_name"),
                    "role": u.get("role"),
                },
            )
            user_objs.append(user)

        # ---------- Teams ----------
        demo_teams = [
            {"name": "Sunrise Fitness", "description": "Morning classes for all levels"},
            {"name": "Peak Performance", "description": "High‑intensity interval training"},
            {"name": "Zen Flow", "description": "Yoga and meditation sessions"},
            {"name": "Core Strength", "description": "Functional strength and mobility"},
            {"name": "Cardio Club", "description": "Endurance and cardio workouts"},
        ]
        team_objs = []
        for t in demo_teams:
            team = get_or_create(Team, {"name": t["name"]}, {"description": t.get("description")})
            team_objs.append(team)

        # ---------- Lists ----------
        demo_lists = [
            {"name": "Monday Schedule", "team_name": "Sunrise Fitness"},
            {"name": "Evening HIIT", "team_name": "Peak Performance"},
            {"name": "Weekend Yoga", "team_name": "Zen Flow"},
            {"name": "Strength Circuit", "team_name": "Core Strength"},
            {"name": "Cardio Blast", "team_name": "Cardio Club"},
        ]
        list_objs = []
        for lst in demo_lists:
            # Resolve team foreign key if List model defines it
            team = db.query(Team).filter_by(name=lst["team_name"]).first()
            create_data = {"name": lst["name"]}
            if hasattr(List, "team_id") and team:
                create_data["team_id"] = team.id
            list_obj = get_or_create(List, {"name": lst["name"]}, create_data)
            list_objs.append(list_obj)

        # ---------- Tasks ----------
        demo_tasks = [
            {
                "title": "7:00 AM Yoga",
                "description": "Gentle flow for beginners",
                "list_name": "Monday Schedule",
                "priority": 3,
                "completed": False,
            },
            {
                "title": "6:30 PM HIIT",
                "description": "High‑intensity interval training",
                "list_name": "Evening HIIT",
                "priority": 5,
                "completed": False,
            },
            {
                "title": "8:00 AM Meditation",
                "description": "Guided mindfulness session",
                "list_name": "Weekend Yoga",
                "priority": 2,
                "completed": False,
            },
            {
                "title": "Strength Circuit",
                "description": "Full‑body functional workout",
                "list_name": "Strength Circuit",
                "priority": 4,
                "completed": False,
            },
            {
                "title": "Cardio Blast",
                "description": "30‑minute cardio endurance",
                "list_name": "Cardio Blast",
                "priority": 3,
                "completed": False,
            },
        ]
        task_objs = []
        for t in demo_tasks:
            list_obj = db.query(List).filter_by(name=t["list_name"]).first()
            if not list_obj:
                continue  # skip if related list missing
            create_data = {
                "title": t["title"],
                "description": t.get("description"),
                "priority": t.get("priority"),
                "completed": t.get("completed", False),
            }
            if hasattr(Task, "list_id"):
                create_data["list_id"] = list_obj.id
            task = get_or_create(Task, {"title": t["title"], "list_id": create_data.get("list_id")}, create_data)
            task_objs.append(task)

        # ---------- Memberships ----------
        demo_memberships = [
            {"user_email": "alex.chen@example.com", "team_name": "Sunrise Fitness"},
            {"user_email": "maria.garcia@example.com", "team_name": "Peak Performance"},
            {"user_email": "james.kim@example.com", "team_name": "Zen Flow"},
            {"user_email": "linda.smith@example.com", "team_name": "Core Strength"},
            {"user_email": "roberto.diaz@example.com", "team_name": "Cardio Club"},
        ]
        for m in demo_memberships:
            user = db.query(User).filter_by(email=m["user_email"]).first()
            team = db.query(Team).filter_by(name=m["team_name"]).first()
            if not user or not team:
                continue
            create_data = {"user_id": user.id, "team_id": team.id}
            get_or_create(Memberships, create_data, create_data)

        db.commit()
        return {"detail": "Demo data seeded successfully"}
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Seeding failed due to integrity error")
