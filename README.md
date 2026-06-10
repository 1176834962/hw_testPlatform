# 测试统筹平台

Python (FastAPI) + Vue 3 实现的测试需求统筹与账号管理平台。

## 功能

- **管理员**：默认账号 `admin` / `admin123`（首次部署后请修改密码），负责组员管理与系统配置
- **组员**：由管理员创建，分配「只读」或「可编辑」数据权限（无组长层级）
- **项目管理**：版本进度、需求名称、测试人员、各阶段日期、文档链接
- **文档管理**：常用文档名称与链接
- **平台链接与帐号**：测试/Pre/线上（东南亚、欧洲）× Business/Partner/Ops/Cloud
- **自动化**：自动化项目列表、定位列表（详情页维护元素定位，支持 USB 手机截点）。页面顶部可 **一键启动本机助手**；同事本机需 USB + adb + Python3。
- **重要时间高亮**：用例评审时间、提测时间、上线时间
- **版本进度**：管理员在「进度配置」中维护状态（预置：待评审、测试中、测试完成等）

## 快速启动

### 1. 后端

```bash
cd backend
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. 前端

```bash
cd frontend
bash install.sh    # 或 npm install
npm run dev
```

若 `npm install` 报 `zlib: incorrect data check`，执行：

```bash
rm -rf ~/.npm/_cacache node_modules package-lock.json
npm cache clean --force
cd frontend && npm install
```

建议 Node.js **18+**（当前若为 16，可先升级 Node）。

浏览器访问：http://localhost:5173

## 局域网 / 外网访问

启动后端时已使用 `--host 0.0.0.0`。前端开发模式：

```bash
npm run dev -- --host 0.0.0.0
```

同事可通过 `http://你的IP:5173` 访问。

生产部署建议：前端 `npm run build` 后由 Nginx 托管静态文件，并反向代理 `/api` 到后端。

## 环境变量（可选）

在 `backend/.env` 中配置（可参考 `backend/.env.example`）：

```
SECRET_KEY=你的随机密钥
ADMIN_USERNAME=admin
ADMIN_PASSWORD=你的强密码

# 禅道 旗舰版 IPD 4.5（严格只读，仅 GET + 登录换 Token）
ZENTAO_BASE_URL=http://zentao.skyworthpv.cn/zentao
ZENTAO_API_VERSION=v1
ZENTAO_ACCOUNT=只读账号
ZENTAO_PASSWORD=密码
ZENTAO_DEFAULT_PROJECT_ID=40
ZENTAO_READ_ONLY=true
```

**请勿在聊天/工单里发送禅道密码**，只写在服务器本机 `backend/.env`。建议禅道侧使用仅浏览权限账号。

登录本平台后：`GET /api/zentao/status` 检测连通；管理员 `GET /api/zentao/projects/40/bugs` 只读拉取 Bug。

**项目管理**：需求名称若含迭代代号（如 `HW.202605.1-…`），列表会附带 `zentao_url`，点击在新标签页打开禅道该迭代任务页（`execution-task-{迭代ID}.html`）；匹配时会拉取项目下全部迭代（含已关闭）。

**数据看板 · 人员统计**（`GET /api/dashboard/personnel`）：从禅道聚合四位测试人员按月 Bug/任务/工时；首访约 15～20 秒，结果内存缓存 30 分钟。

**性能说明**：禅道请求使用进程内单例客户端（连接复用 + Token 缓存）、项目迭代列表 TTL 缓存（10 分钟）、Bug 统计合并为单次分页。纯 DB 接口（文档/平台/用户）应亚秒级；需求列表/看板 overview 冷启动约 1 秒内（命中缓存后更快）。

### 已解决 Bug 超时提醒（企业微信）

每天 17:00 扫描禅道 `resolved` 状态 Bug：若 `resolvedDate` 距今超过 24 小时，**每个 Bug 单独发一条消息**并分别 @ 对应测试人员（按 Bug **创建者** `openedBy` 匹配）。文案：`【于"时间"已解决的bug"标题"，超过"N"小时未关闭，请及时关闭】`

在 `backend/.env` 配置 `WECHAT_WEBHOOK_URL` 与四位测试人员手机号（见 `.env.example`），手动试跑：

```bash
cd backend
python scripts/bug_resolve_alert.py --dry-run   # 只看不发
python scripts/bug_resolve_alert.py             # 正式发送
```

定时任务（服务器本地时间为东八区时）：

```bash
0 17 * * * cd /path/to/backend && ./venv/bin/python scripts/bug_resolve_alert.py >> logs/bug_alert.log 2>&1
```

## 目录结构

```
backend/          # FastAPI + SQLite
frontend/         # Vue 3 + Element Plus
locator_agent/    # 本机 USB 助手（服务器提供 package.zip + bootstrap 脚本下载）
```

### 同事本机跑真机（服务器部署后）

1. 浏览器打开平台 **自动化** 页，看顶部助手状态  
2. 未连接时点 **「一键启动本机助手」**，下载 Mac `.command` 或复制终端命令  
3. 首次运行会从服务器下载 `locator-agent` 到 `~/.test-platform/locator-agent` 并启动 `8765` 端口  
4. 保持终端窗口打开，USB 连接手机，回到页面点 **重新检测** → 绿点后可定位、运行  

开发者在仓库根目录也可直接：`./locator_agent/start.sh`
