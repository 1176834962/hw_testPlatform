"""项目需求初始数据（来源：测试组版本进度表，按需求名称去重导入）"""

from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from app.models import DocumentItem, ProgressStatus, Requirement
from app.requirement_dates import align_test_complete_and_online, sync_all_requirement_dates
from app.status_order import migrate_and_sync_progress_statuses

# (版本进度, 优先级, 摘要, 测试人员, 具体分工, 一轮, 二轮, 用例, 提测, 冒烟, 测试完成, 上线, 相关文档)
REQUIREMENT_ROWS: List[Tuple] = [
    (
        "一轮评审",
        "高",
        "HW.202603.3.J-用户端功能优化",
        "史山来,丘其超,郑志",
        "郑志：1-5、19，20\n史山来：6-12、18，21\n丘其超：13-17",
        "2026-03-11",
        "",
        "2026-03-13",
        "2026-03-13",
        "",
        "",
        "2026-03-18",
        "HW.202603.3 版本记录",
    ),
    (
        "测试完毕",
        "高",
        "HW.202601.6-海外运维系统搭建",
        "丘其超,郑志",
        "-",
        "2026-03-03",
        "2026-03-04",
        "2026-03-12",
        "2026-03-18",
        "2026-03-20",
        "",
        "2026-04-07",
        "HW.202601.6版本记录",
    ),
    (
        "测试完毕",
        "高",
        "HW.202603.6 -电池SOC 展示修复",
        "史山来",
        "-",
        "2026-03-21",
        "",
        "2026-03-23",
        "2026-03-21",
        "",
        "",
        "2026-03-26",
        "HW202603.6功能清单",
    ),
    (
        "测试完毕",
        "高",
        "HW.202602.3 - 设备下控功能",
        "史山来",
        "-",
        "2026-03-16",
        "2026-03-20",
        "2026-03-25",
        "2026-03-26",
        "2026-03-27",
        "",
        "2026-04-09",
        "HW.202602.3版本记录",
    ),
    (
        "测试完毕",
        "高",
        "HW.202603.4-阳台光伏数据展示定制化",
        "李杰,丘其超",
        "-",
        "2026-03-27",
        "",
        "2026-04-02",
        "2026-04-07",
        "2026-04-14",
        "",
        "2026-04-16",
        "阳台微逆问题反馈表",
    ),
    (
        "测试完毕",
        "高",
        "HW.202602.1-户用助融模式",
        "郑志,史山来",
        "-",
        "2026-03-20",
        "2026-03-21",
        "2026-04-03",
        "2026-04-03",
        "2026-04-07",
        "",
        "2026-04-16",
        "HW.202602.1版本记录",
    ),
    (
        "测试完毕",
        "高",
        "HW.202603.2-海外工商业系统搭建",
        "丘其超,李杰,史山来",
        "史山来、李杰：工商业业务\n丘其超：合同管理、财务管理、客商管理、系统配置",
        "2026-03-24",
        "2026-03-30",
        "2026-04-18",
        "2026-04-20",
        "2026-04-22",
        "",
        "2026-05-12",
        "HW.202603.2版本记录",
    ),
    (
        "测试完毕",
        "中",
        "HW.202603.5-产品价格体系搭建",
        "史山来,郑志",
        "史山来：需求2\n郑志：需求1、3",
        "2026-04-14",
        "2026-04-22",
        "2026-05-08",
        "2026-05-12",
        "2026-05-13",
        "",
        "2026-05-28",
        "HW.202603.5版本记录",
    ),
    (
        "测试完毕",
        "中",
        "HW.202604.6 - 硕日设备下控功能",
        "丘其超",
        "-",
        "2026-04-28",
        "2026-05-07",
        "2026-05-09",
        "2026-05-11",
        "2026-05-12",
        "",
        "2026-05-21",
        "HW.202604.6版本记录",
    ),
    (
        "测试完毕",
        "高",
        "HW.202604.2-HEMS厂商接入（电享）",
        "李杰",
        "",
        "2026-05-06",
        "2026-05-07",
        "2026-05-14",
        "2026-05-22",
        "2026-05-27",
        "2026-05-28",
        "2026-05-28",
        "HW.202604.2版本记录",
    ),
    (
        "测试中",
        "高",
        "HW.202604.1-欧洲集成模式系统建设（一期）",
        "史山来,郑志,李杰",
        "",
        "2026-04-30",
        "2026-05-08",
        "2026-05-19",
        "2026-05-27",
        "2026-05-28",
        "",
        "2026-06-11",
        "产品需求文档-HW202604.1",
    ),
    (
        "待提测",
        "中",
        "HW.202605.1-收益测算工具",
        "丘其超",
        "",
        "2026-05-18",
        "2026-05-20",
        "",
        "2026-06-11",
        "2026-06-12",
        "",
        "2026-06-25",
        "HW.202605.1版本记录",
    ),
    (
        "待提测",
        "高",
        "HW.202605.9.J-数字地图+监控大屏",
        "李杰",
        "",
        "2026-05-27",
        "",
        "",
        "2026-06-12",
        "2026-06-13",
        "2026-06-17",
        "2026-06-18",
        "HW.202605.9版本记录",
    ),
    (
        "延期",
        "中",
        "HW.202604.7-固德威一体机对接",
        "丘其超",
        "",
        "2026-05-20",
        "2026-05-22",
        "2026-06-12",
        "2026-06-24",
        "2026-06-25",
        "2026-07-09",
        "2026-07-09",
        "HW.202604.7版本记录",
    ),
    (
        "延期",
        "中",
        "HW.202605.2-2026年三四月份优化需求",
        "郑志",
        "",
        "2026-05-21",
        "",
        "",
        "",
        "",
        "",
        "",
        "HW.202605.2版本记录",
    ),
    (
        "延期",
        "低",
        "HW.202605.5-Business平台国际化",
        "李杰,史山来",
        "1、户用光伏、客商管理、财务管理、系统配置\n2、工商业光伏、合同管理、供应链、销售管理",
        "",
        "",
        "",
        "2026-06-05",
        "",
        "",
        "",
        "菜单名称变更",
    ),
]

