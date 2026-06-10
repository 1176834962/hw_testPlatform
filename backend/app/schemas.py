from __future__ import annotations

from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models import EnvType, Permission, PlatformType, RegionType, UserRole


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


class UserBase(BaseModel):
    username: str
    display_name: str = ""
    permission: Permission = Permission.view


class UserCreate(UserBase):
    password: str = Field(min_length=6)
    is_tester: bool = False
    tester_label: str = ""
    zentao_aliases: str = ""
    phone: str = ""
    chart_color: str = ""


class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    permission: Optional[Permission] = None
    password: Optional[str] = Field(default=None, min_length=6)
    is_active: Optional[bool] = None
    is_tester: Optional[bool] = None
    tester_label: Optional[str] = None
    zentao_aliases: Optional[str] = None
    phone: Optional[str] = None
    chart_color: Optional[str] = None


class UserOut(BaseModel):
    id: int
    username: str
    display_name: str
    role: UserRole
    permission: Permission
    is_active: bool
    is_tester: bool = False
    tester_label: str = ""
    zentao_aliases: str = ""
    phone: str = ""
    chart_color: str = ""
    created_at: datetime

    class Config:
        from_attributes = True


class TesterOut(BaseModel):
    id: int
    label: str
    username: str
    zentao_aliases: str = ""
    phone: str = ""
    chart_color: str = ""


class ProgressStatusBase(BaseModel):
    name: str
    sort_order: int = 0
    color: str = "#409eff"


class ProgressStatusOut(ProgressStatusBase):
    id: int

    class Config:
        from_attributes = True


class RequirementBase(BaseModel):
    name: str
    progress_status_id: Optional[int] = None
    testers: str = ""
    round1_review_date: Optional[date] = None
    round2_review_date: Optional[date] = None
    case_review_time: Optional[date] = None
    submit_test_time: Optional[date] = None
    smoke_pass_time: Optional[date] = None
    test_complete_time: Optional[date] = None
    online_time: Optional[date] = None
    doc_link: str = ""
    remark: str = ""


class RequirementCreate(RequirementBase):
    pass


class RequirementUpdate(BaseModel):
    name: Optional[str] = None
    progress_status_id: Optional[int] = None
    testers: Optional[str] = None
    round1_review_date: Optional[date] = None
    round2_review_date: Optional[date] = None
    case_review_time: Optional[date] = None
    submit_test_time: Optional[date] = None
    smoke_pass_time: Optional[date] = None
    test_complete_time: Optional[date] = None
    online_time: Optional[date] = None
    doc_link: Optional[str] = None
    remark: Optional[str] = None


class RequirementOut(RequirementBase):
    id: int
    progress_status_name: Optional[str] = None
    progress_status_color: Optional[str] = None
    iteration_code: Optional[str] = None
    zentao_execution_id: Optional[int] = None
    zentao_url: Optional[str] = None
    zentao_linked: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TesterZentaoStatOut(BaseModel):
    tester_name: str
    bugs_unclosed: int = 0
    bugs_resolved: int = 0
    bugs_closed: int = 0


class DashboardRequirementCardOut(BaseModel):
    id: int
    name: str
    progress_status_name: Optional[str] = None
    progress_status_color: Optional[str] = None
    testers: str = ""
    submit_test_time: Optional[date] = None
    online_time: Optional[date] = None
    iteration_code: Optional[str] = None
    zentao_linked: bool = False
    bugs_unclosed: Optional[int] = None
    bugs_resolved: Optional[int] = None
    bugs_closed: Optional[int] = None
    tester_stats: List[TesterZentaoStatOut] = []


class PersonnelMonthCellOut(BaseModel):
    month: str
    month_label: str
    tasks: int = 0
    bugs_total: int = 0
    consumed: float = 0


class PersonnelTesterRowOut(BaseModel):
    tester_name: str
    by_month: List[PersonnelMonthCellOut] = []
    tasks_total: int = 0
    bugs_total: int = 0
    consumed_total: float = 0


class DashboardPersonnelOut(BaseModel):
    zentao_linked: bool = False
    months: List[str] = []
    rows: List[PersonnelTesterRowOut] = []


class DashboardOverviewOut(BaseModel):
    document_total: int
    platform_total: int
    zentao_enabled: bool
    testing_projects: List[DashboardRequirementCardOut]
    pending_submit: List[DashboardRequirementCardOut]
    delayed_projects: List[DashboardRequirementCardOut]
    personnel: DashboardPersonnelOut = DashboardPersonnelOut()


class MeOut(BaseModel):
    id: int
    username: str
    display_name: str
    role: UserRole
    permission: Permission

    class Config:
        from_attributes = True


class DocumentBase(BaseModel):
    name: str
    url: str
    sort_order: int = 0
    remark: str = ""


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    name: Optional[str] = None
    url: Optional[str] = None
    sort_order: Optional[int] = None
    remark: Optional[str] = None


