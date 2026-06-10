#!/usr/bin/env python3
"""
已解决 Bug 超时提醒（建议每天 17:00 由 cron 执行）。

用法（在 backend 目录）：
  python scripts/bug_resolve_alert.py
  python scripts/bug_resolve_alert.py --dry-run
  python scripts/bug_resolve_alert.py --hours 24

cron 示例（每天下午 5 点，Asia/Shanghai）：
  0 17 * * * cd /path/to/backend && ./venv/bin/python scripts/bug_resolve_alert.py >> logs/bug_alert.log 2>&1
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.bug_resolve_alert import run_bug_resolve_alert
from app.database import SessionLocal
from app.holiday_check import get_holiday_info, is_chinese_workday


def main() -> int:
    parser = argparse.ArgumentParser(description="禅道已解决 Bug 超时企业微信提醒")
    parser.add_argument(
        "--hours",
        type=int,
        default=24,
        help="resolvedDate 距今超过多少小时则提醒（默认 24）",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="只扫描并打印，不发送企业微信",
    )
    parser.add_argument(
        "--skip-holiday-check",
        action="store_true",
        help="跳过节假日判断，强制执行（节假日/补班测试用）",
    )
    args = parser.parse_args()

    # 节假日 / 补班判断
    if not args.skip_holiday_check:
        holiday_info = get_holiday_info()
        if not holiday_info["is_workday"]:
            label = holiday_info.get("holiday_name") or holiday_info.get("type_name") or "休息日"
            print(f"[SKIP] 今日为{label}，非工作日，跳过 Bug 超时提醒。")
            print("       如需强制执行请使用 --skip-holiday-check")
            return 0
        if holiday_info.get("api_available"):
            week_note = f"（周{holiday_info.get('week', '?')}）" if holiday_info.get("week", -1) >= 0 else ""
            print(f"[INFO] 今日为工作日{week_note}，开始巡检...")
        else:
            print("[WARN] 节假日 API 不可用，回退为简单周末判断。")

    db = SessionLocal()
    try:
        try:
            result = run_bug_resolve_alert(
                db, dry_run=args.dry_run, threshold_hours=args.hours
            )
        except Exception as exc:
            print(f"[ERROR] {exc}", file=sys.stderr)
            return 1
    finally:
        db.close()

    print(f"合计超时 Bug：{result['total']}")
    if result.get("by_tester"):
        for name, count in result["by_tester"].items():
            print(f"  {name}: {count}")
    if result.get("missing_phones_for"):
        print(f"[WARN] 以下人员未配置手机号，无法 @：{result['missing_phones_for']}")

    deliveries = result.get("deliveries") or []
    if deliveries:
        print("---")
        for idx, item in enumerate(deliveries, 1):
            phone_note = f" @{item['phone']}" if item.get("phone") else " (无手机号)"
            print(f"[{idx}]{phone_note}")
            print(item["content"])
            print()

    if result.get("sent"):
        print(f"已发送 {result.get('sent_count', 0)} 条消息至企业微信。")
    elif args.dry_run and result["total"] > 0:
        print("dry-run 模式，未实际发送。")
    elif result["total"] == 0:
        print(result.get("message") or "无待发送消息。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