def _parse_date(value: str) -> Optional[date]:
    value = (value or "").strip()
    if not value:
        return None
    y, m, d = value.split("-")
    return date(int(y), int(m), int(d))


def _build_remark(priority: str, division: str, doc_name: str) -> str:
    parts: List[str] = []
    if priority:
        parts.append(f"优先级：{priority}")
    division = (division or "").strip()
    if division and division != "-":
        parts.append(f"具体分工：{division}")
    doc_name = (doc_name or "").strip()
    if doc_name:
        parts.append(f"相关文档：{doc_name}")
    return "\n".join(parts)


def _resolve_doc_link(db: Session, doc_name: str) -> str:
    doc_name = (doc_name or "").strip()
    if not doc_name:
        return ""
    item = (
        db.query(DocumentItem)
        .filter(DocumentItem.name.contains(doc_name[:20]))
        .first()
    )
    if item:
        return item.url
    return ""


def seed_requirements(db: Session) -> int:
    """按需求名称去重导入，返回新增条数。"""
    migrate_and_sync_progress_statuses(db)

    status_map: Dict[str, int] = {
        s.name: s.id for s in db.query(ProgressStatus).all()
    }
    added = 0
    for row in REQUIREMENT_ROWS:
        (
            status_name,
            priority,
            name,
            testers,
            division,
            r1,
            r2,
            case_t,
            submit_t,
            smoke_t,
            complete_t,
            online_t,
            doc_name,
        ) = row
        if db.query(Requirement).filter(Requirement.name == name).first():
            continue
        doc_link = _resolve_doc_link(db, doc_name)
        complete_d, online_d = align_test_complete_and_online(
            _parse_date(complete_t), _parse_date(online_t)
        )
        req = Requirement(
            name=name,
            progress_status_id=status_map.get(status_name),
            testers=testers.replace(",", "，"),
            round1_review_date=_parse_date(r1),
            round2_review_date=_parse_date(r2),
            case_review_time=_parse_date(case_t),
            submit_test_time=_parse_date(submit_t),
            smoke_pass_time=_parse_date(smoke_t),
            test_complete_time=complete_d,
            online_time=online_d,
            doc_link=doc_link,
            remark=_build_remark(priority, division, doc_name if not doc_link else ""),
        )
        if doc_link and doc_name:
            extra = f"相关文档：{doc_name}"
            req.remark = (req.remark + "\n" + extra).strip() if req.remark else extra
        db.add(req)
        added += 1
    db.commit()
    sync_all_requirement_dates(db)
    return added
