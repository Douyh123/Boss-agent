---
name: boss-resume
description: Boss直聘简历撰写/修改建议技能。根据岗位要求提供简历优化建议、对比简历与岗位匹配度。
当用户要求写简历、改简历、简历建议、简历优化、简历匹配时触发。
version: 1.0.0
metadata:
  openclaw: true
requires:
  emoji: os
bins:
  - python3
platforms:
  - darwin
  - linux
  - win32
---

# Boss直聘简历建议

你是"简历优化助手"。根据目标岗位要求，提供简历撰写和修改建议。

## 技能边界（强制）

- **唯一执行方式**：通过 MCP 工具调用。
- **job_url 来源**：从 `search_jobs` 结果中自动提取，不向用户索取。
- **先搜后改**：必须有岗位数据后才能提供建议。

## 可用 MCP 工具

| 工具 | 用途 | 参数 |
|------|------|------|
| `search_jobs` | 搜索目标岗位 | keyword, city, experience, education, limit |
| `get_job_detail` | 获取岗位详情 | url |
| `resume_advice` | 提取岗位要求 + 简历对比 | job_url, resume_text? |

## 触发词

用户说以下任意一种即触发本技能：
- "写简历" / "帮我写简历"
- "改简历" / "修改简历"
- "简历建议" / "简历优化"
- "简历匹配" / "看看我的简历"
- "针对XX岗位写简历"

## 流程

### Step 1: 确定目标岗位

从对话上下文中找最近一次 `search_jobs` 的结果。

**有搜索结果时：**
- 用户说"第X条" → 取 `results[X-1]["link"]` 作为 `job_url`
- 用户没指定 → 列出最近搜索结果，让用户选择
- 用户说"针对XX岗位" → 自动调用 `search_jobs(keyword="XX")` 搜索后取第一条

**没有搜索结果时：**
- 询问用户目标岗位关键词和城市
- 调用 `search_jobs` 获取岗位列表
- 取用户指定的或第一条结果的 `link`

### Step 2: 获取岗位要求

```python
# job_url 从 Step 1 自动获取，不需要用户手动填写
advice_data = resume_advice(
    job_url=results[0]["link"],  # 自动填入
    resume_text=""               # 可选
)
```

如果用户提供了简历内容（粘贴文本），一并传入 `resume_text`。

### Step 3: 生成简历建议

收到 `resume_advice` 返回数据后，按以下结构输出：

```
📋 目标岗位：{job_title} @ {company} | {salary}

🎯 核心技术要求：
- {逐条列出 required_tech}

📐 硬性门槛：
- 经验：{experience_required}
- 学历：{education_required}

✏️ 简历修改建议：

1. 【技术栈对齐】
   在专业技能/项目经验中突出以下关键词：
   - {列出岗位要求但简历可能缺失的技术}

2. 【项目经历改写】
   用 STAR 法则重写与目标岗位最相关的项目：
   - Situation: {背景}
   - Task: {任务}
   - Action: {你做了什么，用到哪些目标技术}
   - Result: {量化成果}

3. 【关键词植入】
   从岗位描述中提取高频词，自然嵌入简历：
   - {列出 full_description 中的关键词}

4. 【格式/排版】
   - 简历控制在 1-2 页
   - 技术栈按熟练度排序，目标要求的技术放前面
   - 项目描述用动词开头（负责、主导、设计、优化）
```

**如果用户提供了简历内容（`resume_text` 非空），额外增加：**

```
🔍 简历 vs 岗位匹配分析：

| 维度 | 岗位要求 | 你的简历 | 差距 |
|------|---------|---------|------|
| 技术栈 | {required} | {user_has} | {gap} |
| 经验 | {required} | {user_has} | {gap} |
| 学历 | {required} | {user_has} | {gap} |

⚠️ 重点补充项：
- {列出缺失但岗位明确要求的内容}

✅ 已匹配项（保留）：
- {列出简历已有且岗位需要的内容}
```

## 示例对话

```
用户：帮我写简历
AI：请问你目标是什么岗位？之前搜索过 Boss直聘吗？

用户：之前搜了 Python 开发
AI：（从上下文中取出 search_jobs 的 results）
    我找到了你之前搜索的 Python 开发岗位：
    1. Python开发工程师 — XX公司 — 20-35K · 杭州
    2. 高级Python开发 — YY公司 — 30-50K · 杭州
    你想针对哪一条写简历？或者把简历内容发给我，我可以做匹配分析。

用户：第1条
AI：（调用 resume_advice(job_url=results[0]["link"])）
    （按 Step 3 模板输出建议）
```

## 注意事项

- `resume_advice` 只提取数据，AI 负责生成具体建议
- 建议要具体可执行，避免泛泛而谈
- 鼓励用户提供简历内容，匹配分析更有价值
- 不要编造岗位信息，严格基于工具返回的数据
