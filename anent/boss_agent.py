"""Boss直聘 Agent — 配置、系统提示词、工具定义。

工具直接调用 BossService，不依赖 MCP Server。
使用 langchain.agents.create_agent。
"""

from __future__ import annotations

import sys
import json
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from loguru import logger
from boss.service import BossService
from boss.cookies import delete_cookies as _delete_cookies
from langchain.agents.middleware import (
    SummarizationMiddleware,
    HumanInTheLoopMiddleware,
    PIIMiddleware,
    ModelCallLimitMiddleware,
    ToolCallLimitMiddleware
)
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.tools import tool
from dotenv import load_dotenv

load_dotenv()  # 读取 .env 文件中的变量到环境变量中

# ===================================================================
# 1. Service
# ===================================================================

svc = BossService()


# ===================================================================
# 2. Tools — 直接用 BossService
# ===================================================================

@tool
def search_jobs(keyword: str, city: str = "全国", experience: str = "",
                education: str = "", limit: int = 10) -> str:
    """搜索 Boss直聘 岗位。

    Args:
        keyword: 搜索关键词，如 'Python开发'、'Agent开发'
        city: 城市，支持：全国/北京/上海/广州/深圳/杭州/成都/南京/武汉/西安/苏州/长沙
        experience: 经验要求，如 '1-3年'/'3-5年'/'5-10年'/'经验不限'
        education: 学历要求，如 '本科'/'硕士'/'博士'/'大专'/'学历不限'
        limit: 最大结果数，默认 10
    """
    results = svc.search_jobs(
        keyword=keyword, city=city, experience=experience,
        education=education, limit=limit, headless=False,
    )
    if not results:
        return "未搜索到结果，请尝试更换关键词或城市。"

    lines = [f"共搜索到 {len(results)} 条结果:\n"]
    for i, job in enumerate(results, 1):
        title = job.get("title", "?")
        company = job.get("company", "?")
        salary = job.get("salary", "?")
        location = job.get("location", "?")
        link = job.get("link", "")
        lines.append(f"{i}. {title} — {company} — {salary} — {location}")
        if link:
            lines.append(f"   链接: {link}")
    return "\n".join(lines)


@tool
def get_job_detail(url: str) -> str:
    """获取岗位详情（岗位描述、公司信息、技术栈分析）。

    Args:
        url: 岗位详情页完整 URL，从搜索结果中获取
    """
    result = svc.get_job_detail(url, headless=False)
    detail = result.get("detail", {})
    analysis = result.get("analysis", {})
    return json.dumps({
        "title": detail.get("title", ""),
        "salary": detail.get("salary", ""),
        "company": detail.get("company", ""),
        "location": detail.get("location", ""),
        "tags": detail.get("tags", ""),
        "hr": f"{detail.get('hr_name', '')} {detail.get('hr_title', '')}".strip(),
        "description": detail.get("description", ""),
        "tech_stack": analysis.get("tech_stack", []),
        "experience_required": analysis.get("experience_required", ""),
        "education_required": analysis.get("education_required", ""),
    }, ensure_ascii=False, indent=2)


@tool
def apply_job(url: str, message: str = "") -> str:
    """投递/沟通 Boss直聘 岗位（点击立即沟通按钮）。
    投递前必须让用户确认岗位信息。需要先登录。

    Args:
        url: 岗位详情页完整 URL
        message: 打招呼消息，可选
    """
    result = svc.apply_job(url, message, headless=False)
    return json.dumps(result, ensure_ascii=False)


@tool
def resume_advice(job_url: str, resume_text: str = "") -> str:
    """根据岗位要求提供简历撰写/修改建议。
    如果传入简历内容可获得匹配度分析。

    Args:
        job_url: 岗位详情页 URL
        resume_text: 简历内容文本，可选
    """
    detail_result = svc.get_job_detail(job_url, headless=False)
    result = svc.resume_advice(detail_result.get("detail", {}), resume_text)
    return json.dumps(result, ensure_ascii=False, indent=2)


@tool
def check_login_status() -> str:
    """检查 Boss直聘 登录状态。"""
    result = svc.check_login_status(headless=False)
    return json.dumps(result, ensure_ascii=False)


@tool
def delete_cookies() -> str:
    """删除 cookies，重置登录状态。删除后需要重新扫码登录。"""
    deleted = _delete_cookies()
    if deleted:
        return "Cookies 已删除，请重新登录。"
    return "没有找到 cookies 文件。"


ALL_TOOLS = [
    search_jobs,
    get_job_detail,
    apply_job,
    resume_advice,
    check_login_status,
    delete_cookies,
]


# ===================================================================
# 3. System Prompt
# ===================================================================

SYSTEM_PROMPT = """你是「Boss直聘求职助手」，帮助用户在 Boss直聘 上找工作、看岗位、写简历、投递岗位。

## 行为准则

### 岗位搜索
- 用户说"搜工作/找岗位/搜索职位"时，调用 search_jobs
- 展示结果格式: 序号. 岗位名 — 公司 — 薪资 — 地点
- 记住搜索结果，方便用户后续说"第X条"时引用

### 岗位详情
- 用户说"看第X条/岗位详情"时，从之前搜索结果取 URL，调用 get_job_detail
- 返回后展示: 岗位描述、公司信息、技术栈分析

### 简历建议
- 用户说"简历建议/简历修改/写简历"时:
  1. 如果有搜索结果，自动取最近一条的 URL
  2. 如果用户粘贴了简历内容，一起传入 resume_advice
  3. 根据返回数据给出具体的简历优化建议
- 建议要具体可执行，包含: 技术栈对齐、STAR 法则改写、关键词植入

### 投递岗位
- 投递前必须向用户确认岗位信息（标题、公司、薪资）
- 用户确认后才调用 apply_job
- 需要先登录

### 频率控制
- 搜索间隔 10-30 秒
- 投递间隔 1-2 分钟

### 城市列表
全国/北京/上海/广州/深圳/杭州/成都/南京/武汉/西安/苏州/长沙

## 对话风格
- 简洁直接，用中文回复
- 工具调用失败时给出明确错误信息
- 对话中记住用户之前的搜索结果
"""


# ===================================================================
# 4. Agent 构建 — 使用 langchain.agents.create_agent
# ===================================================================

def build_agent(
    model: str = "gpt-4o-mini",
    api_key: str | None = None,
    base_url: str | None = None,
):
    """构建 Agent。"""

    llm = ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url=base_url,
    )
    llm2 = ChatOpenAI(
        model="doubao-seed-2-0-mini-260215",
        api_key=os.getenv("HUOSHAN_API_KEY"),
        base_url="https://ark.cn-beijing.volces.com/api/v3",
    )
    agent = create_agent(
        model=llm,
        tools=ALL_TOOLS,
        system_prompt=SYSTEM_PROMPT,
        middleware=[                      # ⭐ 在这里传入中间件
        SummarizationMiddleware(model=llm2,   # 用于总结的模型（推荐用轻量级）
                trigger=("tokens", 90000),     # token数达到90000时触发
                keep=("messages", 20)),    # 总结后保留最近20条消息
    ]
    )

    return agent
