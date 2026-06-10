"""月度复盘初始数据。"""

from app.models import MonthlyRetrospective
from app.retrospective_utils import dump_rows, dump_strings
from app.schemas import RetrospectiveScaleRow

MARCH_2026_COMPLETED = [
    RetrospectiveScaleRow(
        project_name="HW.202603.3.J-用户端功能优化",
        online_time="2026/03/18",
        participants="史山来、郑志、丘其超",
        bug_count="15条",
        status="已上线",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202603.6-电池SOC 展示修复",
        online_time="2026/03/26",
        participants="史山来",
        bug_count="6条",
        status="已上线",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202601.6-海外运维系统搭建",
        online_time="2026/04/09",
        participants="郑志、丘其超",
        bug_count="94条",
        status="已上线",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202602.3-设备下控功能",
        online_time="2026/04/09",
        participants="史山来",
        bug_count="22条",
        status="已上线",
    ),
]

MARCH_2026_PLANNED = [
    RetrospectiveScaleRow(
        project_name="HW.202602.1-户用助融模式",
        online_time="2026/04/23",
        participants="史山来、郑志",
        bug_count="79条",
        status="测试中",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202603.4-阳台光伏数据展示定制化",
        online_time="2026/04/16",
        participants="丘其超、李杰",
        bug_count="-",
        status="待提测",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202603.2-海外工商业系统搭建",
        online_time="2026/04/30",
        participants="史山来、李杰、丘其超",
        bug_count="-",
        status="待提测",
    ),
]

MARCH_2026_PROBLEMS = [
    "测试环境没有海外环境，只有上线时才能验证，会存在异常情况导致上线战线拉长",
    "线上环境遇到的问题较多，如：接口报无权限、登录账号时报服务错误、翻译词条没导入等，耽搁上线验证",
    "海外云平台存在一些电站脏数据，运维系统涉及电站的功能验证时发现有脏数据干扰，排查较耗时，是否定期清洗下生产环境的脏数据",
    "新系统上线时总遇到登录页打开503或系统繁忙，最后还是得找昂哥维护修改，耽搁上线验证",
    "无明确线上数据正确的电站，测试相关模块是拿既有的电站可能会出现未知阻碍",
]

MARCH_2026_TODOS = [
    "海外建立一个线上问题表，进行问题统计，修复完成之后及时关闭，状态实时更新--杰哥提供模版",
    "禅道操作次数过少提醒",
    "冒烟建立测试单，测试单关联冒烟case,需求另行建测试单，冒烟测试单通过后导出报告发送邮件",
    "考勤：2天以上的 提前报备申请",
    "bug规范：与开发共同，规范bug描述等。保证bug开发可以读懂",
    "上线提前一天准备测试数据，保证上线流程通畅，以及上线验证case提前准备，五点之前测试组内过一下准备工作",
    "数据清晰待沟通",
]

MAY_2026_COMPLETED = [
    RetrospectiveScaleRow(
        project_name="HW.202603.2-海外工商业系统搭建",
        online_time="2026/05/12",
        participants="史山来、李杰、丘其超",
        bug_count="213条",
        status="已上线",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202603.5-产品价格体系搭建",
        online_time="2026/05/28",
        participants="史山来、郑志",
        bug_count="142条",
        status="已上线",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202604.6 - 硕日设备下控功能",
        online_time="2026/05/21",
        participants="丘其超",
        bug_count="21条",
        status="已上线",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202604.2-HEMS厂商接入（电享）",
        online_time="2026/05/28",
        participants="李杰",
        bug_count="55条",
        status="已上线",
    ),
]

MAY_2026_PLANNED = [
    RetrospectiveScaleRow(
        project_name="HW.202604.1-欧洲集成模式系统建设（一期）",
        online_time="2026/06/11",
        participants="史山来、郑志、李杰",
        bug_count="109条",
        status="测试中",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202605.1-收益测算工具",
        online_time="2026/06/25",
        participants="丘其超",
        bug_count="-",
        status="待提测",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202605.9.J-数字地图+监控大屏",
        online_time="2026/06/18",
        participants="李杰",
        bug_count="-",
        status="待提测",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202604.7-固德威一体机对接",
        online_time="",
        participants="丘其超",
        bug_count="-",
        status="待提测",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202605.2-2026年三四月份优化需求",
        online_time="",
        participants="郑志",
        bug_count="-",
        status="待提测",
    ),
    RetrospectiveScaleRow(
        project_name="HW.202605.5-Business平台国际化",
        online_time="",
        participants="史山来、李杰",
        bug_count="-",
        status="待提测",
    ),
]

