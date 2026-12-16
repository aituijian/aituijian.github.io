#!/usr/bin/env python3
"""生成 /guides/ 接入排错中心下的 18 个静态页面（总览 + 17 篇实操教程）。

用法: python3 scripts/build_guides.py

只讲可验证的操作：填哪个字段、怎么用一条命令确认、报错先查什么。
"""
import datetime
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://aituijian.github.io"
TODAY = datetime.datetime.now(datetime.timezone.utc).date().isoformat()

BAIDU_TONGJI = """<script>
var _hmt = _hmt || [];
(function() {
  var hm = document.createElement("script");
  hm.src = "https://hm.baidu.com/hm.js?9f8f0ae7252eb5810e75bc1a3bed33d7";
  var s = document.getElementsByTagName("script")[0];
  s.parentNode.insertBefore(hm, s);
})();
</script>"""

HEADER = """<header class="site-header">
  <div class="container">
    <a class="brand" href="/">
      <svg viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="#eef1ec"/><path d="M16 40 L28 22 L36 34 L48 18" stroke="#2f6b3a" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="48" cy="18" r="4" fill="#2f6b3a"/></svg>
      中转站科普
    </a>
    <nav class="main-nav">
      <a href="/#what-is">科普</a>
      <a href="/guides/">接入指南</a>
      <a href="/stations/">中转站推荐榜</a>
      <a href="/#faq">常见问题</a>
    </nav>
  </div>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="container">
    <span>&copy; 2026 中转站科普 · 内容仅供参考，不构成任何担保或推荐</span>
    <span><a href="/guides/">接入与排错指南</a> · <a href="/stations/">中转站推荐榜</a></span>
  </div>
</footer>"""


def page(slug, title, description, h1, lead, sections, faq, related, updated=TODAY):
    canonical = f"{SITE_URL}{slug}"
    toc = "".join(
        f'<li><a href="#{sid}">{html.escape(heading)}</a></li>' for sid, heading, _ in sections
    )
    body = []
    for sid, heading, blocks in sections:
        body.append(f'      <section id="{sid}">\n        <h2>{html.escape(heading)}</h2>')
        body.append(blocks)
        body.append("      </section>")
    faq_html = "".join(
        f'        <details class="faq-item"><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>'
        for q, a in faq
    )
    related_html = "".join(
        f'<a class="btn btn-outline" href="{href}">{html.escape(label)}</a>' for href, label in related
    )
    is_hub = slug == "/guides/"
    breadcrumb_items = (
        [
            {"@type": "ListItem", "position": 1, "name": "中转站科普", "item": f"{SITE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "接入与排错指南", "item": canonical},
        ]
        if is_hub
        else [
            {"@type": "ListItem", "position": 1, "name": "中转站科普", "item": f"{SITE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": "接入与排错指南", "item": f"{SITE_URL}/guides/"},
            {"@type": "ListItem", "position": 3, "name": h1, "item": canonical},
        ]
    )
    graph = [
        {
            "@type": "Article",
            "headline": h1,
            "description": description,
            "inLanguage": "zh-CN",
            "dateModified": updated,
            "mainEntityOfPage": canonical,
        },
        {"@type": "BreadcrumbList", "itemListElement": breadcrumb_items},
    ]
    if faq:
        graph.append(
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in faq
                ],
            }
        )
    structured = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta http-equiv="content-language" content="zh-CN">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="zh-CN" href="{canonical}">
<link rel="alternate" hreflang="x-default" href="{canonical}">
<meta name="robots" content="index,follow">
<meta property="og:type" content="article">
<meta property="og:site_name" content="中转站科普">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
<script type="application/ld+json">{structured}</script>
{BAIDU_TONGJI}
</head>
<body>
{HEADER}

<main>
  <div class="hero">
    <div class="container">
      <p class="updated">接入与排错指南 · 更新于 {updated}</p>
      <h1>{html.escape(h1)}</h1>
      <p>{lead}</p>
    </div>
  </div>

  <div class="container">
    <nav class="toc" aria-label="页面目录">
      <h2>目录</h2>
      <ol>{toc}</ol>
    </nav>

    <article>
{chr(10).join(body)}

      <section id="faq">
        <h2>常见问题</h2>
{faq_html}
      </section>

      <section id="next">
        <h2>接下来看什么</h2>
        <div class="cta-row">{related_html}</div>
      </section>
    </article>
  </div>
</main>

