from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    secret_key: str = "test-platform-secret-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    database_url: str = "sqlite:///./data/platform.db"
    admin_username: str = "admin"
    admin_password: str = "admin123"

    # 禅道（旗舰版 IPD 4.x，示例项目见 project-index-40）
    zentao_base_url: str = "http://zentao.skyworthpv.cn/zentao"
    zentao_api_version: str = "v1"
    zentao_account: str = ""
    zentao_password: str = ""
    zentao_default_project_id: int = 40
    # 必须为 true：仅 GET 查询 + 登录换 Token，禁止改禅道数据
    zentao_read_only: bool = True

    # 企业微信机器人（已解决 Bug 超时提醒脚本）
    wechat_webhook_url: str = ""
    tester_phone_zhengzhi: str = ""
    tester_phone_shishanlai: str = ""
    tester_phone_lijie: str = ""
    tester_phone_qiuqichao: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
