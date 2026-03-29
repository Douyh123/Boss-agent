# Boss直聘 MCP Server & Agent

Boss直聘 MCP 服务与智能求职助手 — 让你的 AI 助手搜索岗位、分析职位、优化简历、投递工作。

基于 Python + Playwright + FastMCP + LangChain 实现，支持两种使用模式：
- **MCP 服务器模式**：作为 MCP 工具提供给 AI 助手（如 Claude Desktop）
- **Agent 模式**：直接与用户交互的智能求职助手

## ✨ 功能特性

### MCP 工具列表
| 工具 | 说明 |
|------|------|
| `check_login_status` | 检查 Boss直聘 登录状态 |
| `delete_cookies` | 删除 cookies，重置登录状态 |
| `search_jobs` | 搜索岗位（支持城市/经验/学历/薪资筛选） |
| `get_job_detail` | 获取岗位详情 + 自动分析技术栈要求 |
| `apply_job` | 投递岗位 / 发起沟通 |
| `resume_advice` | 根据岗位要求提供简历优化建议 |

### Agent 功能
- 🏢 **智能岗位搜索**：支持多维度筛选（城市、经验、学历、薪资）
- 📋 **岗位详情分析**：自动提取技术栈、经验要求等关键信息
- 📄 **简历优化建议**：基于岗位要求提供针对性简历改进建议
- 💼 **一键投递**：安全确认后自动投递岗位
- 🔐 **登录状态管理**：自动检查和维护登录状态

## 🚀 快速开始

### 环境要求
- Python >= 3.10
- Boss直聘账号

### 1. 安装依赖

```bash
# 克隆项目
git clone <repository-url>
cd boss-mcp

# 安装 Python 依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
python -m playwright install chromium
```

### 2. 配置环境变量

创建 `.env` 文件：

```bash
# AI 模型配置（Agent 模式需要）
HUOSHAN_API_KEY=your_api_key_here  # 或其他支持的 API Key

# 可选：自定义模型配置
# OPENAI_API_KEY=your_openai_key
# ZHIPUAI_API_KEY=your_zhipu_key
```

### 3. 登录 Boss直聘

```bash
# 运行登录脚本
python login.py
```

弹出浏览器后使用 Boss直聘 App 扫码登录，cookies 将自动保存到 `cookies/cookies.json`。

## 📖 使用方法

### 模式一：MCP 服务器模式

适合集成到 AI 助手（如 Claude Desktop）中使用：

```bash
# 启动 MCP 服务
python mcp-main.py

# 或指定端口和模式
python mcp-main.py --port 8080 --headless
```

服务将在 `http://localhost:18061/mcp` 启动。

#### Claude Desktop 配置示例

在 `claude_desktop_config.json` 中添加：

```json
{
  "mcpServers": {
    "boss-mcp": {
      "command": "python",
      "args": ["/path/to/boss-mcp/mcp-main.py"],
      "env": {
        "PYTHONPATH": "/path/to/boss-mcp"
      }
    }
  }
}
```

### 模式二：Agent 模式

直接与智能求职助手对话：

```bash
# 启动 Agent
python anent/boss_main.py
```

#### 对话示例

```
用户: 搜杭州的Python岗位
助手: 共搜索到 15 条结果:
1. Python开发工程师 — 阿里巴巴 — 15-30k — 杭州
2. 后端开发工程师 — 腾讯 — 20-40k — 杭州
...

用户: 看第1条
助手: 岗位详情：
标题: Python开发工程师
薪资: 15-30k
公司: 阿里巴巴
技术栈: Python, Django, MySQL, Redis
经验要求: 3-5年
...

用户: 简历建议
助手: 根据该岗位要求，建议在简历中突出以下内容：
1. Python 开发经验 3-5 年
2. Django 框架使用经验
3. 数据库优化经验
...

用户: 投递第1条
助手: 确认投递岗位：Python开发工程师 - 阿里巴巴 - 15-30k
请输入 'yes' 确认投递：
```

## 🏗️ 项目结构

```
boss-mcp/
├── anent/                 # Agent 模式
│   ├── boss_agent.py      # Agent 配置和工具定义
│   └── boss_main.py       # Agent 启动入口
├── boss/                  # 核心业务逻辑
│   ├── service.py         # Boss直聘服务类
│   ├── actions.py         # 页面操作
│   └── cookies.py         # Cookie 管理
├── browser/               # 浏览器管理
│   └── manager.py
├── server/                # MCP 服务器
│   └── tools.py           # MCP 工具定义
├── skills/                # 技能文档
├── cookies/               # Cookie 存储
├── search_results/        # 搜索结果缓存
├── login.py               # 登录脚本
├── mcp-main.py           # MCP 服务入口
├── pyproject.toml        # 项目配置
├── requirements.txt      # 依赖列表
└── README.md
```

## 🔧 配置选项

### MCP 服务器参数

```bash
python mcp-main.py --help

# 参数说明
--port PORT          # 服务端口 (默认: 18061)
--headless          # 无头模式运行
--no-headless        # 显示浏览器窗口 (默认)
```

### Agent 配置

在 `boss_agent.py` 的 `build_agent()` 函数中可以配置：

- `model`: AI 模型名称
- `api_key`: API Key
- `base_url`: API 基础URL

## 📋 支持的城市列表

全国、北京、上海、广州、深圳、杭州、成都、南京、武汉、西安、苏州、长沙

## ⚠️ 注意事项

- 🔐 **登录安全**：首次使用需要扫码登录，后续会自动使用保存的 cookies
- ⏱️ **请求频率**：为避免被限制，搜索间隔建议 10-30 秒，投递间隔 1-2 分钟
- 🔄 **状态管理**：如果登录失效，运行 `python login.py` 重新登录
- 🛡️ **数据安全**：cookies 和个人数据仅本地存储，不上传到任何服务器

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [FastMCP](https://github.com/jlowin/fastmcp) - MCP 服务器框架
- [Playwright](https://playwright.dev/) - 浏览器自动化
- [LangChain](https://www.langchain.com/) - AI 应用框架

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