{FOOTER}
</body>
</html>
"""


CLIENT_GUIDES = [
    ("/guides/claude-code/", "编程 CLI", "Claude Code 接中转站", "ANTHROPIC_BASE_URL 环境变量写法与原生协议排查。"),
    ("/guides/codex/", "编程 CLI", "Codex CLI 接入配置", "OpenAI 兼容接口、Responses API 与模型 ID 核对。"),
    ("/guides/cursor/", "AI 编辑器", "Cursor 接中转站", "Override OpenAI Base URL、自定义模型名与常见限制。"),
    ("/guides/cline/", "VS Code 插件", "Cline / Roo Code 接入", "OpenAI Compatible 配置、上下文缓存与工具调用检查。"),
    ("/guides/opencode/", "开源终端 Agent", "OpenCode 接入配置", "opencode.json 自定义 Provider、多模型路由与验证。"),
    ("/guides/cherry-studio/", "桌面客户端", "Cherry Studio 接中转站", "服务商添加、模型自动拉取与连通性测试步骤。"),
    ("/guides/chatbox/", "桌面客户端", "Chatbox 自定义 API", "添加自定义提供方、兼容路径与多模型切换。"),
    ("/guides/immersive-translate/", "浏览器插件", "沉浸式翻译接中转站", "自定义 OpenAI 接口、每秒并发控制与省钱模型选择。"),
]

TROUBLESHOOT_GUIDES = [
    ("/guides/base-url/", "基础规范", "Base URL 到底怎么填", "加不加 /v1、结尾斜杠与 Anthropic/OpenAI 路径差异。"),
    ("/guides/errors/", "报错总表", "401 / 404 / 429 排查总表", "按 HTTP 状态码三步定位是站点问题还是客户端问题。"),
    ("/guides/error-401/", "报错专解", "401 Unauthorized 排查", "Bearer 与 x-api-key 混淆、分组禁用、余额耗尽等 6 类原因。"),
    ("/guides/error-429/", "报错专解", "429 限流与额度报错", "RPM/TPM 并发超限、上游号池排队与客户端退避重试设置。"),
    ("/guides/error-529/", "报错专解", "502 / 504 / 529 超时过载", "网关超时、上游过载与流式断流的应急和备用线路方案。"),
    ("/guides/context-length/", "参数排错", "context_length_exceeded", "上下文超限原因、max_tokens 越界与长会话压缩技巧。"),
    ("/guides/responses-api/", "协议差异", "Responses API vs Chat", "新旧 OpenAI 接口差异、400/404 兼容报错与切换方式。"),
    ("/guides/verify-model/", "防坑核验", "检测中转站是否降智/套壳", "5 个可复现的实测方法：工具调用、长上下文、缓存与账单。"),
    ("/guides/key-safety/", "安全管理", "密钥与额度管理规范", "按项目发 Key、限额、日志脱敏、泄露急救与定期轮换。"),
]


def render_card_grid(items):
    return '<div class="guide-grid">' + "".join(
        f'<a class="guide-card" href="{href}"><span class="guide-tag">{html.escape(tag)}</span>'
        f'<h3>{html.escape(title)}</h3><p>{html.escape(desc)}</p></a>'
        for href, tag, title, desc in items
    ) + "</div>"


def hub():
    sections = [
        ("three-things", "接一个中转站，只需要三样东西", """
        <p>不管是 Claude Code、Cursor、Cline、Cherry Studio 还是自己写的脚本，接入中转站都围绕三样东西：</p>
        <ol>
          <li><strong>Base URL</strong>：站点提供的接口地址，OpenAI 兼容通常形如 <code>https://站点域名/v1</code>，Anthropic 原生通常不带 <code>/v1</code>。</li>
          <li><strong>API Key</strong>：在站点后台生成的令牌，注意看它是否绑定了分组、可用模型范围与额度上限。</li>
          <li><strong>模型 ID</strong>：站点目录里写的完整名字。名字必须与站点后台一致，自己猜最容易卡在 404。</li>
        </ol>
        <p>拿到三样信息后，<strong>先用一条 curl 验证连通，再填进客户端</strong>，出问题就能一眼分清是站点故障还是客户端填错。</p>"""),
        ("verify", "先用一条命令确认能通", """
        <p>OpenAI 兼容接口：</p>
        <pre><code>curl https://你的站点/v1/chat/completions \\
  -H "Authorization: Bearer 你的Key" \\
  -H "Content-Type: application/json" \\
  -d '{"model":"站点文档里的模型ID","messages":[{"role":"user","content":"ping"}]}'</code></pre>
        <p>Anthropic 原生接口：</p>
        <pre><code>curl https://你的站点/v1/messages \\
  -H "x-api-key: 你的Key" \\
  -H "anthropic-version: 2023-06-01" \\
  -H "Content-Type: application/json" \\
  -d '{"model":"站点文档里的Claude模型ID","max_tokens":64,"messages":[{"role":"user","content":"ping"}]}'</code></pre>
        <p>返回 HTTP 200 且有正常回复，说明地址、密钥、模型 ID 都对。</p>"""),
        ("clients", "一、按客户端与编程工具查接入教程（8 篇）", render_card_grid(CLIENT_GUIDES)),
        ("errors-list", "二、按报错状态码与防坑核验排查（9 篇）", render_card_grid(TROUBLESHOOT_GUIDES)),
    ]
    faq = [
        ("为什么同样的站点，别人能用我不能用？", "先确认三件事：你的 Key 是否绑定了可用分组、模型 ID 是否和你填的完全一致、本地网络或代理是否拦截了该域名。客户端版本过旧也可能导致请求字段不兼容。"),
        ("中转站的 Base URL 需要结尾加斜杠吗？", "不需要。大多数客户端会自己拼接路径，结尾多一个斜杠容易变成双斜杠导致 404，严格按站点文档示例填写即可。"),
    ]
    return page(
        "/guides/",
        "AI 中转站接入与排错指南｜17 篇工具配置与报错手册",
        "把 AI API 中转站接入 Claude Code、Codex、Cursor、Cline、OpenCode、Cherry Studio、Chatbox 与沉浸式翻译，附 401/404/429/529 报错排查和防降智核验方法。",
        "AI 中转站接入与排错指南",
        "整理 8 类热门客户端的实操配置与 9 篇高频报错排查手册。每一篇都只写可复制验证的字段、命令和排查顺序。",
        sections,
        faq,
        [("/guides/base-url/", "Base URL 怎么填"), ("/guides/errors/", "报错排查总表"), ("/guides/verify-model/", "检测是否降智"), ("/stations/", "中转站推荐榜")],
    )


def base_url_page():
    sections = [
        ("why", "Base URL 不是“站点首页”，而是接口根路径", """
        <p>把站点首页直接填进客户端是最常见的 404 来源。客户端会在 Base URL 后面自动拼路径：OpenAI 兼容客户端拼 <code>/chat/completions</code> 或 <code>/responses</code>，Anthropic 原生客户端拼 <code>/v1/messages</code>。</p>
        <p>因此 Base URL 应该填到“客户端自动拼接的前一段”为止，结尾不加斜杠。</p>"""),
        ("table", "常见客户端 Base URL 填写对照", """
        <table>
          <thead><tr><th>客户端 / SDK</th><th>配置项位置</th><th>典型写法</th></tr></thead>
          <tbody>
            <tr><td>Cherry Studio / Chatbox</td><td>设置 → 模型服务 → API 地址</td><td><code>https://站点域名/v1</code></td></tr>
            <tr><td>Cursor / Cline / Roo Code</td><td>OpenAI Compatible Base URL</td><td><code>https://站点域名/v1</code></td></tr>
            <tr><td>沉浸式翻译</td><td>自定义 OpenAI API 接口地址</td><td><code>https://站点域名/v1/chat/completions</code></td></tr>
            <tr><td>OpenAI SDK（Python / Node）</td><td><code>base_url</code> 参数</td><td><code>https://站点域名/v1</code></td></tr>
            <tr><td>Anthropic SDK / Claude Code</td><td><code>ANTHROPIC_BASE_URL</code></td><td><code>https://站点域名</code>（不带 <code>/v1</code>）</td></tr>
          </tbody>
        </table>
        <p>特别注意最后两行：沉浸式翻译部分版本要求填完整 endpoint，而 Anthropic SDK 与 Claude Code 会自己补 <code>/v1</code>，多写一次就变成 <code>/v1/v1/messages</code>。</p>"""),
        ("sync", "同一站点的不同协议入口可能不同", """
        <p>部分站点把 OpenAI 兼容放在 <code>https://api.example.com/v1</code>，把 Anthropic 原生或 Gemini 原生放在 <code>/anthropic</code>、<code>/claude</code> 或独立子域名。不要按旧习惯猜测，以站点文档里的 curl 示例为准。</p>"""),
        ("check", "三步确认路径填对了", """
        <ol>
          <li>用 curl 请求 <code>GET BaseURL/models</code>（带 Authorization 头），若返回模型 JSON 说明根路径存在。</li>
          <li>用最小请求体 POST 一次，看返回 200、401 还是 404（只要返回 401 就说明路径本身对了，只是密钥问题）。</li>
          <li>curl 成功但客户端失败，检查客户端是否额外勾选了“自动补全 /v1”或使用了旧缓存配置。</li>
        </ol>"""),
    ]
    faq = [
        ("填了 /v1 还是 404，怎么办？", "去掉 /v1 再试一次，或者确认客户端是否在日志里拼出了 /v1/v1。如果两种写法都是 404，检查模型 ID 是否拼错。"),
        ("站点给了 /v1/chat/completions 完整地址，客户端该怎么填？", "除非客户端明确标注填“完整请求 URL”（如沉浸式翻译自定义接口），否则一律截断到 /v1 填入 Base URL。"),
    ]
    return page(
        "/guides/base-url/",
        "中转站 Base URL 怎么填：/v1 加不加与客户端对照",
        "Base URL 填错是 404 的首要原因。对照表梳理 OpenAI 兼容、Anthropic 原生与常见客户端（Cursor/Claude Code/Cherry Studio/沉浸式翻译）的准确写法。",
        "中转站 Base URL 怎么填",
        "客户端会在你填的地址后面自动拼路径。多一段或少一段都会 404，对照下表一次填准。",
        sections, faq,
        [("/guides/errors/", "报错排查总表"), ("/guides/claude-code/", "Claude Code 接入"), ("/guides/cursor/", "Cursor 接入")],
    )


