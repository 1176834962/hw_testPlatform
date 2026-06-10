#!/usr/bin/env python3
"""手动导入文档与平台帐号：在 backend 目录执行 python scripts/import_seed.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal
from app.seed_content import seed_business_content

if __name__ == "__main__":
    db = SessionLocal()
    try:
        docs, plats = seed_business_content(db)
        print(f"导入完成：新增文档 {docs} 条，新增平台帐号 {plats} 条")
    finally:
        db.close()
