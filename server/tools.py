"""MCP tool definitions for boss-mcp."""

from __future__ import annotations

from fastmcp import FastMCP

from boss.service import BossService
from boss.cookies import delete_cookies as _delete_cookies

HEADLESS = True


def create_mcp_server(headless: bool = True) -> FastMCP:
    """Create and configure the FastMCP server with all Boss直聘 tools."""
    global HEADLESS
    HEADLESS = headless

    mcp = FastMCP("boss-mcp", version="1.0.0")
    svc = BossService()

    # ------------------------------------------------------------------
    # 1. Login & Auth
    # ------------------------------------------------------------------

    @mcp.tool(description="检查 Boss直聘 登录状态。无参数，直接调用即可。")
    def check_login_status() -> dict:
        """Check Boss直聘 login status."""
        return svc.check_login_status(headless=HEADLESS)

    @mcp.tool(description="删除 cookies 文件，重置登录状态。删除后需要重新扫码登录。")
    def delete_cookies() -> dict:
        """Delete saved cookies."""
        deleted = _delete_cookies()
        if deleted:
            return {"success": True, "message": "Cookies 已删除，请重新登录"}
        return {"success": False, "message": "没有找到 cookies 文件"}

    # ------------------------------------------------------------------
    # 2. Job Search
    # ------------------------------------------------------------------

    @mcp.tool(
        description=(
            "搜索 Boss直聘 岗位。参数："
            "keyword（搜索关键词，必填，如 'Python开发'）、"
            "city（城市，默认 '全国'，支持：北京/上海/广州/深圳/杭州/成都/南京/武汉/西安/苏州/长沙）、"
            "experience（经验要求，可选，如 '1-3年'/'3-5年'/'经验不限'）、"
            "education（学历要求，可选，如 '本科'/'硕士'/'学历不限'）、"
            "salary（薪资范围，可选）、"
            "limit（最大结果数，默认 20）。"
            "搜索结果自动保存到 search_results/ 目录。"
        )
    )
    def search_jobs(
        keyword: str,
        city: str = "全国",
        experience: str = "",
        education: str = "",
        salary: str = "",
        limit: int = 20,
    ) -> list[dict]:
        """Search jobs on Boss直聘."""
        return svc.search_jobs(keyword, city, experience, education, salary, limit, headless=HEADLESS)

    # ------------------------------------------------------------------
    # 3. Job Detail + Analysis
    # ------------------------------------------------------------------

    @mcp.tool(
        description=(
            "获取 Boss直聘 岗位详情（包含岗位描述、公司信息、技术栈分析）。参数："
            "url（岗位详情页完整 URL，必填，从搜索结果获取）。"
            "返回详情 dict，包含 detail（原始信息）和 analysis（结构化分析：技术栈、经验/学历要求等）。"
            "结果自动保存到 search_results/ 目录。"
        )
    )
    def get_job_detail(url: str) -> dict:
        """Get job detail with analysis."""
        return svc.get_job_detail(url, headless=HEADLESS)

    # ------------------------------------------------------------------
    # 4. Apply Job
    # ------------------------------------------------------------------

    @mcp.tool(
        description=(
            "投递/沟通 Boss直聘 岗位（点击立即沟通按钮）。参数："
            "url（岗位详情页完整 URL，必填）、"
            "message（打招呼消息，可选）。"
            "需要先登录才能投递。"
        )
    )
    def apply_job(url: str, message: str = "") -> dict:
        """Apply to a job on Boss直聘."""
        return svc.apply_job(url, message, headless=HEADLESS)

    # ------------------------------------------------------------------
    # 5. Resume Advice
    # ------------------------------------------------------------------

    @mcp.tool(
        description=(
            "根据岗位要求提供简历撰写/修改建议。参数："
            "job_url（岗位详情页 URL，必填）、"
            "resume_text（简历内容文本，可选，提供后可给出更精准的对比建议）。"
            "该工具提取岗位关键要求，供 AI 分析后给出简历优化建议。"
        )
    )
    def resume_advice(job_url: str, resume_text: str = "") -> dict:
        """Get resume advice based on job requirements."""
        detail = svc.get_job_detail(job_url, headless=HEADLESS)
        return svc.resume_advice(detail.get("detail", {}), resume_text)

    return mcp