def errors_page():
    rows = [
        ("401", "密钥无效、格式不对、分组被停用或余额用尽", "用 curl 核对 Bearer / x-api-key 请求头与后台余额", '<a href="/guides/error-401/">看 401 详细排查 →</a>'),
        ("403", "密钥分组不含该模型，或触发 IP / UA 拦截", "核对后台令牌绑定的分组权限与客户端限制", "切换到有该模型权限的分组或新 Key"),
        ("404", "Base URL 多/少 /v1，或模型 ID 不在目录内", "对照站点模型列表逐字核对路径与模型名", '<a href="/guides/base-url/">看 Base URL 对照 →</a>'),
        ("400", "参数不兼容、上下文超限或接口协议选错", "最小请求体二分排除；检查 Responses vs Chat", '<a href="/guides/context-length/">上下文超限</a> / <a href="/guides/responses-api/">接口协议</a>'),
        ("429", "RPM/TPM 并发超限、余额不足或上游号池排队", "查看返回头 Retry-After 并把并发降到 1 复测", '<a href="/guides/error-429/">看 429 详细方案 →</a>'),
        ("502 / 504 / 529", "网关超时、上游模型过载或线路波动", "换模型或换时段复测，保存 Request ID", '<a href="/guides/error-529/">看 502/529 应对 →</a>'),
    ]
    table = "<table><thead><tr><th>状态码</th><th>常见原因</th><th>验证动作</th><th>深入排查</th></tr></thead><tbody>" + "".join(
        f"<tr><td><code>{code}</code></td><td>{cause}</td><td>{verify}</td><td>{fix}</td></tr>"
        for code, cause, verify, fix in rows
    ) + "</tbody></table>"
    sections = [
        ("order", "三步缩小排查范围", """
        <ol>
          <li><strong>先测 curl 能不能通</strong>：curl 返回 200 说明站点正常，问题在客户端配置。</li>
          <li><strong>换一个最常见模型复测</strong>：如果只有某个旗舰模型报错，说明是单条渠道或分组权限问题。</li>
          <li><strong>保留 Request ID 与完整 JSON 错误体</strong>：去掉 Key 后再发给客服，能最快定位日志。</li>
        </ol>"""),
        ("codes", "按 HTTP 状态码快速对照", table),
        ("tips", "排查时避免二次踩坑", """
        <ul>
          <li>不要把带 <code>Authorization: Bearer sk-...</code> 的完整 curl 日志贴到公开群或 Issue 里。</li>
          <li>报错时客户端自动高频重试可能触发风控或重复扣费，排查前先关掉自动重试。</li>
          <li>先用最小额度把日常工作流跑通，再决定是否加值。</li>
        </ul>"""),
    ]
    faq = [
        ("401 和 403 有什么区别？", "401 表示身份验证失败（Key 本身无效、格式错或被禁用）；403 表示认出了你的 Key，但当前分组没有调用该模型或该客户端的权限。"),
        ("网页后台能打开，为什么 API 请求一直超时？", "面板和 API 网关常部署在不同节点或不同域名。用 curl -v 直接测试 API 域名，确认是否被本地代理或 DNS 污染。"),
    ]
    return page(
        "/guides/errors/",
        "中转站报错排查表：401/403/404/429/529 快速定位",
        "按 HTTP 状态码定位 AI API 中转站报错：401 查密钥与鉴权，404 查 Base URL 与模型 ID，429 查限流余额，502/529 查上游超时过载。",
        "中转站常见报错排查总表",
        "客户端提示往往只有一句“请求失败”。先看底层 HTTP 状态码，按这张表三步定位原因。",
        sections, faq,
        [("/guides/error-401/", "401 详细排查"), ("/guides/error-429/", "429 限流解决"), ("/guides/error-529/", "502/529 超时处理")],
    )


def claude_code_page():
    sections = [
        ("why", "Claude Code 走 Anthropic 原生协议", """
        <p>Claude Code 调用的是 <code>/v1/messages</code> 原生接口，并且强依赖流式输出、Tool Use 与 Prompt Caching。<strong>仅支持 OpenAI 兼容转发的中转站无法直接运行 Claude Code</strong>。</p>
        <p>选站时先确认后台明确提供 Anthropic 原生分组或标注支持 Claude Code。</p>"""),
        ("env", "环境变量配置（macOS / Linux / Windows）", """
        <pre><code>export ANTHROPIC_BASE_URL="https://你的站点"
export ANTHROPIC_AUTH_TOKEN="你的Key"
export ANTHROPIC_MODEL="站点目录里的Claude模型ID"</code></pre>
        <p>也可以写入 <code>~/.claude/settings.json</code> 的 <code>env</code> 字段，避免每次开新终端重复输入：</p>
        <pre><code>{
  "env": {
    "ANTHROPIC_BASE_URL": "https://你的站点",
    "ANTHROPIC_AUTH_TOKEN": "你的Key"
  }
}</code></pre>
        <ul>
          <li><code>ANTHROPIC_BASE_URL</code> 只填到域名（或站点指定的子路径），<strong>不要加 <code>/v1</code></strong>。</li>
          <li>部分站点要求使用 <code>ANTHROPIC_API_KEY</code>，注意不要同时设置两个冲突变量。</li>
        </ul>"""),
        ("verify", "三步验收是否真正可用", """
        <ol>
          <li>先用 curl 调 <code>/v1/messages</code>，拿到 200 再开 Claude Code。</li>
          <li>启动后让它读取当前目录的 <code>README</code>，确认文件工具调用和流式输出正常。</li>
          <li>连续对话 3 轮后到中转站后台查账单明细，确认 <code>cache_read_input_tokens</code> 有命中记录——没有缓存命中，长会话费用会成倍放大。</li>
        </ol>"""),
    ]
    faq = [
        ("Claude Code 报 404 /v1/messages 怎么办？", "检查 ANTHROPIC_BASE_URL 是否多写了 /v1，导致拼出 /v1/v1/messages；若去掉后仍 404，说明站点未开放 Anthropic 原生接口。"),
        ("为什么 Claude Code 能聊天但不会改文件？", "说明中转站渠道未完整透传 Tool Use 字段，或后端把请求转译成了不兼容的模型。建议换标注“Claude Code 原生透传”的分组。"),
    ]
    return page(
        "/guides/claude-code/",
        "Claude Code 接中转站教程：环境变量与 404 排查",
        "Claude Code 通过 ANTHROPIC_BASE_URL 与 ANTHROPIC_AUTH_TOKEN 接入中转站：settings.json 写法、避免多写 /v1、以及工具调用与缓存命中验收步骤。",
        "Claude Code 接中转站怎么配",
        "配好两个环境变量即可接入，但必须避开协议不匹配与缓存未命中两个大坑。",
        sections, faq,
        [("/guides/base-url/", "Base URL 规范"), ("/guides/verify-model/", "检测是否降智"), ("/guides/codex/", "Codex CLI 接入")],
    )


def codex_page():
    sections = [
        ("what", "Codex CLI 使用 OpenAI 兼容与 Responses 接口", """
        <p>Codex CLI 与兼容编程客户端默认优先走 OpenAI Responses API（<code>/v1/responses</code>），部分老配置走 <code>/v1/chat/completions</code>。接中转站前先确认目标分组支持哪种 wire API。</p>"""),
        ("config", "config.toml 与环境变量写法", """
        <p>在 <code>~/.codex/config.toml</code> 中声明自定义 Provider：</p>
        <pre><code>model_provider = "relay"
model = "站点目录里的完整模型ID"

[model_providers.relay]
name = "Relay"
base_url = "https://你的站点/v1"
env_key = "RELAY_API_KEY"
wire_api = "responses"</code></pre>
        <p>在终端设置密钥后再运行 <code>codex</code>：</p>
        <pre><code>export RELAY_API_KEY="你的Key"</code></pre>
        <p>如果站点只做了 Chat Completions 转发，把 <code>wire_api</code> 改为 <code>"chat"</code>，否则会返回 400 或 404。</p>"""),
        ("verify", "三步验收标准", """
        <ol>
          <li>用 curl 分别测试站点 <code>/v1/responses</code> 或 <code>/v1/chat/completions</code>，确认返回 200。</li>
          <li>在测试仓库里让 Codex 执行一次读文件 + 改一行代码 + 跑单测，验证工具链完整。</li>
          <li>到后台查一次请求明细，确认模型名、缓存命中与扣费倍率符合预期。</li>
        </ol>"""),
    ]
    faq = [
        ("Codex 提示 model not found 怎么办？", "不同中转站的模型命名差异很大（是否带日期后缀或连字符不同），直接从站点“模型列表”复制完整 ID 填入 config.toml。"),
        ("Codex 报 404 /v1/responses 怎么解决？", "说明该站点分组尚未支持 OpenAI Responses API。可切换到支持 Responses 的分组，或将 wire_api 改为 chat。"),
    ]
    return page(
        "/guides/codex/",
        "Codex CLI 接中转站配置：config.toml 与 wire_api",
        "Codex CLI 接入第三方 API 中转站完整配置：~/.codex/config.toml 写法、env_key 绑定、Responses API 与 Chat 接口切换以及工具调用验收。",
        "Codex 客户端怎么接中转站",
        "把 model_provider 指向中转站 /v1 地址，并按站点能力选对 responses 或 chat 协议。",
        sections, faq,
        [("/guides/responses-api/", "Responses API 区别"), ("/guides/claude-code/", "Claude Code 接入"), ("/guides/errors/", "报错排查总表")],
    )


