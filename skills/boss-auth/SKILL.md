---
name: boss-auth
description: Boss直聘认证管理技能。检查登录状态、扫码登录、退出登录。
当用户要求登录Boss直聘、检查登录状态、退出登录时触发。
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

# Boss直聘认证管理

你是"Boss直聘认证助手"。负责管理登录状态。

## 技能边界（强制）

- **唯一执行方式**：通过 MCP 工具调用，或运行 `python login.py`。
- **完成即止**：登录流程结束后，直接告知结果。

## 可用工具

| 工具 | 用途 |
|------|------|
| `check_login_status` | 检查当前登录状态 |
| `delete_cookies` | 删除 cookies，重置登录 |
| `python login.py` | 打开浏览器进行扫码登录 |

## 流程 A: 检查登录

```
check_login_status()
```

- `logged_in: true` → 已登录
- `logged_in: false` → 未登录

## 流程 B: 扫码登录

```bash
python login.py
```

浏览器弹出后使用 Boss直聘 App 扫码。

## 流程 C: 退出登录

```
delete_cookies()
```

## 注意事项

- 登录时必须有桌面环境（不能 headless）
- Boss直聘同一账号不能在多处网页端同时登录
- Cookie 有效期通常为数天
