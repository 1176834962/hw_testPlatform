"""业务初始数据：相关文档与平台帐号（可按名称/链接去重导入）"""

from app.models import DocumentItem, EnvType, PlatformAccount, PlatformType, RegionType

DOCUMENTS = [
    ("自用海外测试需求表", "https://doc.weixin.qq.com/sheet/e3_AS8A-QZEAGcCNVKrLUl73T06o7tap?scode=AGsAnweJAA0rrDXJ3XAS8A-QZEAGc&tab=BB08J2", 1),
    ("测试组-版本进度", "https://doc.weixin.qq.com/sheet/e3_AG4AQAZ0AAw0gurtayoSCS2MtB96o?scode=AGsAnweJAA0mG7zVkvAS8A-QZEAGc&tab=3iwjae", 2),
    ("测试规范表", "https://doc.weixin.qq.com/doc/w3_AG4AQAZ0AAwe8dFF01SRVSg0V3MUc?scode=AGsAnweJAA0NHSsY1PAS8A-QZEAGc", 3),
    ("环境帐号汇总", "https://doc.weixin.qq.com/sheet/e3_AG4AQAZ0AAwlv9qfBZNSFC0fspAEu?scode=AGsAnweJAA0cR66of0AS8A-QZEAGc&tab=0pzedu", 4),
    ("海外云平台与 IoT 系统点位映射表", "https://doc.weixin.qq.com/sheet/e3_ASMACQaZALMCNzaU9gvAMQdmnry1u?scode=AGsAnweJAA01i4ldQBAS8A-QZEAGc&tab=h936kg", 5),
    ("海外点位与数据库字段映射", "https://doc.weixin.qq.com/sheet/e3_AaIA0Qa8ABI00s1acObRoCbp0mUT1?scode=AGsAnweJAA0X3a81ztAS8A-QZEAGc&tab=BB08J2", 6),
    ("创维光伏IOT测点列表", "https://doc.weixin.qq.com/sheet/e3_AZ8AkQbMANcCN011mpruDRYiDUmDh?scode=AGsAnweJAA0SfRObSGAS8A-QZEAGc&tab=000004", 7),
    ("MQTT使用方式", "https://doc.weixin.qq.com/doc/w3_AS8A-QZEAGcCNMEcNCL2JTdC6ZVuS?scode=AGsAnweJAA00XdGkmmAS8A-QZEAGc", 8),
    ("2026年生产问题反馈表", "https://doc.weixin.qq.com/smartsheet/s3_AG4AQAZ0AAwCN7X0015KvR0m39Jnd?scode=AGsAnweJAA072CUbItAS8A-QZEAGc&tab=q979lj&viewId=vukaF8", 9),
    ("冒烟参考", "https://doc.weixin.qq.com/doc/w3_AbwAuAbkABkCNnlNX01EUR6akUB1C?scode=AGsAnweJAA0NgEMuvlAS8A-QZEAGc", 10),
    ("海外线上问题跟进表", "https://doc.weixin.qq.com/sheet/e3_AS8A-QZEAGcCNH2Xkdb5YQe6rWStb?scode=AGsAnweJAA03valOnXAS8A-QZEAGc&tab=BB08J2", 11),
    ("bug规范文档", "https://doc.weixin.qq.com/doc/w3_AS8A-QZEAGcCNLV2ip00FSme8oXHm?scode=AGsAnweJAA02IdSIiBAS8A-QZEAGc", 12),
    ("上线验证表格", "https://doc.weixin.qq.com/smartsheet/s3_AG4AQAZ0AAwCNcF101hCxSsW77yj8?scode=AGsAnweJAA0fRadHOVAS8A-QZEAGc&tab=63F7UO&viewId=v4bVLZ", 13),
    ("线上遗留问题", "https://doc.weixin.qq.com/sheet/e3_AS8A-QZEAGcCNd2ZY9MEoRCeOd9DB?scode=AGsAnweJAA0bU3l61CAS8A-QZEAGc&tab=BB08J2", 14),
    ("测试机", "https://doc.weixin.qq.com/sheet/e3_AbwAuAbkABkJUmvJxG6SbuxWSvcs2?scode=AGsAnweJAA0z6qKcBAAS8A-QZEAGc&tab=BB08J2", 15),
    ("常见问题汇总表", "https://doc.weixin.qq.com/sheet/e3_ASMACQaZALMCNYhQtifQpSnK0nWtu?scode=AGsAnweJAA0VJV5J8MAG4AQAZ0AAw&tab=BB08J2", 16),
]