class DocumentOut(DocumentBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LocatorSheetBase(BaseModel):
    name: str
    description: str = ""
    remark: str = ""


class LocatorSheetCreate(LocatorSheetBase):
    pass


class LocatorEntryBase(BaseModel):
    name: str
    locator: str
    element_type: str = "other"
    platform: str = "other"
    remark: str = ""
    template_image: str = ""


class LocatorEntryCreate(LocatorEntryBase):
    pass


class LocatorEntryUpdate(BaseModel):
    name: Optional[str] = None
    locator: Optional[str] = None
    element_type: Optional[str] = None
    platform: Optional[str] = None
    remark: Optional[str] = None
    template_image: Optional[str] = None


class LocatorEntryOut(LocatorEntryBase):
    id: int
    sheet_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LocatorEntryPickerOut(LocatorEntryOut):
    sheet_name: str = ""


class AutomationMetaOut(BaseModel):
    element_types: List[dict] = []
    platforms: List[dict] = []
    step_types: List[dict] = []
    actions: List[dict] = []
    swipe_directions: List[dict] = []
    app_presets: List[dict] = []
    run_statuses: List[dict] = []


class AutomationProjectBase(BaseModel):
    name: str
    description: str = ""
    remark: str = ""


class AutomationProjectCreate(AutomationProjectBase):
    pass


class AutomationProjectStepBase(BaseModel):
    step_type: str
    locator_entry_id: Optional[int] = None
    action: str = ""
    params_json: str = "{}"
    remark: str = ""


class AutomationProjectStepCreate(AutomationProjectStepBase):
    pass


class AutomationProjectStepUpdate(BaseModel):
    step_type: Optional[str] = None
    locator_entry_id: Optional[int] = None
    action: Optional[str] = None
    params_json: Optional[str] = None
    remark: Optional[str] = None


class ReorderBody(BaseModel):
    ids: List[int]


class AutomationProjectStepOut(AutomationProjectStepBase):
    id: int
    project_id: int
    sort_order: int = 0
    locator_name: str = ""
    locator_sheet_name: str = ""
    locator_text: str = ""
    locator_template_image: str = ""
    element_type: str = ""
    platform: str = ""
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AutomationProjectOut(AutomationProjectBase):
    id: int
    step_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AutomationProjectDetailOut(AutomationProjectOut):
    steps: List[AutomationProjectStepOut] = []


class AutomationProjectRunCreate(BaseModel):
    remark: str = ""


class AutomationProjectRunUpdate(BaseModel):
    status: Optional[str] = None
    step_logs_json: Optional[str] = None
    result_message: Optional[str] = None
    finished_at: Optional[datetime] = None
    failure_screenshot: Optional[str] = None
    failure_step_index: Optional[int] = None


class AutomationProjectRunOut(BaseModel):
    id: int
    project_id: int
    project_name: str = ""
    started_at: datetime
    finished_at: Optional[datetime] = None
    status: str
    created_by: str = ""
    remark: str = ""
    result_message: str = ""
    failure_step_index: int = 0
    has_failure_screenshot: bool = False
    step_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AutomationRunStepLogOut(BaseModel):
    step_id: Optional[int] = None
    step_type: str = ""
    summary: str = ""
    status: str = "pending"
    message: str = ""


class AutomationProjectRunDetailOut(AutomationProjectRunOut):
    steps_snapshot: List[AutomationProjectStepOut] = []
    step_logs: List[AutomationRunStepLogOut] = []
    failure_screenshot: str = ""


class LocatorSheetOut(LocatorSheetBase):
    id: int
    entry_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LocatorSheetDetailOut(LocatorSheetOut):
    entries: List[LocatorEntryOut] = []


class PlatformAccountBase(BaseModel):
    env: EnvType
    region: RegionType = RegionType.none
    platform: PlatformType
    url: str = ""
    username: str = ""
    password: str = ""
    remark: str = ""
    sort_order: int = 0


class PlatformAccountCreate(PlatformAccountBase):
    pass


class PlatformAccountUpdate(BaseModel):
    env: Optional[EnvType] = None
    region: Optional[RegionType] = None
    platform: Optional[PlatformType] = None
    url: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    remark: Optional[str] = None
    sort_order: Optional[int] = None


class PlatformAccountOut(PlatformAccountBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RetrospectiveScaleRow(BaseModel):
    project_name: str = ""
    online_time: str = ""
    participants: str = ""
    bug_count: str = ""
    status: str = ""


class RetrospectiveBase(BaseModel):
    year_month: str
    title: str = ""
    scale_sheet_url: str = ""
    online_issues_url: str = ""
    scale_completed: List[RetrospectiveScaleRow] = []
    scale_planned: List[RetrospectiveScaleRow] = []
    problems: List[str] = []
    todos: List[str] = []


class RetrospectiveCreate(RetrospectiveBase):
    pass


class RetrospectiveUpdate(BaseModel):
    title: Optional[str] = None
    scale_sheet_url: Optional[str] = None
    online_issues_url: Optional[str] = None
    scale_completed: Optional[List[RetrospectiveScaleRow]] = None
    scale_planned: Optional[List[RetrospectiveScaleRow]] = None
    problems: Optional[List[str]] = None
    todos: Optional[List[str]] = None


class RetrospectiveTodosUpdate(BaseModel):
    todos: List[str] = []


class RetrospectiveProblemsUpdate(BaseModel):
    problems: List[str] = []


class RetrospectiveSummaryOut(BaseModel):
    id: int
    year_month: str
    title: str
    updated_at: datetime

    class Config:
        from_attributes = True


class RetrospectiveOut(RetrospectiveBase):
    id: int
    scale_completed_label: str = ""
    scale_planned_label: str = ""
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
