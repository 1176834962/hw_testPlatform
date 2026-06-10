"""禅道 REST API 客户端 — 严格只读，仅登录与 GET 查询，不修改禅道任何业务数据。"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Set

import httpx
import threading

from app.config import settings

_LOGIN_POST_PATHS: Set[str] = {"/tokens", "/user/login"}
_client_lock = threading.Lock()
_shared_client: Optional[ZenTaoClient] = None


class ZenTaoError(Exception):
    pass


class ZenTaoReadOnlyViolation(ZenTaoError):
    pass


class ZenTaoClient:
    """只读禅道客户端。禁止 POST/PUT/PATCH/DELETE 业务接口。"""

    def __init__(
        self,
        base_url: Optional[str] = None,
        account: Optional[str] = None,
        password: Optional[str] = None,
        api_version: Optional[str] = None,
        timeout: float = 25.0,
        read_only: Optional[bool] = None,
    ):
        self.base_url = (base_url or settings.zentao_base_url or "").rstrip("/")
        self.account = account or settings.zentao_account
        self.password = password or settings.zentao_password
        self.api_version = (api_version or settings.zentao_api_version or "v1").lower()
        self.timeout = timeout
        self.read_only = settings.zentao_read_only if read_only is None else read_only
        self._token: Optional[str] = None
        self._http: Optional[httpx.Client] = None

    @property
    def configured(self) -> bool:
        return bool(self.base_url and self.account and self.password)

    def _api_url(self, path: str) -> str:
        path = path if path.startswith("/") else f"/{path}"
        return f"{self.base_url}/api.php/{self.api_version}{path}"

    def _path_only(self, path: str) -> str:
        return path.split("?", 1)[0]

    def _assert_read_only(self, method: str, path: str) -> None:
        if not self.read_only:
            return
        upper = method.upper()
        if upper == "GET":
            return
        if upper == "POST" and self._path_only(path) in _LOGIN_POST_PATHS:
            return
        raise ZenTaoReadOnlyViolation(
            f"只读模式禁止 {upper} {path}，本平台不会修改禅道任何数据"
        )

    def open_session(self) -> None:
        """批量拉取禅道数据时复用连接。"""
        if self._http is None:
            self._http = httpx.Client(
                timeout=self.timeout,
                limits=httpx.Limits(max_connections=20, max_keepalive_connections=10),
            )

    def close(self) -> None:
        if self._http is not None:
            self._http.close()
            self._http = None

    def _request(
        self,
        method: str,
        path: str,
        *,
        body: Optional[Dict[str, Any]] = None,
        token: Optional[str] = None,
    ) -> Any:
        self._assert_read_only(method, path)
        if not self.base_url:
            raise ZenTaoError("未配置禅道地址 ZENTAO_BASE_URL")
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Token"] = token
        try:
            if self._http is not None:
                res = self._http.request(
                    method.upper(),
                    self._api_url(path),
                    headers=headers,
                    json=body,
                )
            else:
                with httpx.Client(timeout=self.timeout) as http:
                    res = http.request(
                        method.upper(),
                        self._api_url(path),
                        headers=headers,
                        json=body,
                    )
            if res.status_code >= 400:
                try:
                    payload = res.json()
                    msg = payload.get("error") or payload.get("reason") or res.text
                except Exception:
                    msg = res.text
                raise ZenTaoError(msg)
            if not res.content:
                return None
            return res.json()
        except httpx.TimeoutException as e:
            raise ZenTaoError("连接禅道超时，请检查网络或 VPN") from e
        except httpx.RequestError as e:
            raise ZenTaoError(f"无法连接禅道：{e}") from e

    def login(self) -> str:
        if not self.account or not self.password:
            raise ZenTaoError("未配置禅道账号 ZENTAO_ACCOUNT / ZENTAO_PASSWORD")

        if self.api_version == "v2":
            res = self._request(
                "POST",
                "/user/login",
                body={"account": self.account, "password": self.password},
            )
            token = (res or {}).get("token")
            if not token:
                raise ZenTaoError((res or {}).get("reason") or "禅道 v2 登录失败")
            self._token = token
            return token

        res = self._request(
            "POST",
            "/tokens",
            body={"account": self.account, "password": self.password},
        )
        token = (res or {}).get("token")
        if not token:
            raise ZenTaoError((res or {}).get("error") or "禅道 v1 登录失败")
        self._token = token
        return token

    def ensure_token(self) -> str:
        if self._token:
            return self._token
        return self.login()

    def get_project(self, project_id: int) -> Dict[str, Any]:
        token = self.ensure_token()
        return self._request("GET", f"/projects/{project_id}", token=token)

    def get_project_bugs(
        self,
        project_id: int,
        *,
        status: str = "all",
        page: int = 1,
        limit: int = 200,
    ) -> Dict[str, Any]:
        token = self.ensure_token()
        query = f"?status={status}&page={page}&limit={limit}"
        return self._request("GET", f"/projects/{project_id}/bugs{query}", token=token)

    def iter_project_bugs(
        self,
        project_id: int,
        *,
        status: str = "all",
        limit: int = 200,
        max_pages: int = 50,
    ) -> Iterable[Dict[str, Any]]:
        """分页遍历项目下全部 Bug（比按迭代逐个拉取少大量请求）。"""
        page = 1
        while page <= max_pages:
            res = self.get_project_bugs(
                project_id, status=status, page=page, limit=limit
            )
            bugs = res.get("bugs") if isinstance(res, dict) else None
            if not bugs:
                break
            for bug in bugs:
                yield bug
            if len(bugs) < limit:
                break
            page += 1

    def iter_execution_tasks(
        self,
        execution_id: int,
        *,
        limit: int = 200,
        max_pages: int = 50,
    ) -> Iterable[Dict[str, Any]]:
        """分页遍历迭代下全部任务。"""
        page = 1
        while page <= max_pages:
            token = self.ensure_token()
            res = self._request(
                "GET",
                f"/executions/{execution_id}/tasks?status=all&page={page}&limit={limit}",
                token=token,
            )
            tasks = res.get("tasks") if isinstance(res, dict) else None
            if not tasks:
                break
            for task in tasks:
                yield task
            if len(tasks) < limit:
                break
            page += 1

    def count_project_bugs_unresolved(self, project_id: int) -> int:
        res = self.get_project_bugs(project_id, status="active", limit=1)
        if isinstance(res, dict) and "total" in res:
            return int(res["total"] or 0)
        bugs = res.get("bugs") if isinstance(res, dict) else None
        return len(bugs) if isinstance(bugs, list) else 0

    def list_project_executions(
        self,
        project_id: int,
        *,
        limit: int = 200,
        page: int = 1,
        status: str = "all",
    ) -> List[Dict[str, Any]]:
        """只读：项目下的迭代/执行列表（含已关闭迭代，需 status=all）。"""
        token = self.ensure_token()
        res = self._request(
            "GET",
            f"/projects/{project_id}/executions?limit={limit}&page={page}&status={status}",
            token=token,
        )
        if isinstance(res, dict):
            items = res.get("executions")
            return items if isinstance(items, list) else []
        return []

    def find_execution_by_name(
        self, project_id: int, iteration_code: str
    ) -> Optional[Dict[str, Any]]:
        from app.zentao_cache import find_execution_by_code

        return find_execution_by_code(self, project_id, iteration_code)

    def get_execution_bugs(
        self,
        execution_id: int,
        *,
        status: str = "active",
        page: int = 1,
        limit: int = 200,
    ) -> Dict[str, Any]:
        token = self.ensure_token()
        query = f"?status={status}&page={page}&limit={limit}"
        return self._request("GET", f"/executions/{execution_id}/bugs{query}", token=token)

    def count_execution_bugs_unclosed(self, execution_id: int) -> int:
        """当前迭代内未关闭 Bug 数（缓存 + API total）。"""
        from app.zentao_cache import get_cached_unclosed_count

        return get_cached_unclosed_count(self, execution_id)

    def _count_execution_bugs_unclosed_paginated(self, execution_id: int) -> int:
        total = 0
        page = 1
        limit = 200
        while page <= 50:
            res = self.get_execution_bugs(
                execution_id, status="unresolved", page=page, limit=limit
            )
            bugs = res.get("bugs") if isinstance(res, dict) else None
            if not bugs:
                break
            total += len(bugs)
            if len(bugs) < limit:
                break
            page += 1
        return total

    def count_execution_bugs_active(self, execution_id: int) -> int:
        """兼容旧调用：等同 count_execution_bugs_unclosed。"""
        return self.count_execution_bugs_unclosed(execution_id)

    def bug_count_for_requirement_name(
        self, requirement_name: str, project_id: int
    ) -> Optional[int]:
        """按需求名称解析迭代代号并统计该迭代下未关闭 Bug 数。"""
        from app.zentao_iteration import parse_iteration_code

        code = parse_iteration_code(requirement_name)
        if not code:
            return None
        execution = self.find_execution_by_name(project_id, code)
        if not execution:
            return None
        return self.count_execution_bugs_active(int(execution["id"]))


def get_zentao_client() -> ZenTaoClient:
    """进程内单例：复用 Token 与 HTTP 连接。"""
    global _shared_client
    if _shared_client is None:
        with _client_lock:
            if _shared_client is None:
                client = ZenTaoClient()
                if client.configured:
                    client.open_session()
                _shared_client = client
    return _shared_client


def close_zentao_client() -> None:
    global _shared_client
    with _client_lock:
        if _shared_client is not None:
            _shared_client.close()
            _shared_client = None
