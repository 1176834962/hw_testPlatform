"""自动化表结构增量迁移（SQLite）。"""

from __future__ import annotations

from sqlalchemy import inspect, text

from app.database import engine


def migrate_automation_tables() -> None:
    inspector = inspect(engine)
    if not inspector.has_table("automation_locator_entries"):
        return
    columns = {c["name"] for c in inspector.get_columns("automation_locator_entries")}
    with engine.begin() as conn:
        if "element_type" not in columns:
            conn.execute(
                text(
                    "ALTER TABLE automation_locator_entries "
                    "ADD COLUMN element_type VARCHAR(32) DEFAULT 'other'"
                )
            )
        if "platform" not in columns:
            conn.execute(
                text(
                    "ALTER TABLE automation_locator_entries "
                    "ADD COLUMN platform VARCHAR(32) DEFAULT 'other'"
                )
            )
        if "template_image" not in columns:
            conn.execute(
                text(
                    "ALTER TABLE automation_locator_entries "
                    "ADD COLUMN template_image TEXT DEFAULT ''"
                )
            )

    if not inspector.has_table("automation_project_runs"):
        return
    run_columns = {c["name"] for c in inspector.get_columns("automation_project_runs")}
    with engine.begin() as conn:
        if "started_at" not in run_columns:
            conn.execute(
                text("ALTER TABLE automation_project_runs ADD COLUMN started_at DATETIME")
            )
        if "scheduled_at" in run_columns:
            conn.execute(
                text(
                    "UPDATE automation_project_runs "
                    "SET started_at = scheduled_at "
                    "WHERE started_at IS NULL"
                )
            )
        if "project_name" not in run_columns:
            conn.execute(
                text(
                    "ALTER TABLE automation_project_runs "
                    "ADD COLUMN project_name VARCHAR(256) DEFAULT ''"
                )
            )
        if "finished_at" not in run_columns:
            conn.execute(
                text("ALTER TABLE automation_project_runs ADD COLUMN finished_at DATETIME")
            )
        if "steps_snapshot_json" not in run_columns:
            conn.execute(
                text(
                    "ALTER TABLE automation_project_runs "
                    "ADD COLUMN steps_snapshot_json TEXT DEFAULT '[]'"
                )
            )
        if "step_logs_json" not in run_columns:
            conn.execute(
                text(
                    "ALTER TABLE automation_project_runs "
                    "ADD COLUMN step_logs_json TEXT DEFAULT '[]'"
                )
            )
        if "failure_screenshot" not in run_columns:
            conn.execute(
                text(
                    "ALTER TABLE automation_project_runs "
                    "ADD COLUMN failure_screenshot TEXT DEFAULT ''"
                )
            )
        if "failure_step_index" not in run_columns:
            conn.execute(
                text(
                    "ALTER TABLE automation_project_runs "
                    "ADD COLUMN failure_step_index INTEGER DEFAULT 0"
                )
            )

    if inspector.has_table("automation_project_steps"):
        with engine.begin() as conn:
            conn.execute(
                text("DELETE FROM automation_project_steps WHERE step_type = 'hide_keyboard'")
            )
            conn.execute(
                text(
                    "UPDATE automation_project_steps "
                    "SET params_json = '{}' WHERE step_type = 'assert'"
                )
            )
            conn.execute(
                text(
                    "UPDATE automation_project_steps "
                    "SET step_type = 'open_app' WHERE step_type = 'switch_app'"
                )
            )
            conn.execute(
                text("DELETE FROM automation_project_steps WHERE step_type = 'open_web'")
            )

    run_columns = {c["name"] for c in inspect(engine).get_columns("automation_project_runs")}
    if "scheduled_at" in run_columns:
        _rebuild_runs_table_without_scheduled_at()


def _rebuild_runs_table_without_scheduled_at() -> None:
    """旧版 runs 表含 scheduled_at NOT NULL，重建为仅 started_at。"""
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                CREATE TABLE automation_project_runs_new (
                    id INTEGER PRIMARY KEY,
                    project_id INTEGER NOT NULL,
                    project_name VARCHAR(256) DEFAULT '',
                    started_at DATETIME NOT NULL,
                    finished_at DATETIME,
                    status VARCHAR(32) NOT NULL DEFAULT 'pending',
                    created_by VARCHAR(64) DEFAULT '',
                    remark TEXT DEFAULT '',
                    result_message TEXT DEFAULT '',
                    steps_snapshot_json TEXT DEFAULT '[]',
                    step_logs_json TEXT DEFAULT '[]',
                    created_at DATETIME,
                    updated_at DATETIME,
                    FOREIGN KEY(project_id) REFERENCES automation_projects(id)
                )
                """
            )
        )
        conn.execute(
            text(
                """
                INSERT INTO automation_project_runs_new (
                    id, project_id, project_name, started_at, finished_at, status,
                    created_by, remark, result_message, steps_snapshot_json,
                    step_logs_json, created_at, updated_at
                )
                SELECT
                    id,
                    project_id,
                    COALESCE(project_name, ''),
                    COALESCE(started_at, scheduled_at, created_at),
                    finished_at,
                    status,
                    COALESCE(created_by, ''),
                    COALESCE(remark, ''),
                    COALESCE(result_message, ''),
                    COALESCE(steps_snapshot_json, '[]'),
                    COALESCE(step_logs_json, '[]'),
                    created_at,
                    updated_at
                FROM automation_project_runs
                """
            )
        )
        conn.execute(text("DROP TABLE automation_project_runs"))
        conn.execute(text("ALTER TABLE automation_project_runs_new RENAME TO automation_project_runs"))
