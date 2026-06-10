"""自动化：定位元素类型、所属端、步骤类型与 App 预设。"""

from __future__ import annotations

CLOUD_APP_PACKAGE = "com.solavita.cloud"
PARTNER_APP_PACKAGE = "com.solavita.partner"

ELEMENT_TYPES = [
    {"value": "button", "label": "按钮"},
    {"value": "input", "label": "输入框"},
    {"value": "text", "label": "文本"},
    {"value": "list_item", "label": "列表项"},
    {"value": "image", "label": "图像模板"},
    {"value": "other", "label": "其他"},
]

PLATFORMS = [
    {"value": "cloud_app", "label": "Cloud App"},
    {"value": "partner_app", "label": "Partner App"},
    {"value": "business_web", "label": "Business Web"},
    {"value": "other", "label": "其他"},
]

STEP_TYPES = [
    {"value": "use_locator", "label": "使用定位"},
    {"value": "open_app", "label": "打开 App"},
    {"value": "wait", "label": "等待"},
    {"value": "assert", "label": "断言"},
]

ACTIONS = [
    {"value": "click", "label": "点击"},
    {"value": "input", "label": "输入"},
    {"value": "swipe", "label": "滑动"},
    {"value": "long_press", "label": "长按"},
    {"value": "clear", "label": "清空"},
]

SWIPE_DIRECTIONS = [
    {"value": "up", "label": "向上"},
    {"value": "down", "label": "向下"},
    {"value": "left", "label": "向左"},
    {"value": "right", "label": "向右"},
]

APP_PACKAGES = {
    "cloud_app": CLOUD_APP_PACKAGE,
    "partner_app": PARTNER_APP_PACKAGE,
}

APP_PRESET_OPTIONS = [
    {"value": "cloud_app", "label": "Cloud App（pre）"},
    {"value": "partner_app", "label": "Partner App（pre）"},
]

DEFAULT_ACTION_BY_ELEMENT = {
    "button": "click",
    "input": "input",
    "text": "click",
    "list_item": "click",
    "image": "click",
    "other": "click",
}

RUN_STATUSES = [
    {"value": "pending", "label": "待运行"},
    {"value": "running", "label": "运行中"},
    {"value": "completed", "label": "已完成"},
    {"value": "failed", "label": "失败"},
    {"value": "skipped", "label": "已跳过"},
    {"value": "cancelled", "label": "已取消"},
]

VALID_RUN_STATUSES = {x["value"] for x in RUN_STATUSES}