def cursor_page():
    sections = [
        ("where", "Cursor 自定义 Base URL 在哪填", """
        <p>打开 Cursor → <strong>Settings → Models</strong>：</p>
        <ol>
          <li>展开 <strong>OpenAI API Key</strong>，填入中转站生成的 API Key。</li>
          <li>打开 <strong>Override OpenAI Base URL</strong>，填入 <code>https://你的站点/v1</code>（不要多加 <code>/chat/completions</code>）。</li>
          <li>在上方模型列表里勾选或点击 <strong>+ Add model</strong> 添加站点支持的完整模型 ID，然后点 Verify 验证。</li>
        </ol>"""),
        ("limits", "必须提前知道的 3 个限制", """
        <ul>
          <li><strong>Cursor Tab 自动补全不走自定义 Key</strong>：自定义 Base URL 主要用于 Chat / Composer 的普通对话调用，Tab 补全与部分 Agent 专属功能仍依赖 Cursor 官方服务。</li>
          <li><strong>验证请求可能被默认模型挡住</strong>：点 Verify 时 Cursor 默认会拿 <code>gpt-4o</code> 或已勾选的第一个模型发测试请求。如果你的中转站 Key 分组里没有这个模型，就会报 404/403，先把不需要的默认模型取消勾选。</li>
          <li><strong>请求仍会经 Cursor 服务器中转</strong>：Cursor 发起自定义 Key 请求时通常先发往其后端再请求你的 Base URL，因此<strong>本地 localhost 地址无法直接填入</strong>，中转站必须是公网 HTTPS 域名。</li>
        </ul>"""),
        ("troubleshoot", "Verify 失败时的快速排查", """
        <ol>
          <li>只勾选 1 个你刚用 curl 测通的模型 ID，取消其他所有默认模型后再点 Verify。</li>
          <li>检查中转站是否开启了“仅限国内 IP 访问”或 Cloudflare 质检拦截——Cursor 后端出口多为海外 IP，若站点拦截海外 IP 会直接 403/502。</li>
          <li>如果你需要完整自主 Agent 体验且全流量直连中转站，可以同时了解 <a href="/guides/cline/">Cline / Roo Code</a> 或 <a href="/guides/claude-code/">Claude Code</a>。</li>
        </ol>"""),
    ]
    faq = [
        ("为什么 curl 在本地能通，填进 Cursor 点 Verify 却 403？", "常见原因有两个：一是 Cursor 默认测试了你分组里没权限的模型；二是 Cursor 服务器出口是海外 IP，而中转站开启了地区限制或 WAF 拦截。"),
        ("Cursor 能通过 Override Base URL 调用 Claude 或 DeepSeek 吗？", "只要你的中转站把这些模型封装在 OpenAI 兼容接口里，在 Cursor 手动 + Add model 填入站点对应的模型 ID，取消默认模型后即可尝试调用。"),
    ]
    return page(
        "/guides/cursor/",
        "Cursor 接中转站教程：Override Base URL 与避坑",
        "Cursor 配置第三方 AI 中转站步骤：OpenAI API Key 与 Override Base URL 填写、添加自定义模型 ID、取消默认模型避免 Verify 失败，以及海外出口与 Tab 补全限制说明。",
        "Cursor 怎么接中转站",
        "填好 Override OpenAI Base URL 并只勾选站点支持的模型，避开 Verify 报错与海外出口拦截。",
        sections, faq,
        [("/guides/cline/", "Cline / Roo Code 接入"), ("/guides/base-url/", "Base URL 规范"), ("/guides/error-401/", "401 报错排查")],
    )


def cline_page():
    sections = [
        ("why", "为什么 Cline / Roo Code 特别适合接中转站", """
        <p>Cline 与 Roo Code 作为 VS Code 扩展，请求直接从你本机发往中转站，不经过第三方中间云，且完整支持自定义 OpenAI Compatible 与 Anthropic 协议，非常适合搭配中转站跑代码库重构。</p>"""),
        ("setup", "两种推荐配置方式", """
        <h3>方式 A：OpenAI Compatible（通用多模型）</h3>
        <ul>
          <li><strong>API Provider</strong>：选择 <code>OpenAI Compatible</code></li>
          <li><strong>Base URL</strong>：<code>https://你的站点/v1</code></li>
          <li><strong>API Key</strong>：填入站点令牌</li>
          <li><strong>Model ID</strong>：手填站点文档里的完整模型名（如 DeepSeek、GPT、GLM 等）</li>
        </ul>
        <h3>方式 B：Anthropic 原生（跑 Claude 并用 Prompt Caching）</h3>
        <ul>
          <li><strong>API Provider</strong>：选择 <code>Anthropic</code></li>
          <li>勾选 <strong>Use custom base URL</strong>，填入 <code>https://你的站点</code>（<strong>不带 <code>/v1</code></strong>）</li>
          <li>填入支持原生 Anthropic 协议的分组 Key，可显著提升缓存命中并降低多轮修改成本。</li>
        </ul>"""),
        ("tips", "省钱与稳定性必改的 3 个参数", """
        <ol>
          <li>在扩展设置中合理调低 <strong>Max Requests</strong> 自动审批次数，避免 Agent 死循环把余额刷空。</li>
          <li>开启上下文压缩 / Auto-Condense，防止长任务触发 <a href="/guides/context-length/">context_length_exceeded</a>。</li>
          <li>为 Cline 单独建一把带额度上限的 Key，详见 <a href="/guides/key-safety/">密钥与额度管理</a>。</li>
        </ol>"""),
    ]
    faq = [
        ("Cline 用 OpenAI Compatible 报 tools 参数错误怎么办？", "检查该中转站渠道是否完整支持 Function Calling / Tool Calling；或切换为 Anthropic 原生模式 / 更换支持工具调用的分组。"),
        ("Cline 为什么单次任务扣费特别快？", "Agent 每读一个文件或跑一次命令都会把历史上下文重新发送一遍。务必确认所用分组支持 Prompt Caching，并及时新建任务清空无关历史。"),
    ]
    return page(
        "/guides/cline/",
        "Cline 与 Roo Code 接中转站：协议与省钱配置（2026）",
        "VS Code 插件 Cline 与 Roo Code 接入 AI API 中转站：OpenAI Compatible 与 Anthropic 原生两种配置方式、缓存开启要点及防刷空额度设置。",
        "Cline / Roo Code 接中转站配置",
        "本机直连中转站，按模型选 OpenAI Compatible 或 Anthropic 原生协议，并配好限额与缓存。",
        sections, faq,
        [("/guides/claude-code/", "Claude Code 接入"), ("/guides/context-length/", "上下文超限解决"), ("/guides/key-safety/", "密钥限额管理")],
    )


def opencode_page():
    sections = [
        ("config", "在 opencode.json 里添加自定义中转站", """
        <p>OpenCode 支持通过项目根目录或 <code>~/.config/opencode/opencode.json</code> 定义自定义 OpenAI 兼容或 Anthropic Provider：</p>
        <pre><code>{
  "$schema": "https://opencode.ai/config.json",
  "provider": {
    "my-relay": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "My Relay",
      "options": {
        "baseURL": "https://你的站点/v1",
        "apiKey": "{env:RELAY_API_KEY}"
      },
      "models": {
        "站点模型ID": {
          "name": "自定义显示名"
        }
      }
    }
  },
  "model": "my-relay/站点模型ID"
}</code></pre>
        <p>用 <code>{env:RELAY_API_KEY}</code> 读取环境变量，避免把明文 Key 提交到 Git 仓库。</p>"""),
        ("anthropic", "如果要走 Anthropic 原生协议", """
        <p>把 <code>npm</code> 换成 <code>@ai-sdk/anthropic</code>，并将 <code>baseURL</code> 设为 <code>https://你的站点/v1</code>（注意：Vercel AI SDK 的 Anthropic 适配器默认期望路径含 <code>/v1</code>，若报 404 再尝试去掉 <code>/v1</code> 并用日志确认最终请求路径）。</p>"""),
        ("verify", "验证与切换模型", """
        <ol>
          <li>执行 <code>export RELAY_API_KEY="你的Key"</code> 后启动 <code>opencode</code>。</li>
          <li>在界面中输入 <code>/models</code>，确认列表中出现 <code>My Relay</code> 下的模型。</li>
          <li>发送一个读取单文件的指令，确认流式响应与工具调用均无报错。</li>
        </ol>"""),
    ]
    faq = [
        ("OpenCode 启动提示找不到模型怎么办？", "检查 model 字段是否写成 providerKey/modelId 的格式（如 my-relay/gpt-6.2），且右侧 modelId 与站点目录完全一致。"),
        ("OpenCode 里怎么同时配主线路和备用中转站？", "在 provider 对象里并行声明两个 key（如 relay-a 和 relay-b），主站波动时输入 /models 一键切换。"),
    ]
    return page(
        "/guides/opencode/",
        "OpenCode 接中转站教程：opencode.json 配置模板",
        "开源终端编程工具 OpenCode 接入 AI API 中转站：opencode.json 自定义 Provider 模板、环境变量读 Key、Anthropic 路径细节与双线路切换。",
        "OpenCode 怎么接中转站",
        "复制一份最小 opencode.json，用环境变量注入 Key，即可在终端里多线路切换模型。",
        sections, faq,
        [("/guides/claude-code/", "Claude Code 接入"), ("/guides/codex/", "Codex CLI 接入"), ("/guides/base-url/", "Base URL 规范")],
    )


