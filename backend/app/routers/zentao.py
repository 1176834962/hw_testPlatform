"""禅道连通性检测（需配置环境变量）"""

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.auth import get_admin_user, get_current_user
from app.config import settings
from app.zentao_client import ZenTaoError, get_zentao_client
from app.zentao_iteration import parse_iteration_code
from app.zentao_links import build_execution_bug_url

router = APIRouter(prefix="/api/zentao", tags=["禅道"])


class ZenTaoStatusOut(BaseModel):
    configured: bool
    base_url: str
    api_version: str
    read_only: bool
    login_ok: bool
    message: str
    sample_project_id: Optional[int] = None


class ZenTaoProjectBugsOut(BaseModel):
    project_id: int
    total: int
    page: int
    limit: int
    bugs: list


class ZenTaoIterationMatchOut(BaseModel):
    requirement_name: str
    iteration_code: Optional[str]
    project_id: int
    matched: bool
    execution_id: Optional[int] = None
    execution_name: Optional[str] = None
    execution_url: Optional[str] = None
    active_bug_count: Optional[int] = None
    message: str = ""


@router.get("/status", response_model=ZenTaoStatusOut)
def zentao_status(_=Depends(get_current_user)):
    """只读：检测禅道配置与登录。"""
    client = get_zentao_client()
    read_only = client.read_only
    if not client.configured:
        return ZenTaoStatusOut(
            configured=False,
            base_url=settings.zentao_base_url or "",
            api_version=settings.zentao_api_version,
            read_only=read_only,
            login_ok=False,
            message="请在 backend/.env 配置 ZENTAO_ACCOUNT、ZENTAO_PASSWORD（勿在聊天中发送密码）",
            sample_project_id=settings.zentao_default_project_id,
        )
    try:
        client.login()
        return ZenTaoStatusOut(
            configured=True,
            base_url=client.base_url,
            api_version=client.api_version,
            read_only=read_only,
            login_ok=True,
            message="禅道只读连接成功（仅查询，不修改禅道数据）",
            sample_project_id=settings.zentao_default_project_id,
        )
    except ZenTaoError as e:
        return ZenTaoStatusOut(
            configured=True,
            base_url=client.base_url,
            api_version=client.api_version,
            read_only=read_only,
            login_ok=False,
            message=str(e),
            sample_project_id=settings.zentao_default_project_id,
        )


@router.get("/match", response_model=ZenTaoIterationMatchOut)
def zentao_match_requirement(
    name: str = Query(..., description="平台需求名称，如 HW.202605.1-收益测算工具"),
    project_id: int = Query(None, description="禅道项目 ID，默认取配置"),
    _=Depends(get_current_user),
):
    """只读：按需求名称解析迭代代号并匹配禅道执行，返回 Bug 数。"""
    pid = project_id or settings.zentao_default_project_id
    code = parse_iteration_code(name)
    if not code:
        return ZenTaoIterationMatchOut(
            requirement_name=name,
            iteration_code=None,
            project_id=pid,
            matched=False,
            message="未能从需求名称解析出迭代代号（期望形如 HW.202605.1）",
        )
    client = get_zentao_client()
    if not client.configured:
        raise HTTPException(status_code=400, detail="禅道未配置")
    try:
        execution = client.find_execution_by_name(pid, code)
        if not execution:
            return ZenTaoIterationMatchOut(
                requirement_name=name,
                iteration_code=code,
                project_id=pid,
                matched=False,
                message=f"项目 {pid} 下未找到名为「{code}」的迭代",
            )
        eid = int(execution["id"])
        count = client.count_execution_bugs_active(eid)
        return ZenTaoIterationMatchOut(
            requirement_name=name,
            iteration_code=code,
            project_id=pid,
            matched=True,
            execution_id=eid,
            execution_name=execution.get("name"),
            execution_url=build_execution_bug_url(client.base_url, eid),
            active_bug_count=count,
            message="匹配成功",
        )
    except ZenTaoError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e


@router.get("/projects/{project_id}/bugs", response_model=ZenTaoProjectBugsOut)
def zentao_project_bugs_readonly(
    project_id: int,
    status: str = Query("all", description="all / active / closed 等"),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=500),
    _=Depends(get_admin_user),
):
    client = get_zentao_client()
    if not client.configured:
        raise HTTPException(status_code=400, detail="禅道未配置")
    try:
        raw: Dict[str, Any] = client.get_project_bugs(
            project_id, status=status, page=page, limit=limit
        )
        return ZenTaoProjectBugsOut(
            project_id=project_id,
            total=int(raw.get("total") or 0),
            page=int(raw.get("page") or page),
            limit=int(raw.get("limit") or limit),
            bugs=raw.get("bugs") or [],
        )
    except ZenTaoError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