# env, region, platform, url, username, password, remark, sort_order
PLATFORMS = [
    # business
    (EnvType.test, RegionType.none, PlatformType.business,
     "http://ospv1-hpv.skyworthpv.cn/#/welcome", "hi@solavita.com", "123456", "测试环境", 10),
    (EnvType.pre, RegionType.none, PlatformType.business,
     "http://ospvpre-hpv.skyworthpv.cn/#/welcome", "1152499034@qq.com", "123456", "Pre环境", 11),
    (EnvType.online, RegionType.southeast_asia, PlatformType.business,
     "https://sea-biz.solavita.com/#/welcome", "hi@solavita.com", "jscw123!@#", "东南亚线上", 12),
    (EnvType.online, RegionType.europe, PlatformType.business,
     "https://eu-biz.solavita.com/#/welcome", "hi@solavita.com", "jscw123!@#", "欧洲线上", 13),
    # cloud
    (EnvType.test, RegionType.none, PlatformType.cloud,
     "http://ospv1-cloud.skyworthpv.cn/#/welcome", "1152499034@qq.com", "123456", "测试环境", 20),
    (EnvType.pre, RegionType.none, PlatformType.cloud,
     "http://ospvpre-cloud.skyworthpv.cn/#/login?redirect=/welcome", "hi@solavita.com", "123456", "Pre环境", 21),
    (EnvType.online, RegionType.southeast_asia, PlatformType.cloud,
     "https://sea-cloud.solavita.com/#/welcome", "hi@solavita.com", "jscw123!@#", "东南亚线上", 22),
    (EnvType.online, RegionType.europe, PlatformType.cloud,
     "https://eu-cloud.solavita.com/#/login?redirect=/welcome", "hi@solavita.com", "jscw123!@#", "欧洲线上", 23),
    # partner
    (EnvType.test, RegionType.none, PlatformType.partner,
     "http://ospv1-partner.skyworthpv.cn/#/welcome", "1671315@skyworth.com", "357718", "测试环境", 30),
    (EnvType.pre, RegionType.none, PlatformType.partner,
     "http://ospvpre-partner.skyworthpv.cn/#/login?redirect=/welcome", "1152499034@qq.com", "123456", "Pre环境", 31),
    (EnvType.online, RegionType.southeast_asia, PlatformType.partner,
     "https://sea-partner.solavita.com/#/login", "cosmopolitan4569823@gmail.com", "jscw123!@#", "东南亚线上", 32),
    (EnvType.online, RegionType.europe, PlatformType.partner,
     "https://eu-partner.solavita.com/#/login?redirect=/organizeManagement/employeeList",
     "cosmopolitan4569823@gmail.com", "jscw123!@#", "欧洲线上", 33),
    (EnvType.online, RegionType.europe, PlatformType.partner,
     "https://eu-partner.solavita.com/#/login?redirect=/organizeManagement/employeeList",
     "1531270146@qq.com", "123456", "欧洲站点-渠道管理员", 34),
    # iot
    (EnvType.test, RegionType.none, PlatformType.iot,
     "http://ospv1-iot.skyworthpv.cn/#/welcome", "1152499034@qq.com", "123456", "测试环境", 40),
    (EnvType.pre, RegionType.none, PlatformType.iot,
     "http://ospvpre-iot.skyworthpv.cn/#/login?redirect=/welcome", "1152499034@qq.com", "123456", "Pre环境", 41),
    (EnvType.online, RegionType.southeast_asia, PlatformType.iot,
     "https://sea-iot.solavita.com/#/welcome", "hi@solavita.com", "jscw123!@#", "东南亚线上", 42),
    (EnvType.online, RegionType.europe, PlatformType.iot,
     "https://eu-iot.solavita.com/#/login", "hi@solavita.com", "jscw123!@#", "欧洲线上", 43),
    # ops
    (EnvType.test, RegionType.none, PlatformType.ops,
     "http://ospv1-ops.skyworthpv.cn/#/welcome", "1152499034@qq.com", "123456", "测试环境", 50),
    (EnvType.pre, RegionType.none, PlatformType.ops,
     "http://ospvpre-ops.skyworthpv.cn/#/login?redirect=/welcome", "1152499034@qq.com", "123456", "Pre环境", 51),
    (EnvType.online, RegionType.southeast_asia, PlatformType.ops,
     "https://sea-ops.solavita.com/#/welcome", "hi@solavita.com", "jscw123!@#", "东南亚线上", 52),
    (EnvType.online, RegionType.europe, PlatformType.ops,
     "https://eu-ops.solavita.com/#/welcome", "hi@solavita.com", "jscw123!@#", "欧洲线上", 53),
]


def seed_business_content(db) -> tuple[int, int]:
    doc_added = 0
    for name, url, sort_order in DOCUMENTS:
        exists = db.query(DocumentItem).filter(DocumentItem.name == name).first()
        if not exists:
            db.add(DocumentItem(name=name, url=url, sort_order=sort_order))
            doc_added += 1

    plat_added = 0
    for env, region, platform, url, username, password, remark, sort_order in PLATFORMS:
        exists = (
            db.query(PlatformAccount)
            .filter(
                PlatformAccount.platform == platform,
                PlatformAccount.env == env,
                PlatformAccount.region == region,
                PlatformAccount.url == url,
                PlatformAccount.username == username,
            )
            .first()
        )
        if not exists:
            db.add(
                PlatformAccount(
                    env=env,
                    region=region,
                    platform=platform,
                    url=url,
                    username=username,
                    password=password,
                    remark=remark,
                    sort_order=sort_order,
                )
            )
            plat_added += 1

    db.commit()
    return doc_added, plat_added