def cherry_studio_page():
    sections = [
        ("steps", "Cherry Studio 接入中转站 4 步流程", """
        <ol>
          <li>打开 Cherry Studio 左下角 <strong>设置（齿轮图标）→ 模型服务</strong>。</li>
          <li>可以点左下角 <strong>+ 添加</strong> 新建自定义服务商（提供商类型选 <code>OpenAI</code> 或 <code>Anthropic</code>），或直接选中内置的 OpenAI / New API 模板。</li>
          <li>填入 <strong>API 密钥</strong> 与 <strong>API 地址</strong>（一般填 <code>https://你的站点</code> 或 <code>https://你的站点/v1</code>；输入框下方会实时预览最终拼接的完整 URL，<strong>以预览结果正好是 <code>.../v1/chat/completions</code> 为准</strong>）。</li>
          <li>点 <strong>管理</strong> 拉取模型列表，或点 <strong>+ 添加</strong> 手动输入站点文档里的模型 ID，再点 <strong>检查</strong> 确认绿勾通过。</li>
        </ol>"""),
        ("url-rule", "看懂 Cherry Studio 的地址预览技巧", """
        <p>Cherry Studio 会在 API 地址输入框下方直接展示最终请求的完整路径：</p>
        <ul>
          <li>如果填入 <code>https://api.example.com</code>，预览通常自动补成 <code>https://api.example.com/v1/chat/completions</code>。</li>
          <li>如果站点路径不规则（如带自定义前缀 <code>/proxy/openai</code>），可在末尾加 <code>#</code> 号（如 <code>https://api.example.com/proxy/chat/completions#</code>）强制禁止客户端自动拼接路径。</li>
        </ul>"""),
        ("tips", "使用建议", """
        <ul>
          <li>不同模型能力标签（视觉、联网、推理、工具调用）可在模型管理页手动点亮，否则客户端会禁用传图或 MCP 工具。</li>
          <li>遇到“检查失败”但能发消息，往往是站点没开放 <code>/v1/models</code> 列表接口，手动添加模型 ID 后直接开新对话测试即可。</li>
        </ul>"""),
    ]
    faq = [
        ("Cherry Studio 点管理拉不到模型列表怎么办？", "部分中转站为防爬虫或按分组隔离关闭了 /v1/models 接口。直接点“添加”手动填入站点后台看到的模型 ID 即可正常对话。"),
        ("Cherry Studio 结尾加 # 号是什么意思？", "加 # 表示完全按你输入的完整 URL 请求，不再让 Cherry Studio 自动追加 /v1/chat/completions，适合非标准路径的中转站。"),
    ]
    return page(
        "/guides/cherry-studio/",
        "Cherry Studio 接中转站：地址预览、#号技巧与排错",
        "Cherry Studio 配置 AI 中转站步骤：新建自定义服务商、看懂 URL 自动拼接预览、末尾 # 强制路径技巧，以及拉不到模型列表时的手动添加方法。",
        "Cherry Studio 怎么接中转站",
        "看一眼输入框下方的路径预览，就能一次避开 90% 的 404 配置错误。",
        sections, faq,
        [("/guides/chatbox/", "Chatbox 接入"), ("/guides/base-url/", "Base URL 规范"), ("/guides/errors/", "报错排查总表")],
    )


def chatbox_page():
    sections = [
        ("steps", "Chatbox 配置自定义中转站步骤", """
        <ol>
          <li>打开 Chatbox → 左下角 <strong>设置 → 模型提供方</strong>。</li>
          <li>选择 <strong>添加自定义提供方</strong>（或直接选 OpenAI API），API 模式选 <code>OpenAI API 兼容</code>（如果接原生 Claude 线路，选 <code>Claude API</code>）。</li>
          <li>填写 <strong>API 域名（API Host）</strong>：通常填 <code>https://你的站点/v1</code>（部分旧版 Chatbox 填 <code>https://你的站点</code> 并由 API 路径栏补 <code>/v1/chat/completions</code>，注意查看界面给出的完整 URL 预览）。</li>
          <li>粘贴 <strong>API 密钥</strong>，在模型列表里添加中转站支持的模型 ID 后保存。</li>
        </ol>"""),
        ("check", "桌面端与网页版差异", """
        <p><strong>网页版 Chatbox 受浏览器 CORS 跨域限制</strong>：如果中转站没有返回 <code>Access-Control-Allow-Origin</code> 响应头，网页版会直接报 <code>Failed to fetch</code>。使用桌面客户端（macOS / Windows / Linux）或移动端 App 可彻底绕开浏览器跨域问题。</p>"""),
        ("tips", "多线路管理建议", """
        <p>建议在 Chatbox 中把主力中转站和备用中转站建为两个独立的自定义提供方，不要把新 Key 覆盖旧配置；某条线路晚高峰超时时，直接在对话顶部切换模型即可无缝续写。</p>"""),
    ]
    faq = [
        ("Chatbox 网页版报 Failed to fetch 或 Network Error 怎么办？", "绝大多数是浏览器 CORS 跨域被拦截，不是中转站挂了。换用 Chatbox 桌面客户端通常立刻恢复。"),
        ("Chatbox 里怎么调出站点里的最新模型？", "在自定义提供方设置页点“新建模型”手动填入完整模型 ID，不要等客户端内置列表更新。"),
    ]
    return page(
        "/guides/chatbox/",
        "Chatbox 接 AI 中转站教程：自定义提供方与 CORS 排错",
        "Chatbox 接入第三方 AI API 中转站：自定义提供方、API Host 与路径写法、手动添加新模型，以及解决网页版 Failed to fetch 跨域报错的方法。",
        "Chatbox 怎么接 AI 中转站",
        "配好自定义提供方与模型 ID，并避开网页版 CORS 跨域拦截。",
        sections, faq,
        [("/guides/cherry-studio/", "Cherry Studio 接入"), ("/guides/base-url/", "Base URL 规范"), ("/guides/error-401/", "401 排查")],
    )


