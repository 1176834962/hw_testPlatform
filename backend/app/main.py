from __future__ import annotations

import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth import hash_password
from app.config import settings
from app.database import Base, SessionLocal, engine
from app.models import ProgressStatus, User, UserRole
from app.role_labels import ADMIN_DISPLAY_NAME
from app.seed_content import seed_business_content
from app.requirement_dates import sync_all_requirement_dates
from app.seed_requirements import seed_requirements
from app.seed_retrospective import seed_retrospectives
from app.status_order import migrate_and_sync_progress_statuses
from app.user_migration import (
    migrate_user_tester_fields,
    migrate_usernames_to_lowercase,
    seed_tester_flags,
)
from app.automation_migration import migrate_automation_tables
from app.routers import auth, automation, dashboard, documents, platforms, requirements, retrospectives, statuses, users, zentao
from app.routers.dashboard import prewarm_personnel_cache
from app.zentao_client import close_zentao_client


def seed_data():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == settings.admin_username).first()
        if not admin:
            admin = User(
                username=settings.admin_username,
                password_hash=hash_password(settings.admin_password),
                display_name=ADMIN_DISPLAY_NAME,
                role=UserRole.admin,
            )
            db.add(admin)
        elif admin.role == UserRole.admin and admin.display_name in (
            "",
            "测试管理员",
            "组长",
            "测试组长",
        ):
            admin.display_name = ADMIN_DISPLAY_NAME
        migrate_and_sync_progress_statuses(db)
        migrate_usernames_to_lowercase(db)
        seed_tester_flags(db)
        seed_business_content(db)
        seed_requirements(db)
        seed_retrospectives(db)
        sync_all_requirement_dates(db)
    finally:
        db.close()


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    migrate_user_tester_fields()
    migrate_automation_tables()
    seed_data()
    threading.Thread(
        target=_delayed_prewarm_personnel, daemon=True, name="prewarm-personnel"
    ).start()
    yield
    close_zentao_client()


def _delayed_prewarm_personnel() -> None:
    """错开启动预热，避免与用户首屏请求争抢禅道带宽。"""
    time.sleep(15)
    prewarm_personnel_cache()


app = FastAPI(title="测试统筹平台", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(users.router)
app.include_router(statuses.router)
app.include_router(requirements.router)
app.include_router(documents.router)
app.include_router(retrospectives.router)
app.include_router(platforms.router)
app.include_router(automation.router)
app.include_router(zentao.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
