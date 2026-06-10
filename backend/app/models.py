import enum
from datetime import datetime

from sqlalchemy import Boolean, Column, Date, DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class UserRole(str, enum.Enum):
    admin = "admin"
    employee = "employee"


class Permission(str, enum.Enum):
    view = "view"
    edit = "edit"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, index=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    display_name = Column(String(64), default="")
    role = Column(Enum(UserRole), default=UserRole.employee, nullable=False)
    permission = Column(Enum(Permission), default=Permission.view, nullable=False)
    is_active = Column(Boolean, default=True)
    is_tester = Column(Boolean, default=False, nullable=False)
    tester_label = Column(String(64), default="")
    zentao_aliases = Column(String(256), default="")
    phone = Column(String(32), default="")
    chart_color = Column(String(32), default="")
    created_at = Column(DateTime, default=datetime.utcnow)


class ProgressStatus(Base):
    __tablename__ = "progress_statuses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(64), unique=True, nullable=False)
    sort_order = Column(Integer, default=0)
    color = Column(String(32), default="#409eff")


class Requirement(Base):
    __tablename__ = "requirements"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256), nullable=False)
    progress_status_id = Column(Integer, ForeignKey("progress_statuses.id"), nullable=True)
    testers = Column(String(512), default="")
    round1_review_date = Column(Date, nullable=True)
    round2_review_date = Column(Date, nullable=True)
    case_review_time = Column(Date, nullable=True)
    submit_test_time = Column(Date, nullable=True)
    smoke_pass_time = Column(Date, nullable=True)
    test_complete_time = Column(Date, nullable=True)
    online_time = Column(Date, nullable=True)
    doc_link = Column(Text, default="")
    remark = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    progress_status = relationship("ProgressStatus")


class EnvType(str, enum.Enum):
    test = "test"
    pre = "pre"
    online = "online"


class RegionType(str, enum.Enum):
    none = "none"
    southeast_asia = "southeast_asia"
    europe = "europe"


class PlatformType(str, enum.Enum):
    business = "business"
    partner = "partner"
    ops = "ops"
    cloud = "cloud"
    iot = "iot"


class DocumentItem(Base):
    __tablename__ = "document_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256), nullable=False)
    url = Column(Text, nullable=False)
    sort_order = Column(Integer, default=0)
    remark = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LocatorSheet(Base):
    """定位列表项，详情页内维护多条定位。"""

    __tablename__ = "automation_locator_sheets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256), nullable=False)
    description = Column(Text, default="")
    sort_order = Column(Integer, default=0)
    remark = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    entries = relationship(
        "LocatorEntry",
        back_populates="sheet",
        order_by="LocatorEntry.sort_order",
        cascade="all, delete-orphan",
    )


class LocatorEntry(Base):
    __tablename__ = "automation_locator_entries"

    id = Column(Integer, primary_key=True, index=True)
    sheet_id = Column(Integer, ForeignKey("automation_locator_sheets.id"), nullable=False)
    name = Column(String(256), nullable=False)
    locator = Column(Text, nullable=False)
    element_type = Column(String(32), default="other", nullable=False)
    platform = Column(String(32), default="other", nullable=False)
    sort_order = Column(Integer, default=0)
    remark = Column(Text, default="")
    template_image = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    sheet = relationship("LocatorSheet", back_populates="entries")


class AutomationProject(Base):
    """自动化项目：按步骤引用定位库并编排操作。"""

    __tablename__ = "automation_projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(256), nullable=False)
    description = Column(Text, default="")
    sort_order = Column(Integer, default=0)
    remark = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    steps = relationship(
        "AutomationProjectStep",
        back_populates="project",
        order_by="AutomationProjectStep.sort_order",
        cascade="all, delete-orphan",
    )
    runs = relationship(
        "AutomationProjectRun",
        back_populates="project",
        order_by="AutomationProjectRun.started_at.desc()",
        cascade="all, delete-orphan",
    )


class AutomationProjectRun(Base):
    """自动化项目运行记录。"""

    __tablename__ = "automation_project_runs"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("automation_projects.id"), nullable=False)
    project_name = Column(String(256), default="")
    started_at = Column(DateTime, nullable=False)
    finished_at = Column(DateTime, nullable=True)
    status = Column(String(32), default="pending", nullable=False)
    created_by = Column(String(64), default="")
    remark = Column(Text, default="")
    result_message = Column(Text, default="")
    steps_snapshot_json = Column(Text, default="[]")
    step_logs_json = Column(Text, default="[]")
    failure_screenshot = Column(Text, default="")
    failure_step_index = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    project = relationship("AutomationProject", back_populates="runs")


class AutomationProjectStep(Base):
    __tablename__ = "automation_project_steps"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("automation_projects.id"), nullable=False)
    sort_order = Column(Integer, default=0)
    step_type = Column(String(32), nullable=False)
    locator_entry_id = Column(Integer, ForeignKey("automation_locator_entries.id"), nullable=True)
    action = Column(String(32), default="")
    params_json = Column(Text, default="{}")
    remark = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    project = relationship("AutomationProject", back_populates="steps")
    locator_entry = relationship("LocatorEntry")


class MonthlyRetrospective(Base):
    """月度复盘文档，每月一份。"""

    __tablename__ = "monthly_retrospectives"

    id = Column(Integer, primary_key=True, index=True)
    year_month = Column(String(7), unique=True, nullable=False, index=True)
    title = Column(String(128), nullable=False)
    scale_sheet_url = Column(Text, default="")
    online_issues_url = Column(Text, default="")
    scale_completed_json = Column(Text, default="[]")
    scale_planned_json = Column(Text, default="[]")
    problems_json = Column(Text, default="[]")
    todos_json = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class PlatformAccount(Base):
    __tablename__ = "platform_accounts"

    id = Column(Integer, primary_key=True, index=True)
    env = Column(Enum(EnvType), nullable=False)
    region = Column(Enum(RegionType), default=RegionType.none, nullable=False)
    platform = Column(Enum(PlatformType), nullable=False)
    url = Column(Text, default="")
    username = Column(String(256), default="")
    password = Column(String(512), default="")
    remark = Column(Text, default="")
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