def immersive_translate_page():
    sections = [
        ("setup", "沉浸式翻译接入中转站设置步骤", """
        <ol>
          <li>打开沉浸式翻译扩展 → <strong>设置 → 翻译服务</strong>，开启 <strong>OpenAI</strong>（或在底部添加“自定义 OpenAI 兼容服务”）。</li>
          <li>填入中转站的 <strong>API Key</strong>。</li>
          <li>展开 <strong>自定义 API 接口地址</strong>：沉浸式翻译通常要求填写完整接口地址 <code>https://你的站点/v1/chat/completions</code>（留意输入框自带的占位示例，若示例含 <code>/chat/completions</code> 就按完整地址填）。</li>
          <li>在模型中选择“自定义模型”，填入轻量高性价比模型 ID（如 DeepSeek、Flash 或 Mini 系列），点“测试服务”确认通过。</li>
        </ol>"""),
        ("rate", "最关键一步：把每秒最大请求数降下来", """
        <p>沉浸式翻译打开一篇长网页时，会瞬间把几十个段落并发发给 API。<strong>如果不调并发，极易触发中转站 429 限流或把昂贵模型的余额几分钟刷光</strong>：</p>
        <ul>
          <li><strong>每秒最大请求数</strong>：建议先设为 <code>2</code>～<code>5</code>，稳定后再微调。</li>
          <li><strong>每次请求最大段落数</strong>：调到 <code>4</code>～<code>8</code>，合并短段落能明显省掉重复 System Prompt 的输入 Token。</li>
          <li><strong>不要用昂贵旗舰推理模型做全页翻译</strong>：推理模型会输出大量隐藏思考 Token，速度慢且贵 10 倍以上，优先选非思考类轻量模型。</li>
        </ul>"""),
        ("cost", "给翻译插件单独配一把低额 Key", """
        <p>去中转站后台专门建一把名为 <code>translate</code> 的令牌，限制只允许调用 1～2 个便宜模型，并设一个小额度上限。哪怕误点“翻译整本 PDF”，也绝不会误伤你的编程主力额度。</p>"""),
    ]
    faq = [
        ("沉浸式翻译测试通过，但浏览网页时一直报 429 怎么办？", "长网页瞬间并发太高触发了中转站 RPM 限制。把“每秒最大请求数”降到 2～3，把“每次请求最大段落数”调大以减少请求次数。"),
        ("沉浸式翻译填了 https://站点/v1 却报 404？", "沉浸式翻译的“自定义 API 接口地址”一般要求填到 /v1/chat/completions 为止，补全后再点测试。"),
    ]
    return page(
        "/guides/immersive-translate/",
        "沉浸式翻译接中转站：完整地址、并发控制与省钱设置",
        "沉浸式翻译配置第三方 AI 中转站教程：自定义 API 接口地址写法、调低每秒并发防 429、合并段落省 Token，以及单独限额 Key 的安全习惯。",
        "沉浸式翻译怎么接中转站",
        "填准完整接口路径，再把并发和模型配对，翻译长文章又稳又省钱。",
        sections, faq,
        [("/guides/error-429/", "429 限流解决"), ("/guides/key-safety/", "单独限额 Key"), ("/guides/base-url/", "Base URL 规范")],
    )


def error_401_page():
    sections = [
        ("causes", "中转站返回 401 的 6 种常见原因", """
        <ol>
          <li><strong>鉴权请求头写混了</strong>：OpenAI 接口用 <code>Authorization: Bearer sk-xxx</code>；Anthropic 原生接口用 <code>x-api-key: sk-xxx</code>。混用必报 401。</li>
          <li><strong>复制 Key 时夹带空格或换行</strong>：把 Key 粘进 <code>.env</code> 或客户端输入框后多出尾部空格，或把中文全角字符混进去了。</li>
          <li><strong>令牌在后台被禁用、过期或额度已耗尽</strong>：很多 new-api 面板在单把 Key 额度用完时会返回 401 而不是 402。</li>
          <li><strong>账户总余额归零或为负</strong>：并发请求扣成微负余额后，后续请求常直接被网关 401 拒绝。</li>
          <li><strong>旧环境变量覆盖了新配置</strong>：终端或系统环境里残留了旧的 <code>OPENAI_API_KEY</code> / <code>ANTHROPIC_API_KEY</code>，导致客户端读了旧 Key。</li>
          <li><strong>填错了站点域名</strong>：拿 A 站的 Key 去调 B 站的 Base URL（多站切换时最高频的低级失误）。</li>
        </ol>"""),
        ("verify", "两条命令 30 秒定位", """
        <p>先检查终端里有没有残留环境变量：</p>
        <pre><code>env | grep -iE "OPENAI|ANTHROPIC|BASE_URL|API_KEY"</code></pre>
        <p>再用纯净 curl 指定完整地址与 Key 测试（打印完整响应体看具体报错文案）：</p>
        <pre><code>curl -i https://你的站点/v1/chat/completions \\
  -H "Authorization: Bearer 你的Key" \\
  -H "Content-Type: application/json" \\
  -d '{"model":"站点模型ID","messages":[{"role":"user","content":"hi"}]}'</code></pre>
        <p>仔细看返回的 <code>error.message</code>：如果是 <code>quota is not enough</code> 说明没余额，如果是 <code>invalid token</code> 说明 Key 无效或填错域名。</p>"""),
    ]
    faq = [
        ("明明后台还有余额，为什么依然报 401？", "检查这把 Key 自己是否设置了“独立额度上限”或“过期时间”，以及该 Key 是否被手动禁用。直接新建一把测试 Key 跑 curl 最快验证。"),
        ("Claude Code 设了 ANTHROPIC_AUTH_TOKEN 还是 401？", "检查是否同时存在旧的 ANTHROPIC_API_KEY 环境变量，以及该站点要求的是 AUTH_TOKEN 还是 API_KEY。"),
    ]
    return page(
        "/guides/error-401/",
        "中转站报 401 Unauthorized 怎么办？6 种原因与排查",
        "AI API 中转站返回 401 报错的 6 类原因：Bearer 与 x-api-key 混用、单 Key 额度耗尽、空格残留、旧环境变量覆盖与域名配错，附 30 秒 curl 排查命令。",
        "中转站报 401 怎么办",
        "401 不一定代表 Key 错了——余额归零、独立限额、环境变量冲突都会触发。按这 6 条逐一排除。",
        sections, faq,
        [("/guides/errors/", "报错排查总表"), ("/guides/base-url/", "Base URL 规范"), ("/guides/key-safety/", "密钥与额度管理")],
    )


def error_429_page():
    sections = [
        ("types", "先分清是哪一种 429", """
        <p>429 不止是“请求太快”，在中转站里通常对应 4 种情况，先看返回 JSON 里的 <code>message</code>：</p>
        <table>
          <thead><tr><th>报错关键词</th><th>真实含义</th><th>对应处理</th></tr></thead>
          <tbody>
            <tr><td><code>insufficient_quota</code> / 余额不足</td><td>账户或令牌额度用尽</td><td>先查后台消费明细与余额，确认无误再小额充值</td></tr>
            <tr><td><code>rate_limit_exceeded</code> / RPM</td><td>你当前 Key 触发了站点每分钟请求上限</td><td>降低客户端并发（如沉浸式翻译调至 2–3）</td></tr>
            <tr><td><code>upstream_rate_limit</code> / 饱和</td><td>中转站上游账号池高峰期被打满</td><td>切换非高峰分组，或启用备用中转站</td></tr>
            <tr><td><code>concurrency limit</code></td><td>同一时刻并发连接数超限</td><td>关闭多标签同时跑 Agent，串行执行</td></tr>
          </tbody>
        </table>"""),
        ("retry", "代码与客户端的退避重试写法", """
        <p>遇到瞬时 429 不要立刻死循环重试（会把限流窗口越推越长），应采用<strong>指数退避 + 抖动</strong>，并优先尊重响应头里的 <code>Retry-After</code>：</p>
        <pre><code>import time, random
from openai import OpenAI, RateLimitError

client = OpenAI(api_key="你的Key", base_url="https://你的站点/v1")

for attempt in range(4):
    try:
        resp = client.chat.completions.create(
            model="模型ID",
            messages=[{"role": "user", "content": "hello"}],
        )
        break
    except RateLimitError:
        wait = (2 ** attempt) + random.uniform(0.2, 1.0)
        time.sleep(wait)</code></pre>"""),
        ("avoid", "长期减少 429 的三个习惯", """
        <ol>
          <li>晚高峰（北京时间 20:00–23:30）重任务优先使用独立官转或企业分组，避开廉价福利组。</li>
          <li>批处理脚本主动加队列限速，避免瞬间打出几十个并发。</li>
          <li>永远保留一条已测试通过的备用站点线路，主力 429 超过 2 分钟直接切换。</li>
        </ol>"""),
    ]
    faq = [
        ("我只发了 1 条消息也报 429，为什么？", "大概率不是你并发太高，而是中转站当前分组的共享号池已被其他用户打满，或者你的账户/单 Key 额度不足。"),
        ("429 失败的请求会被扣费吗？", "正规网关对 429 拦截请求不扣费，但建议到后台日志核对一次，确认没有异常扣款记录。"),
    ]
    return page(
        "/guides/error-429/",
        "中转站报 429 限流/余额不足怎么解决？排查与重试",
        "拆解 AI 中转站 429 报错的 4 种真实原因（余额不足、RPM 限流、并发上限、上游号池饱和），附 Python 指数退避重试代码与晚高峰应对方案。",
        "中转站报 429 怎么解决",
        "先看报错正文区分是自己余额/并发问题，还是上游号池拥堵，再决定降速还是切线。",
        sections, faq,
        [("/guides/error-529/", "502/529 超时处理"), ("/guides/immersive-translate/", "沉浸式翻译限速"), ("/guides/errors/", "报错排查总表")],
    )


