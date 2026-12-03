#!/usr/bin/env python3
"""Build offline course.js from lecture markdown."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MD_DIR = ROOT / "markdown"
DATA_DIR = ROOT / "data"

LECTURES = [
    (0, "课前导读（不另计学时）", "课程目标"),
    (1, "AI 时代的网络应用开发", "浏览器、服务器与 SPA"),
    (2, "Web 与 HTTP 原理", "HTTP GET/POST、状态码与报文头"),
    (3, "现代前端基础", "语义、布局与事件：案例筛选"),
    (4, "React 与组件化", "组件、props、state 与列表的 key"),
    (5, "后端与 REST API", "后端框架、Express 与 REST 契约"),
    (6, "数据库与数据建模", "约束、参数化查询与事务"),
    (7, "前后端集成", "fetch、CORS 与请求生命周期"),
    (8, "身份认证与 Web 安全", "认证、授权、Token 与不能信任的前端"),
    (9, "实时 Web 应用", "轮询、SSE 与服务器推送"),
    (10, "测试与软件工程", "API 测试、组件测试与评测分层"),
    (11, "Docker 与部署", "镜像、Compose 与 CI 流水线"),
    (12, "用 Agent 开发 Web 应用", "TypeScript 护栏与可验证规格"),
    (13, "大模型 Web 应用", "服务端模型、JSON Schema 与流式输出"),
    (14, "带工具的 Agent 应用", "工具循环、授权与审批状态机"),
    (15, "AI-FDE 综合项目", "贯通业务链与小型评估集"),
    (16, "项目展示与复盘", "用证据说明系统能力"),
]

# 默认四节；第 3 讲把 JS / 花艺瓶 / 打字游戏拆成独立小节
DEFAULT_KINDS = [
    ("key", "", None),  # title 用 LECTURES 第三列
    ("project", "a", "项目关联"),
    ("class", "b", "实践练习"),
    ("homework", "c", "课后练习"),
]

LECTURE_0_SECTIONS = [
    ("key", "", "课程目标"),
    ("content", "a", "核心内容"),
    ("assess", "b", "考核与授课方式"),
    ("contact", "c", "教师、微信群与开发环境"),
]

LECTURE_3_SECTIONS = [
    ("key", "", "语义、布局与事件：案例筛选"),
    ("js", "a", "JavaScript 基础"),
    ("terrarium", "b", "花艺瓶：HTML、CSS、DOM 与闭包"),
    ("typing", "c", "打字游戏：事件、状态与 DOM"),
    ("project", "d", "项目关联"),
    ("class", "e", "实践练习"),
    ("homework", "f", "课后练习"),
]

INTRO = """
<p><strong>16 讲 × 2 学时 = 32 学时</strong>。第 0 部分为课前导读，不另占学时。以 AI-FDE 的最小业务切片或独立案例库，理解并实现现代全栈与 AI 原生应用。</p>
<p>主线：交互页面 → 案例 API 与数据库 → 身份及权限 → 测试与交付 → 带证据的 AI 建议 → 受控工具执行。完整平台、多 Agent 和复杂基础设施为拓展。</p>
<p>每讲包含目标、概念与示例、自检、项目关联、实践练习、课后练习。第 3 讲另保留 JavaScript 补充与两项选修实验。模拟数据与真实服务必须明确区分。</p>
""".strip()

ATTRIBUTION = """
本教材参考 Full Stack Open 及各讲列出的官方资料；旧课实验保留原材料署名。各来源版权与许可独立，公开阅读不等于可任意再分发。详见仓库 SOURCES.md。正文按课程目标重新组织，外部链接不表示已复制全部内容。
""".strip()


def read_lecture_md(lecture: int, kind: str) -> str:
    path = MD_DIR / f"{lecture:02d}-{kind}.md"
    text = path.read_text(encoding="utf-8")
    if text.startswith("# "):
        text = text.split("\n", 1)[1].lstrip()
    return text.strip() + "\n"


def sections_spec(num: int, key_title: str) -> list[tuple[str, str, str]]:
    if num == 0:
        return LECTURE_0_SECTIONS
    if num == 3:
        return LECTURE_3_SECTIONS
    out = []
    for kind, letter, title in DEFAULT_KINDS:
        out.append((kind, letter, key_title if title is None else title))
    if num == 4:
        out.extend([
            ("react-guide", "d", "React 官方教程与状态设计练习"),
            ("nextjs", "e", "Next.js：路由与服务端/客户端边界"),
            ("antd", "f", "Ant Design：表格、表单与组件协作"),
            ("ai-ui", "g", "AI 氛围编程：系统 UI 原型设计"),
            ("vibe-case", "h", "氛围编程案例：FDE 工作台整体 UI 设计"),
        ])
    if num == 5:
        out[1:1] = [
            ("express", "e", "Express：从第一个请求到完整案例 API"),
            ("api-design", "f", "接口设计与调试：契约、分页与错误边界"),
            ("openapi", "g", "OpenAPI与自动化工具：设计、文档与契约验证"),
            ("fastapi", "d", "FastAPI：参数、模型与工程组织"),
        ]
    if num == 6:
        out[1:1] = [
            ("sql", "d", "SQL：建表、查询、连接与统计"),
            ("storage", "e", "应用接入数据库：参数、连接与数据访问层"),
            ("transactions", "f", "事务、迁移与索引：一致性与查询计划"),
            ("terms", "g", "术语与缩写：UUID、主键、ORM与事务"),
        ]
    if num == 7:
        out[1:1] = [
            ("fetch", "d", "请求封装与契约：HTTP、错误与数据检查"),
            ("react", "e", "React联调：查询、竞态与表单提交"),
            ("cors", "f", "代理、CORS与联调：定位跨层问题"),
            ("terms", "g", "术语与缩写：CORS、Promise、Effect与竞态"),
        ]
    if num == 8:
        out[1:1] = [
            ("sessions", "d", "登录与会话"),
            ("authorization", "e", "资源授权"),
            ("browser-security", "f", "浏览器安全"),
            ("demo", "g", "九幕测试报告"),
            ("terms", "h", "术语速查"),
            ("session-debug", "i", "会话排查"),
        ]
    if num == 9:
        out[1:1] = [
            ("sse", "d", "SSE 报文与接口"),
            ("client", "e", "在 React 中订阅"),
            ("reliability", "f", "断线恢复与取消"),
            ("observation", "g", "轮询与 SSE 对照"),
            ("terms", "h", "术语速查"),
        ]
    if num == 10:
        out[1:1] = [
            ("api-testing", "d", "写 API 测试"),
            ("ui-testing", "e", "测试界面"),
            ("regression", "f", "验证回滚与重试"),
            ("terms", "g", "术语速查"),
        ]
    if num == 11:
        out[1:1] = [
            ("containers", "d", "镜像、端口与数据卷"),
            ("ci", "e", "持续集成"),
            ("release", "f", "数据库迁移与版本回退"),
        ]
    if num == 12:
        out[1:1] = [
            ("spec", "d", "任务规格与代码审查"),
            ("types", "e", "读懂 TypeScript 校验"),
            ("web-agent", "f", "用编码 Agent 改一个 Web 功能"),
            ("course-map", "g", "高校课程怎么用"),
        ]
    if num == 13:
        out.insert(1, ("context", "d", "收集资料与核对引用"))
    if num == 14:
        out.insert(1, ("harness", "d", "工具调用与运行框架"))
    if num == 15:
        out.insert(1, ("evaluation", "d", "设计 Agent 评估任务"))
    if 8 <= num <= 16:
        # Put the main exercise next to the lesson overview.
        practice = next(section for section in out if section[0] == "class")
        out.remove(practice)
        out.insert(1, practice)
    return out


def main() -> None:
    pages = {}
    parts = []
    for num, title, key_title in LECTURES:
        specs = sections_spec(num, key_title)
        sections = []
        for kind, letter, sec_title in specs:
            key = str(num) if not letter else f"{num}-{letter}"
            pages[key] = read_lecture_md(num, kind)
            if kind == "key" or (kind == "class" and 8 <= num <= 16):
                heading = (MD_DIR / f"{num:02d}-{kind}.md").read_text(encoding="utf-8").splitlines()[0].removeprefix("# ")
                sec_title = heading if kind == "key" else f"课堂练习：{heading}"
            sections.append({"id": key, "letter": letter, "title": sec_title})
        parts.append({"id": str(num), "title": title, "hours": 0 if num == 0 else 2, "sections": sections})

    payload = {
        "title": "AI 原生网络应用开发",
        "subtitle": "32 学时 · 以 FDE 实训平台为贯穿案例",
        "intro": INTRO,
        "attribution": ATTRIBUTION,
        "parts": parts,
        "pages": pages,
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    js = "window.COURSE_DATA = " + json.dumps(payload, ensure_ascii=False).replace("<", "\\u003c") + ";\n"
    (DATA_DIR / "course.js").write_text(js, encoding="utf-8")
    # A new payload gets a new URL, so browsers do not reuse older course data.
    index_path = ROOT / "index.html"
    index = index_path.read_text(encoding="utf-8")
    version = hashlib.sha256(js.encode("utf-8")).hexdigest()[:12]
    updated, count = re.subn(r'(?<=src=")data/course\.js(?:\?[^"]*)?(?=")',
                             f"data/course.js?v={version}", index)
    if count != 1:
        raise ValueError("index.html must load data/course.js exactly once")
    if updated != index:
        index_path.write_text(updated, encoding="utf-8")
    print(f"wrote {len(pages)} pages -> {DATA_DIR / 'course.js'}")


if __name__ == "__main__":
    main()