APRIL_2026_PROBLEMS = [
    "部分开发修改完bug不自测",
    "用例导入后没生成用例步骤，批量执行用例时会报错，需要一条条执行",
    "【延期处理】这个状态是已解决状态，但是开发并未解决完此bug，无法追踪最新流转状态",
    "产品未按照需求验收",
]

APRIL_2026_TODOS = [
    "生产问题及时记录",
    "iot点位自动化",
    "统计一下测试机",
]

MAY_2026_PROBLEMS = [
    "iot工作交接",
    "郑志借调",
]

MAY_2026_TODOS = [
    "pre环境也需要增加菜单",
    "测试单要在报告导出之前关闭",
    "API每个月2个正常完成，按照各自的分配任务进行",
    "测试进度在记录平台维护",
    "了解国内的平台内容",
    "用例评审发送到测试组内进行，要参加国内的用例评审",
]

SCALE_SHEET_URL = (
    "https://doc.weixin.qq.com/sheet/e3_AG4AQAZ0AAw0gurtayoSCS2MtB96o"
    "?scode=AGsAnweJAA0mG7zVkvAS8A-QZEAGc&tab=3iwjae"
)
ONLINE_ISSUES_URL = (
    "https://doc.weixin.qq.com/sheet/e3_AS8A-QZEAGcCNH2Xkdb5YQe6rWStb"
    "?scode=AGsAnweJAA03valOnXAS8A-QZEAGc&tab=BB08J2"
)
MARCH_2026_ONLINE_ISSUES_URL = (
    "https://doc.weixin.qq.com/smartsheet/s3_AG4AQAZ0AAwCN7X0015KvR0m39Jnd"
    "?scode=AGsAnweJAA072CUbItAS8A-QZEAGc&tab=q979lj&viewId=vukaF8"
)


def migrate_retrospective_urls(db) -> None:
    """将已入库复盘文档的线上问题链接同步为最新地址。"""
    rows = db.query(MonthlyRetrospective).all()
    changed = False
    for row in rows:
        url = row.online_issues_url or ""
        if "CNH2Xkdb5YQe6rWStb" in url and "03valOnXAS8A" not in url:
            row.online_issues_url = ONLINE_ISSUES_URL
            changed = True
        elif not url.strip():
            row.online_issues_url = ONLINE_ISSUES_URL
            changed = True
    if changed:
        db.commit()


def _seed_month(
    db,
    *,
    year_month: str,
    title: str,
    scale_completed: list,
    scale_planned: list,
    problems: list,
    todos: list,
    scale_sheet_url: str = SCALE_SHEET_URL,
    online_issues_url: str = ONLINE_ISSUES_URL,
) -> bool:
    if db.query(MonthlyRetrospective).filter(MonthlyRetrospective.year_month == year_month).first():
        return False
    db.add(
        MonthlyRetrospective(
            year_month=year_month,
            title=title,
            scale_sheet_url=scale_sheet_url,
            online_issues_url=online_issues_url,
            scale_completed_json=dump_rows(scale_completed),
            scale_planned_json=dump_rows(scale_planned),
            problems_json=dump_strings(problems),
            todos_json=dump_strings(todos),
        )
    )
    return True


def seed_retrospectives(db) -> None:
    migrate_retrospective_urls(db)
    added = False
    added |= _seed_month(
        db,
        year_month="2026-03",
        title="202603复盘会",
        scale_completed=MARCH_2026_COMPLETED,
        scale_planned=MARCH_2026_PLANNED,
        problems=MARCH_2026_PROBLEMS,
        todos=MARCH_2026_TODOS,
        online_issues_url=MARCH_2026_ONLINE_ISSUES_URL,
    )
    added |= _seed_month(
        db,
        year_month="2026-04",
        title="202604复盘会",
        scale_completed=[],
        scale_planned=[],
        problems=APRIL_2026_PROBLEMS,
        todos=APRIL_2026_TODOS,
    )
    added |= _seed_month(
        db,
        year_month="2026-05",
        title="202605复盘会",
        scale_completed=MAY_2026_COMPLETED,
        scale_planned=MAY_2026_PLANNED,
        problems=MAY_2026_PROBLEMS,
        todos=MAY_2026_TODOS,
    )
    if added:
        db.commit()