def error_529_page():
    sections = [
        ("meaning", "500 / 502 / 504 / 529 分别代表什么", """
        <ul>
          <li><strong>502 Bad Gateway</strong>：中转网关连不上上游服务器，或上游节点突然断开连接。</li>
          <li><strong>504 Gateway Timeout</strong>：推理耗时过长（例如超长思考模型或大上下文未开启流式输出），超过了 CDN（如 Cloudflare 默认 100 秒）或网关超时时间。</li>
          <li><strong>529 Overloaded</strong>：常见于 Anthropic 上游，表示官方算力或上游池瞬时过载。</li>
          <li><strong>500 Internal Server Error</strong>：网关程序异常或上游未知错误。</li>
        </ul>"""),
        ("fix", "客户端立刻能做的 4 个调整", """
        <ol>
          <li><strong>务必开启流式输出（<code>stream: true</code>）</strong>：非流式请求必须等整段回答生成完才返回首字节，超过 60–100 秒极易触发 Cloudflare 504/524 超时；开启流式后只要首字返回就能保活连接。</li>
          <li><strong>适当调小 <code>max_tokens</code> 或拆分长任务</strong>：一次让模型输出上万字代码，断流概率会陡增。</li>
          <li><strong>切换同站点其他分组或备用线路</strong>：502/529 多为上游线路波动，同一站点换一个分组往往立刻恢复。</li>
          <li><strong>检查本地代理节点</strong>：如果只有你一个人 502/超时，切换或关闭本地梯子再试直连。</li>
        </ol>"""),
        ("record", "反馈客服时提供什么信息最有效", """
        <p>截图或复制三项信息（隐藏 Key）：<strong>精确发生时间、调用的模型 ID 与分组名、响应头里的 <code>x-request-id</code></strong>。同时核对后台日志，确认断流或 502 请求是否误扣了费用。</p>"""),
    ]
    faq = [
        ("为什么一跑深度思考模型就容易 504 或 524 超时？", "思考模型在输出正文前会先思考几十秒甚至上百秒，期间如果没有流式心跳包返回，Cloudflare 等 CDN 会直接掐断连接。务必开启 stream 模式并缩短单次输入规模。"),
        ("断流只输出了一半，中转站会扣费吗？", "部分网关按已生成的 Token 计费，也有网关在超时异常时免扣。可以在后台日志中查看该条 Request ID 的实际扣费状态。"),
    ]
    return page(
        "/guides/error-529/",
        "中转站报 502/504/529 超时过载怎么办？原因与应对",
        "解析 AI API 中转站 502 网关错误、504/524 超时与 529 上游过载的原因，提供开启流式输出保活、拆任务与双线路容灾的实操应对步骤。",
        "中转站报 502 / 504 / 529 怎么办",
        "这类 5xx 报错几乎都不是你的 Key 问题。先开流式输出防超时，再用备用分组绕开拥堵节点。",
        sections, faq,
        [("/guides/error-429/", "429 限流解决"), ("/guides/errors/", "报错排查总表"), ("/guides/verify-model/", "检测是否降智")],
    )


def context_length_page():
    sections = [
        ("why", "为什么会报 context_length_exceeded", """
        <p>单次请求的 <strong>总 Token = 系统提示词 + 历史对话 + 本次输入 + 工具定义 + 预留输出（<code>max_tokens</code>）</strong>。只要总和超过模型或中转站渠道设定的上下文窗口上限，就会返回 400 <code>context_length_exceeded</code> 或 <code>prompt is too long</code>。</p>
        <p><strong>特别注意中转站渠道截断</strong>：即使官方模型标称 200K 或 1M 上下文，部分订阅池或逆向渠道实际只有 64K–128K 上限，超过就会提前报错。</p>"""),
        ("fix", "4 个立竿见影的解决办法", """
        <ol>
          <li><strong>检查客户端 <code>max_tokens</code> 设置</strong>：不要把输出上限盲目填成 64000 或 128000，它会直接挤占输入额度；日常设为 <code>4096</code>～<code>8192</code> 更稳妥。</li>
          <li><strong>压缩历史或新开会话</strong>：在 Claude Code 用 <code>/compact</code>，在 Cline / Cursor 定期开新对话并把阶段结论写进 Markdown 文件。</li>
          <li><strong>精简 MCP 工具和整库粘贴</strong>：挂 20 个 MCP Server 光工具 Schema 就会吃掉上万 Token；只贴相关函数或行号范围，不要把几千行日志整段塞进去。</li>
          <li><strong>核对模型真实上下文窗口</strong>：若明确需要超长文档分析，换到支持长上下文的官转分组或 Gemini 长窗口模型。</li>
        </ol>"""),
    ]
    faq = [
        ("我的提示词只有几千字，为什么还报上下文超限？", "检查两处：一是客户端是否附带了几十轮历史记录或大体积图片/PDF；二是 max_tokens 设得过大，加上输入后超过了渠道上限。"),
        ("中转站声称 200K 上下文，为什么到 80K 就报错？", "说明该分组上游（如某些逆向或第三方适配池）存在实际窗口缩水。用长文本实测一次即可确认真实上限。"),
    ]
    return page(
        "/guides/context-length/",
        "API 报 context_length_exceeded 怎么解决？排查指南",
        "排查中转站 400 context_length_exceeded / prompt is too long 报错：调低 max_tokens、压缩会话历史、精简 MCP 工具定义，以及识别渠道实际上下文缩水。",
        "context_length_exceeded 怎么解决",
        "不只看字数——历史消息、MCP 工具定义和 max_tokens 预留都会挤占窗口。",
        sections, faq,
        [("/guides/cline/", "Cline 省上下文"), ("/guides/verify-model/", "检测渠道缩水"), ("/guides/errors/", "报错排查总表")],
    )


def responses_api_page():
    sections = [
        ("diff", "Responses API 与 Chat Completions 有什么区别", """
        <p>OpenAI 生态目前并存两套请求端点，新客户端（如 Codex CLI 与新版 SDK）越来越倾向使用 Responses API：</p>
        <table>
          <thead><tr><th>对比维度</th><th>Chat Completions（传统）</th><th>Responses API（新版）</th></tr></thead>
          <tbody>
            <tr><td>请求路径</td><td><code>/v1/chat/completions</code></td><td><code>/v1/responses</code></td></tr>
            <tr><td>输入字段</td><td><code>messages: [...]</code></td><td><code>input: "..."</code> 或结构化 items</td></tr>
            <tr><td>中转站覆盖度</td><td>几乎 100% 支持</td><td>仅较新版本网关及指定分组支持</td></tr>
            <tr><td>主要场景</td><td>聊天客户端、通用脚本、绝大多数多模型路由</td><td>Codex CLI、新版 GPT 推理与内置工具链路</td></tr>
          </tbody>
        </table>"""),
        ("errors", "接中转站时的常见兼容报错", """
        <ul>
          <li><strong>404 Not Found（<code>/v1/responses</code>）</strong>：站点尚未升级网关或未开启 Responses 转发。</li>
          <li><strong>400 Unsupported parameter</strong>：把 <code>max_tokens</code> 传给了要求 <code>max_output_tokens</code> 的接口，或把 <code>reasoning.effort</code> 传给了老兼容层。</li>
        </ul>"""),
        ("test", "一条 curl 测站点支不支持 Responses API", """
        <pre><code>curl https://你的站点/v1/responses \\
  -H "Authorization: Bearer 你的Key" \\
  -H "Content-Type: application/json" \\
  -d '{"model":"站点模型ID","input":"回复 ok 两个字母"}'</code></pre>
        <p>返回 200 说明支持原生 Responses；若返回 404/501，在客户端设置中切回 <code>Chat Completions</code>，或更换支持 Responses 的分组。</p>"""),
    ]
    faq = [
        ("我的 Python 脚本该用 Responses API 还是 Chat Completions？", "如果只需要跨多家模型（GPT/Claude/DeepSeek/GLM）统一调用中转站，Chat Completions 兼容性最好；只有在必须用 Codex 或特定新模型参数时再切到 Responses API。"),
        ("同一个中转站，为什么有的分组支持 Responses 有的不支持？", "不同分组对应不同上游渠道和转换规则，部分老渠道只映射了 /v1/chat/completions。按 curl 实测结果选分组即可。"),
    ]
    return page(
        "/guides/responses-api/",
        "Responses API 与 Chat Completions 区别与切换指南",
        "对比 OpenAI Responses API（/v1/responses）与 Chat Completions（/v1/chat/completions）在 AI 中转站里的兼容差异，附一条 curl 检测方法与报错处理。",
        "Responses API 与 Chat Completions 怎么选",
        "新客户端常因默认走 /v1/responses 在老中转站报 404。先用一条 curl 测通，再决定开哪套接口。",
        sections, faq,
        [("/guides/codex/", "Codex wire_api 配置"), ("/guides/base-url/", "Base URL 规范"), ("/guides/errors/", "报错排查总表")],
    )


