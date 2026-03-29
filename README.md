# boss-mcp

Boss直聘 MCP 服务 — 让你的 AI 助手搜索岗位、分析职位、优化简历、投递工作。

基于 [zhihu-mcp](../zhihu-mcp) 的架构设计，使用 Python + Playwright + FastMCP 实现。

## 功能总览

| # | MCP 工具 | 说明 |
|---|---------|------|
| 1 | `check_login_status` | 检查 Boss直聘 登录状态 |
| 2 | `delete_cookies` | 删除 cookies，重置登录状态 |
| 3 | `search_jobs` | 搜索岗位（支持城市/经验/学历/薪资筛选） |
| 4 | `get_job_detail` | 获取岗位详情 + 自动分析技术栈要求 |
| 5 | `apply_job` | 投递岗位 / 发起沟通 |
| 6 | `resume_advice` | 根据岗位要求提供简历优化建议 |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
python -m playwright install chromium
```

### 2. 登录 Boss直聘

```bash
python login.py
```

弹出浏览器后使用 Boss直聘 App 扫码登录，cookies 自动保存。

### 3. 启动 MCP 服务

```bash
# 默认：端口 18061
python main.py

# 无头模式
python main.py --headless

# 自定义端口
python main.py --port 8080
```

MCP 服务运行在：`http://localhost:18061/mcp`

### 4. 配置代理（可选）

```bash
set BOSS_PROXY=http://user:pass@proxy:port
python main.py
```

## MCP 客户端接入

### Claude Code

```bash
claude mcp add --transport http boss-mcp http://localhost:18061/mcp
```

### Open Code

```bash
opencode mcp add
# 名称: boss-mcp
# 类型: Remote
# URL: http://localhost:18061/mcp
```

### Cursor

创建 `.cursor/mcp.json`：

```json
{
  "mcpServers": {
    "boss-mcp": {
      "url": "http://localhost:18061/mcp"
    }
  }
}
```

### VS Code

创建 `.vscode/mcp.json`：

```json
{
  "servers": {
    "boss-mcp": {
      "url": "http://localhost:18061/mcp",
      "type": "http"
    }
  }
}
```

## OpenCode 技能

安装技能后可让 AI 自动按流程操作：

```bash
# Windows
copy skills\boss-auth\SKILL.md %USERPROFILE%\.agents\skills\boss-auth\SKILL.md
copy skills\boss-job\SKILL.md %USERPROFILE%\.agents\skills\boss-job\SKILL.md

# Linux / Mac
cp -r skills/boss-auth ~/.agents/skills/
cp -r skills/boss-job ~/.agents/skills/
```

| 技能 | 用途 | 触发词 |
|------|------|--------|
| `boss-auth` | 登录状态检查、扫码登录、退出登录 | "登录Boss"、"检查登录" |
| `boss-job` | 搜索岗位、查看详情、简历建议、投递 | "搜工作"、"看岗位详情"、"简历建议" |

## 文件输出

搜索和岗位详情会自动保存到 `search_results/` 目录：

```
search_results/
├── Python开发_全国_20260328_100000.md     # 搜索结果列表
├── Python高级开发工程师_20260328_100500.md  # 岗位详情（含技术栈分析）
└── ...
```

## 项目结构

```
boss-mcp/
├── browser/
│   ├── __init__.py
│   └── manager.py              # Playwright 浏览器管理 + 反检测
├── boss/
│   ├── __init__.py
│   ├── actions.py              # Boss直聘 浏览器自动化操作
│   ├── cookies.py              # Cookie 持久化
│   └── service.py              # 服务层（桥接 actions 与 MCP）
├── server/
│   ├── __init__.py
│   └── tools.py                # MCP 工具定义与注册
├── skills/
│   ├── boss-auth/
│   │   └── SKILL.md            # 认证管理技能
│   └── boss-job/
│       └── SKILL.md            # 岗位操作技能
├── cookies/                    # cookies 存储目录
├── search_results/             # 搜索结果输出目录
├── main.py                     # MCP 服务入口（端口 18061）
├── login.py                    # 登录工具
├── requirements.txt
├── pyproject.toml
├── README.md
└── .gitignore
```

## 使用示例

```
帮我搜索北京的 Python 开发岗位
```

```
看第 2 条岗位的详情
```

```
根据这个岗位要求，给我的简历提些建议
```

```
帮我投递这个岗位
```

## 注意事项

- **登录**：Boss直聘同一账号不能在多处网页端同时登录
- **Cookie 过期**：如果操作提示未登录，重新运行 `python login.py`
- **频率控制**：建议搜索间隔 10-30 秒，投递间隔 1-2 分钟
- **反爬检测**：Boss直聘有较强的反爬机制，建议合理控制操作频率
- **端口**：默认端口 18061（与 zhihu-mcp 的 18060 区分）

## 风险提示

- 该项目仅供学习目的，禁止用于违法行为
- 自动化操作可能触发 Boss直聘的风控机制
- 请妥善保管 cookies 文件，不要泄露给他人
