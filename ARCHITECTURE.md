# Architecture — Todo Pro

## ER Diagram

```
┌─────────────────────┐
│ List                │
├─────────────────────┤
│ id         Integer ││
│ name       String  ││
│ description Text    ││
│ owner_id   Integer ││
│ team_id    Integer ││
│ created_at DateTime││
└─────────────────────┘

┌─────────────────────┐
│ Memberships         │
├─────────────────────┤
│ id         Integer ││
│ user_id    Integer ││
│ team_id    Integer ││
│ role       String  ││
│ joined_at  DateTime││
└─────────────────────┘

┌─────────────────────┐
│ Notification        │
├─────────────────────┤
│ id         Integer ││
│ user_id    Integer ││
│ task_id    Integer ││
│ message    String  ││
│ is_read    Boolean ││
│ created_at DateTime││
└─────────────────────┘

┌─────────────────────┐
│ Task                │
├─────────────────────┤
│ id         Integer ││
│ title      String  ││
│ description Text    ││
│ due_date   DateTime││
│ priority   Integer ││
│ completed  Boolean ││
│ completed_at DateTime│
│ list_id    Integer ││
│ ... (3 more)    │
└─────────────────────┘

┌─────────────────────┐
│ Team                │
├─────────────────────┤
│ id         Integer ││
│ name       String  ││
│ description Text    ││
│ created_at DateTime││
└─────────────────────┘

┌─────────────────────┐
│ User                │
├─────────────────────┤
│ id         Integer ││
│ email      String  ││
│ hashed_password Strin│
│ full_name  String  ││
│ is_active  Boolean ││
│ created_at DateTime││
└─────────────────────┘

```

## Backend Architecture

```
FastAPI Application
├── Routing Layer (app/routes/)     → HTTP request handling
├── Service Layer (app/services/)   → Business logic
├── Model Layer (app/models/)       → Database ORM (SQLAlchemy)
├── Schema Layer (app/schemas/)     → Validation (Pydantic v2)
└── Database (app/database.py)      → Session management (SQLite)
```

## Design Patterns

- **Repository pattern**: services own DB queries, routes own HTTP logic
- **Dependency injection**: `get_db` session injected via FastAPI `Depends()`
- **Schema separation**: ORM models never exposed directly; Pydantic schemas serialize responses
- **JWT auth**: Bearer tokens validated via `oauth2_scheme` dependency