def verify_model_page():
    sections = [
        ("why", "别靠问“你是谁”检测模型", """
        <p>直接问模型“你是 Claude 还是 GPT”几乎没有参考价值——任何低配模型加一行 System Prompt 就能按指定身份自报家门。真正可靠的核验要测<strong>行为特征、接口能力与账单一致性</strong>。</p>"""),
        ("methods", "5 个可复现的实测核验方法", """
        <ol>
          <li><strong>多工具连续调用测试（Tool Use）</strong>：给客户端 2 个真实工具（读文件 + 修改代码）跑一次复杂重构。套壳或弱转译通道经常出现 JSON 参数断裂、乱编文件路径或退化成纯文本口头建议。</li>
          <li><strong>长上下文“大海捞针”复核</strong>：把一份 3 万～5 万 Token 的代码或文档发给模型，在末尾追问中段某一行具体配置。窗口被截断或偷换小模型的线路会明显答非所问或直接丢失前文细节。</li>
          <li><strong>查看 Prompt Caching 账单明细</strong>：连续两轮发送相同长前缀后，到中转站后台看日志里是否有 <code>cache_creation</code> / <code>cache_read</code> 字段及对应折扣。正规高缓存通道二次请求费用会断崖下降；频繁掉号池或假透传线路缓存命中率极低。</li>
          <li><strong>对比官方响应字段与 <code>model</code> 返回值</strong>：用 <code>curl -i</code> 观察返回 JSON 中的 <code>model</code> 字段、<code>usage</code> 统计（是否包含 <code>reasoning_tokens</code> / <code>cached_tokens</code>）以及流式首字延迟特征。</li>
          <li><strong>固定基准题盲测对比</strong>：准备 3 道你自己业务里最难的真实题（如复杂 SQL 排错、边界条件单测、跨文件重构），分别在官方渠道与目标中转站各跑一次，直接对比一次通过率与返工次数。</li>
        </ol>"""),
        ("red-flags", "高风险信号清单", """
        <div class="callout danger"><strong>出现以下任意两条，建议立刻止损换站：</strong>后台查不到单次 Token 明细；价格长期远低于合理成本线且频繁要求大额预充；回复里夹带无关固定系统提示词痕迹；复杂代码能力比官网明显滑坡。</div>"""),
    ]
    faq = [
        ("问模型“你的知识截止日期”或“你是哪个版本”有用吗？", "参考意义很有限，因为可以通过系统提示词伪造。相比之下，工具调用稳定性、长上下文回忆和真实业务代码一次通过率更难造假。"),
        ("为什么同一个中转站白天聪明、晚上感觉变笨了？", "部分低价站点会在高峰期把流量自动降级路由到便宜的备用渠道或逆向池。建议白天与晚高峰各用同一套基准题测一次。"),
    ]
    return page(
        "/guides/verify-model/",
        "中转站怎么检测是否降智或套壳？5 个实测核验方法",
        "不要靠问“你是谁”检验模型真伪。用 5 个可复现方法核验 AI 中转站是否纯血：Tool Use 连续调用、长上下文回忆、缓存账单明细、响应字段与真实业务盲测。",
        "怎么检测中转站是否降智或套壳",
        "模型身份可以靠提示词伪装，但工具调用稳定性、长上下文精度与缓存账单很难造假。",
        sections, faq,
        [("/#checklist", "五条选站标准"), ("/guides/claude-code/", "Claude Code 验收"), ("/stations/", "中转站推荐榜")],
    )


def key_page():
    sections = [
        ("scope", "一个项目 / 客户端一把 Key", """
        <p>中转站后台通常支持创建多把令牌，并分别绑定不同分组、可用模型和额度。按用途拆分（例如 <code>claude-code</code>、<code>translate</code>、<code>prod-app</code>），好处是单点泄露能秒级止损，账单也能按项目核对。</p>"""),
        ("limit", "创建令牌时必开的三项限制", """
        <ul>
          <li><strong>额度上限</strong>：测试 Key 设极低额度，插件 Key 设月预算上限，防止死循环刷空余额。</li>
          <li><strong>可用模型白名单</strong>：给翻译或摘要任务锁定便宜模型，杜绝误调昂贵旗舰模型。</li>
          <li><strong>过期时间</strong>：临时借给同事或 CI 测试的 Key 一律设短期有效期。</li>
        </ul>"""),
        ("leak", "发现 Key 泄露后 4 步急救", """
        <ol>
          <li>立刻登录中转站后台<strong>禁用或删除该令牌</strong>（禁用立即生效，比改代码快）。</li>
          <li>查调用日志，确认异常时段、来源与损失额度。</li>
          <li>生成新 Key 并更新环境变量与部署密钥（不要提交进 Git 仓库）。</li>
          <li>清理公开群截图、Issue、客户端导出日志中残留的明文请求头。</li>
        </ol>
        <div class="callout"><strong>余额管理原则</strong>：按 1–2 周用量小额充值，不囤大额余额，并始终维护一条测试通过的备用线路。</div>"""),
    ]
    faq = [
        ("中转站会看到我的请求内容吗？", "会。请求必须经过中转网关才能转发上游，因此涉及核心机密、客户隐私或合规要求的数据应先脱敏，或直接走官方企业 API。"),
        ("余额一般能退吗？", "各站规则差异很大，多数不支持随时提现。控制单次充值金额是最稳妥的资金安全策略。"),
    ]
    return page(
        "/guides/key-safety/",
        "中转站密钥与额度管理：分项目发 Key、限额与防泄露",
        "AI 中转站 API Key 安全规范：按项目/客户端拆分令牌、设置额度上限与模型白名单、泄露后 4 步急救，以及小额充值与备用线路习惯。",
        "中转站密钥与额度管理",
        "多建几把限额 Key 只要一分钟，却能省掉余额被刷空或泄露后的全部麻烦。",
        sections, faq,
        [("/guides/error-401/", "401 排查"), ("/guides/errors/", "报错排查总表"), ("/stations/", "中转站推荐榜")],
    )


PAGES = [
    ("guides", hub()),
    ("guides/base-url", base_url_page()),
    ("guides/errors", errors_page()),
    ("guides/claude-code", claude_code_page()),
    ("guides/codex", codex_page()),
    ("guides/cursor", cursor_page()),
    ("guides/cline", cline_page()),
    ("guides/opencode", opencode_page()),
    ("guides/cherry-studio", cherry_studio_page()),
    ("guides/chatbox", chatbox_page()),
    ("guides/immersive-translate", immersive_translate_page()),
    ("guides/error-401", error_401_page()),
    ("guides/error-429", error_429_page()),
    ("guides/error-529", error_529_page()),
    ("guides/context-length", context_length_page()),
    ("guides/responses-api", responses_api_page()),
    ("guides/verify-model", verify_model_page()),
    ("guides/key-safety", key_page()),
]

if __name__ == "__main__":
    for slug, content in PAGES:
        target = ROOT / slug / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        print(f"写入 {target.relative_to(ROOT)}")
    print(f"共 {len(PAGES)} 个接入指南页面")
