"""已解决 Bug 超时提醒：扫描禅道 resolved 状态 Bug，超过阈值则企业微信群通知。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import httpx

from sqlalchemy.orm import Session

from app.config import settings
from app.testers import list_tester_profiles, phone_map as tester_phone_map_from_profiles
from app.zentao_client import ZenTaoClient, ZenTaoError, get_zentao_client
from app.zentao_testers import get_alias_lookup, resolve_dashboard_tester

TZ_SHANGHAI = timezone(timedelta(hours=8))
_BUG_STATUS_RESOLVED = "resolved"


def _person_label(user_field: Any) -> str:
    if isinstance(user_field, dict):
        return (user_field.get("realname") or user_field.get("account") or "").strip()
    return str(user_field or "").strip()


def parse_zentao_datetime(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    text = str(value).strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def format_local_time(dt: datetime) -> str:
    return dt.astimezone(TZ_SHANGHAI).strftime("%Y-%m-%d %H:%M:%S")


def format_hours(hours: float) -> str:
    if hours == int(hours):
        return str(int(hours))
    return f"{hours:.1f}".rstrip("0").rstrip(".")


@dataclass
class OverdueBug:
    tester: str
    bug_id: int
    title: str
    resolved_at: datetime
    overdue_hours: float
    zentao_url: str


def _bug_url(client: ZenTaoClient, bug_id: int) -> str:
    root = (client.base_url or settings.zentao_base_url or "").rstrip("/")
    return f"{root}/bug-view-{bug_id}.html"


def find_overdue_resolved_bugs(
    client: ZenTaoClient,
    project_id: int,
    *,
    alias_lookup: Dict[str, str],
    now: Optional[datetime] = None,
    threshold_hours: int = 24,
) -> List[OverdueBug]:
    """
    查找 status=resolved 且 resolvedDate 距今超过 threshold_hours 的 Bug。
    按 Bug 创建者 openedBy 归属四位测试人员（与看板统计一致）。
    """
    if not client.configured:
        return []

    now_utc = now or datetime.now(timezone.utc)
    if now_utc.tzinfo is None:
        now_utc = now_utc.replace(tzinfo=timezone.utc)
    cutoff = now_utc - timedelta(hours=threshold_hours)

    overdue: List[OverdueBug] = []
    try:
        client.open_session()
        client.ensure_token()
        for bug in client.iter_project_bugs(project_id, status="resolved"):
            if (bug.get("status") or "").strip().lower() != _BUG_STATUS_RESOLVED:
                continue
            resolved_at = parse_zentao_datetime(bug.get("resolvedDate"))
            if not resolved_at or resolved_at > cutoff:
                continue

            creator = _person_label(bug.get("openedBy"))
            tester = resolve_dashboard_tester(creator, alias_lookup)
            if not tester:
                continue

            delta = now_utc - resolved_at.astimezone(timezone.utc)
            overdue.append(
                OverdueBug(
                    tester=tester,
                    bug_id=int(bug["id"]),
                    title=(bug.get("title") or "").strip() or f"Bug #{bug['id']}",
                    resolved_at=resolved_at,
                    overdue_hours=round(delta.total_seconds() / 3600, 1),
                    zentao_url=_bug_url(client, int(bug["id"])),
                )
            )
    except ZenTaoError:
        raise

    overdue.sort(key=lambda item: (item.tester, item.resolved_at))
    return overdue


def build_bug_alert_message(item: OverdueBug) -> str:
    """单条 Bug 提醒文案。"""
    time_text = format_local_time(item.resolved_at)
    hours_text = format_hours(item.overdue_hours)
    return (
        f'【于"{time_text}"已解决的bug"{item.title}"，'
        f'超过"{hours_text}"小时未关闭，请及时关闭】'
    )


def send_wechat_text(
    webhook_url: str,
    content: str,
    *,
    mentioned_mobile_list: Optional[List[str]] = None,
) -> None:
    payload: Dict[str, Any] = {
        "msgtype": "text",
        "text": {"content": content},
    }
    if mentioned_mobile_list:
        payload["text"]["mentioned_mobile_list"] = mentioned_mobile_list

    with httpx.Client(timeout=15.0) as http:
        res = http.post(webhook_url, json=payload)
        res.raise_for_status()
        data = res.json()
        if data.get("errcode", 0) != 0:
            raise RuntimeError(
                f"企业微信发送失败：errcode={data.get('errcode')} errmsg={data.get('errmsg')}"
            )


def run_bug_resolve_alert(
    db: Session,
    *,
    dry_run: bool = False,
    threshold_hours: int = 24,
) -> Dict[str, Any]:
    """
    执行一次巡检。每个超时 Bug 单独发一条消息，并分别 @ 对应测试人员。
    无超时 Bug 时不发消息。
    """
    webhook = (settings.wechat_webhook_url or "").strip()
    if not dry_run and not webhook:
        raise RuntimeError("未配置 WECHAT_WEBHOOK_URL，请在 backend/.env 中填写企业微信机器人地址")

    profiles = list_tester_profiles(db)
    alias_lookup = get_alias_lookup(db)
    phone_map = tester_phone_map_from_profiles(profiles)
    client = get_zentao_client()
    project_id = settings.zentao_default_project_id
    overdue = find_overdue_resolved_bugs(
        client,
        project_id,
        alias_lookup=alias_lookup,
        threshold_hours=threshold_hours,
    )

    by_tester: Dict[str, int] = {}
    deliveries: List[Dict[str, Any]] = []
    missing_phones_for: List[str] = []

    for item in overdue:
        by_tester[item.tester] = by_tester.get(item.tester, 0) + 1
        content = build_bug_alert_message(item)
        phone = phone_map.get(item.tester, "")
        entry = {
            "tester": item.tester,
            "bug_id": item.bug_id,
            "phone": phone,
            "content": content,
            "sent": False,
        }
        if not phone and item.tester not in missing_phones_for:
            missing_phones_for.append(item.tester)
        deliveries.append(entry)

    result: Dict[str, Any] = {
        "total": len(overdue),
        "by_tester": by_tester,
        "deliveries": deliveries,
        "sent_count": 0,
    }

    if not overdue:
        result["message"] = "无超过阈值的已解决 Bug，未发送通知。"
        return result

    if missing_phones_for:
        result["missing_phones_for"] = missing_phones_for

    if dry_run:
        result["message"] = "\n".join(d["content"] for d in deliveries)
        return result

    for entry in deliveries:
        phone = entry["phone"]
        mentioned = [phone] if phone else None
        send_wechat_text(webhook, entry["content"], mentioned_mobile_list=mentioned)
        entry["sent"] = True
        result["sent_count"] += 1

    result["message"] = "\n".join(d["content"] for d in deliveries)
    result["sent"] = result["sent_count"] > 0
    return result
