#!/usr/bin/env python3
"""生成 /guides/ 接入排错中心下的静态页面。

用法: python3 scripts/build_guides.py

这些页面只讲可验证的操作：填哪个字段、怎么用一条命令确认、报错先查什么。
内容不依赖行情数据，因此不随数据快照变动。
"""
import datetime
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://aituijian.github.io"
TODAY = datetime.datetime.now(datetime.timezone.utc).date().isoformat()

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
    <span><a href="/guides/">接入指南</a> · <a href="/stations/">中转站推荐榜</a></span>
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
    related_html = "".join(f'<a class="btn btn-outline" href="{href}">{html.escape(label)}</a>' for href, label in related)
    structured = (
        '{"@context":"https://schema.org","@graph":['
        '{"@type":"Article","headline":"%s","description":"%s","inLanguage":"zh-CN","dateModified":"%s","mainEntityOfPage":"%s"},'
        '{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"中转站科普","item":"%s/"},'
        '{"@type":"ListItem","position":2,"name":"接入指南","item":"%s/guides/"},'
        '{"@type":"ListItem","position":3,"name":"%s","item":"%s"}]},'
        '{"@type":"FAQPage","mainEntity":[%s]}]}'
    ) % (
        html.escape(h1), html.escape(description), updated, canonical,
        SITE_URL, SITE_URL, html.escape(h1), canonical,
        ",".join(
            '{"@type":"Question","name":"%s","acceptedAnswer":{"@type":"Answer","text":"%s"}}'
            % (html.escape(q), html.escape(a))
            for q, a in faq
        ),
    )
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{canonical}">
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
</head>
<body>
{HEADER}

<main>
  <div class="hero">
    <div class="container">
      <p class="updated">接入指南 · 更新于 {updated}</p>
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


GUIDE_CARDS = [
    ("/guides/base-url/", "Base URL 到底填什么", "少了 /v1、多了 /v1、结尾斜杠，这三种写法决定了 404 会不会出现。"),
    ("/guides/errors/", "401 / 404 / 429 排查表", "按状态码定位：是密钥、是地址，还是额度和并发。"),
    ("/guides/claude-code/", "Claude Code 接中转站", "环境变量怎么设，以及为什么只做 OpenAI 兼容的站接不上。"),
    ("/guides/codex/", "Codex 客户端配置", "模型 ID、Base URL 和一次最小任务的验证方法。"),
    ("/guides/key-safety/", "密钥与额度管理", "按项目发 Key、限额、日志脱敏与轮换。"),
]


def hub():
    cards = "".join(
        f'<section id="g{i}"><h2><a href="{href}">{html.escape(title)}</a></h2><p>{html.escape(desc)}</p></section>'
        for i, (href, title, desc) in enumerate(GUIDE_CARDS, 1)
    )
    sections = [
        ("three-things", "接一个中转站，只需要三样东西", """
        <p>不管是 Claude Code、Cursor、Cherry Studio 还是自己写的脚本，接入中转站都围绕三样东西：</p>
        <ol>
          <li><strong>Base URL</strong>：站点提供的接口地址，通常形如 <code>https://站点域名/v1</code>。</li>
          <li><strong>API Key</strong>：在站点后台生成的令牌，注意看它是否绑定了分组或额度。</li>
          <li><strong>模型 ID</strong>：站点目录里写的完整名字，例如 <code>claude-sonnet-5</code>、<code>gpt-5.5</code>。名字要和站点文档一致，自己猜会在 404 上耗很久。</li>
        </ol>
        <p>三样都拿到以后，先用一条命令确认连通，再接进客户端。这样出问题时，你能分清是站点的问题还是客户端配置的问题。</p>"""),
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
  -d '{"model":"claude-sonnet-5","max_tokens":64,"messages":[{"role":"user","content":"ping"}]}'</code></pre>
        <p>返回 200 且有内容，说明站点、密钥、模型 ID 三项都对。此时再打开客户端，问题基本只会出在客户端填错字段或它的请求格式不支持。</p>"""),
        ("which-guide", "按你遇到的问题选下一篇", cards),
    ]
    faq = [
        ("为什么同样的站点，别人能用我不能用？", "先确认三件事：你的 Key 是否绑定了可用分组、模型 ID 是否和你填的完全一致、你的网络是否能访问站点域名。客户端版本过旧也可能导致请求格式不兼容。"),
        ("中转站的 Base URL 需要结尾加斜杠吗？", "大多数客户端会自己拼接路径，结尾多一个斜杠就可能变成双斜杠导致 404。以站点文档给的写法为准，不要自己补。"),
    ]
    return page(
        "/guides/",
        "AI 中转站接入指南：Base URL、密钥与报错排查（2026）",
        "把中转站接进 Claude Code、Codex、Cursor 或自己的脚本：三样必备信息、一条 curl 验证命令、Base URL 的正确写法，以及 401/404/429 的排查顺序。",
        "AI 中转站接入指南",
        "接不上的原因通常只有三种：地址写错、密钥无效、模型 ID 不对。这几页按这个顺序把每种情况拆开讲清楚，你照着排查就行。",
        sections, faq,
        [(f"/guides/{p.split('/')[2]}/", t) for p, t, _ in GUIDE_CARDS] + [("/stations/", "中转站推荐榜")],
    )


def base_url_page():
    sections = [
        ("why", "Base URL 不是“站点首页”，而是接口根路径", """
        <p>很多人第一反应是把站点首页地址填进去，例如 <code>https://api.example.com</code>，结果一直 404。原因是客户端会在这串地址后面自己拼路径：OpenAI 兼容客户端拼 <code>/chat/completions</code>，Anthropic 原生客户端拼 <code>/v1/messages</code>。</p>
        <p>所以 Base URL 要填到“客户端要拼的那一段之前”。绝大多数站点给的是 <code>https://站点域名/v1</code>。</p>"""),
        ("table", "常见客户端填在哪", """
        <table>
          <thead><tr><th>客户端</th><th>填 Base URL 的位置</th><th>典型值</th></tr></thead>
          <tbody>
            <tr><td>Cherry Studio / ChatBox 等桌面客户端</td><td>设置 → 模型服务 → API 地址</td><td><code>https://站点域名/v1</code></td></tr>
            <tr><td>Cursor / Cline / Continue</td><td>自定义 OpenAI Base URL</td><td><code>https://站点域名/v1</code></td></tr>
            <tr><td>OpenAI SDK（Python / Node）</td><td><code>base_url</code> 参数</td><td><code>https://站点域名/v1</code></td></tr>
            <tr><td>Anthropic SDK</td><td><code>base_url</code> 参数</td><td><code>https://站点域名</code>（SDK 自带 <code>/v1</code>）</td></tr>
            <tr><td>Claude Code</td><td>环境变量 <code>ANTHROPIC_BASE_URL</code></td><td><code>https://站点域名</code></td></tr>
          </tbody>
        </table>
        <p>最后一行是最容易错的：Anthropic 的 SDK 和官方 CLI 会自己补 <code>/v1</code>，你再多写一次就变成 <code>/v1/v1/messages</code>。</p>"""),
        ("sync", "同一站点的两种协议地址可能不一样", """
        <p>不少中转站同时提供两套接口：OpenAI 兼容（<code>/v1/chat/completions</code>）和 Anthropic 原生（<code>/v1/messages</code>）。有的站点两者是同一域名，有的会分到不同子路径，例如 <code>/anthropic</code> 或 <code>/claude</code>。</p>
        <p>判断办法只有一条：看站点文档里写的完整示例，然后拿它去 curl 一次。文档写什么就填什么，不要按别的站点的习惯类推。</p>"""),
        ("check", "三步确认填对了", """
        <ol>
          <li>浏览器直接打开 <code>Base URL</code> 加上 <code>/models</code>（部分站点支持），能返回 JSON 说明路径存在。</li>
          <li>用 curl 发一次最小请求，看是 200、401 还是 404。</li>
          <li>把请求贴进客户端，如果客户端失败而 curl 成功，问题在客户端：多半是它自动加了路径，或者需要单独填“模型名称”。</li>
        </ol>"""),
    ]
    faq = [
        ("填了 /v1 还是 404，怎么办？", "把 /v1 去掉再试一次。有些站点把版本前缀做在服务端，客户端再拼一次就重复了。两种写法各试一次，能通的那个就是对的。"),
        ("站点给了个 /v1/chat/completions 完整地址，该填吗？", "不该。Base URL 只填到版本路径为止，把 /chat/completions 留空给客户端自己拼，否则请求会变成 /chat/completions/chat/completions。"),
    ]
    return page(
        "/guides/base-url/",
        "中转站 Base URL 怎么填：/v1 加不加、斜杠要不要（2026）",
        "Base URL 填错是 404 的第一原因。这篇给出口径：OpenAI 兼容与 Anthropic 原生各自的正确写法、常见客户端的填写位置，以及三步确认方法。",
        "中转站 Base URL 怎么填",
        "客户端会在你填的地址后面自己拼接路径。填多一段就 404，填少一段也 404——这篇把该填到哪一段讲清楚。",
        sections, faq,
        [("/guides/", "接入指南首页"), ("/guides/errors/", "401 / 404 / 429 排查表"), ("/stations/", "中转站推荐榜")],
    )


def errors_page():
    rows = [
        ("401", "密钥无效、格式不对、被禁用或额度用尽",
         "用 curl 直接请求，确认 <code>Authorization: Bearer KEY</code> 还是 <code>x-api-key: KEY</code>；到站点后台看密钥状态和余额",
         "换一个新生成的 Key；注意 OpenAI 协议用 Bearer，Anthropic 协议用 x-api-key"),
        ("403", "分组或模型权限不足，或来源被限制",
         "确认密钥绑定的分组是否包含该模型；确认没有开 IP 白名单",
         "改用有权限的分组，或联系站点开通"),
        ("404", "路径不对，或模型 ID 不存在",
         "把 Base URL 与模型 ID 分别和站点文档逐字比对",
         "去掉多余的 /v1；模型 ID 用站点目录里的完整名字"),
        ("400", "参数不被接受：max_tokens 越界、消息格式不符、工具定义不合法",
         "用最小请求体排除；逐步加回参数",
         "按站点支持的协议调整参数；部分站点不支持某些新字段"),
        ("429", "触发速率、并发或余额限制",
         "看返回头里的重试时间；降低并发后复测",
         "加退避重试；确认余额；必要时换分组"),
        ("500 / 502 / 504", "上游故障或网关超时",
         "同一模型换时段复测，记录请求 ID",
         "准备备用线路；长输出任务适当降低 max_tokens"),
    ]
    table = "<table><thead><tr><th>状态码</th><th>常见原因</th><th>怎么验证</th><th>怎么处理</th></tr></thead><tbody>" + "".join(
        f"<tr><td><code>{code}</code></td><td>{cause}</td><td>{verify}</td><td>{fix}</td></tr>"
        for code, cause, verify, fix in rows
    ) + "</tbody></table>"
    sections = [
        ("order", "先分清是“站点问题”还是“你这边的问题”", """
        <p>排查顺序固定成三步，可以少走很多弯路：</p>
        <ol>
          <li><strong>curl 能不能通</strong>。能通，说明站点、密钥、模型都对，问题在客户端。</li>
          <li><strong>换一个模型 ID 能不能通</strong>。能通，说明是那个模型或分组的问题，而不是整站故障。</li>
          <li><strong>换个时间能不能通</strong>。只在晚高峰失败，通常是并发或上游限流。</li>
        </ol>"""),
        ("codes", "按状态码对照", table),
        ("tips", "几个容易踩的细节", """
        <ul>
          <li><strong>401 不一定是 Key 错了</strong>：可能是复制时带了空格，或者密钥所在的“分组”被停用。</li>
          <li><strong>429 不一定是请求太快</strong>：余额不足、并发打满、上游临时限额都会返回 429。</li>
          <li><strong>请求 ID 要留着</strong>：多数站点支持用请求 ID 查日志，这是唯一能让客服快速定位的凭证。</li>
          <li><strong>不要在公开群里贴完整 Key 和完整报错</strong>：报错里常带请求头，贴出来等于把 Key 送人。</li>
        </ul>
        <div class="callout"><strong>先小额、后加量</strong>：任何排查都建议在最小充值额度下进行，确认稳定后再考虑增加用量。</div>"""),
    ]
    faq = [
        ("401 和 403 有什么区别？", "401 是“身份不被认可”，通常是密钥本身无效或格式不对；403 是“身份认了但不允许”，通常是分组权限、模型权限或来源限制。前者换 Key，后者看权限设置。"),
        ("429 一直不退，是不是站点限流了？", "先把并发降到 1 再试一次。如果单请求仍然 429，看返回头里的重试时间；仍不恢复就联系站点，可能是余额或上游额度的问题。"),
    ]
    return page(
        "/guides/errors/",
        "中转站报错排查：401、404、429 分别先查什么（2026）",
        "按状态码定位中转站故障：401 查密钥与鉴权格式，404 查 Base URL 与模型 ID，429 查并发、余额与上游限流，附三步排查顺序和对照表。",
        "中转站 401 / 404 / 429 排查表",
        "报错信息通常只说“失败”，不说失败在哪。这张表按状态码把原因、验证方法和处理动作列清楚。",
        sections, faq,
        [("/guides/", "接入指南首页"), ("/guides/base-url/", "Base URL 怎么填"), ("/guides/key-safety/", "密钥与额度管理")],
    )


def claude_code_page():
    sections = [
        ("why", "Claude Code 要求的是 Anthropic 协议，不是 OpenAI 兼容", """
        <p>Claude Code 由 Anthropic 官方发布，它调用的是 <code>/v1/messages</code> 这条原生接口，并且依赖流式输出、工具调用和较长的上下文。<strong>只做了 OpenAI 兼容转发的中转站接不上 Claude Code</strong>——这不是配置问题，是协议不匹配。</p>
        <p>选站时先确认站点明确写了“支持 Claude Code”或“Anthropic 原生协议”，再去配置。</p>"""),
        ("env", "三个环境变量", """
        <pre><code>export ANTHROPIC_BASE_URL="https://你的站点"
export ANTHROPIC_AUTH_TOKEN="你的Key"
export ANTHROPIC_MODEL="站点目录里的模型ID"</code></pre>
        <ul>
          <li><code>ANTHROPIC_BASE_URL</code> 一般填到域名，不要带 <code>/v1</code>，客户端会自己拼。</li>
          <li><code>ANTHROPIC_AUTH_TOKEN</code> 用站点生成的 Key；部分站点要求用 <code>ANTHROPIC_API_KEY</code>，以站点文档为准。</li>
          <li><code>ANTHROPIC_MODEL</code> 写站点目录里的完整模型名，写错会直接 404。</li>
        </ul>
        <p>不想污染全局环境，可以写进项目目录的 <code>.env</code>，或用 <code>env</code> 前缀只对一次会话生效。</p>"""),
        ("verify", "验证是否真的接上了", """
        <ol>
          <li>先 curl <code>/v1/messages</code>，确认 200。这一步不通，先不要动客户端。</li>
          <li>启动 Claude Code，发一个需要读文件的小任务，观察是否有流式输出。</li>
          <li>用一个中等长度的代码文件让它改一处，确认工具调用正常——只回文字、不调用工具，通常意味着站点转发不完整。</li>
        </ol>
        <div class="callout"><strong>长会话更吃稳定性</strong>：Claude Code 单次会话 token 消耗大，一次中断往往要重来。选站时优先看在线率，其次才是延迟。</div>"""),
    ]
    faq = [
        ("Claude Code 报 404 /v1/messages，是什么问题？", "多数是 Base URL 多了或少了 /v1。Claude Code 会自己拼 /v1/messages，所以环境变量只填到域名。也可能是站点根本没有实现这条接口。"),
        ("能用 OpenAI 兼容地址跑 Claude Code 吗？", "不能。Claude Code 走 Anthropic 原生协议，需要站点提供 /v1/messages。只有 OpenAI 兼容转发的站点，需要换成支持 Claude Code 的站点。"),
    ]
    return page(
        "/guides/claude-code/",
        "Claude Code 接中转站：环境变量、模型 ID 与 404 排查（2026）",
        "Claude Code 走 Anthropic 原生协议，用 ANTHROPIC_BASE_URL、ANTHROPIC_AUTH_TOKEN、ANTHROPIC_MODEL 三个变量接入中转站，附验证步骤与常见 404 原因。",
        "Claude Code 接中转站怎么配",
        "三个环境变量就能接上，但填错任何一个都会报错。这篇按“先 curl、再客户端”的顺序给出可验证的配置。",
        sections, faq,
        [("/guides/", "接入指南首页"), ("/guides/errors/", "401 / 404 / 429 排查表"), ("/guides/codex/", "Codex 客户端配置")],
    )


def codex_page():
    sections = [
        ("what", "Codex 客户端用的是 OpenAI 兼容协议", """
        <p>Codex 系列的客户端与 CLI 走 OpenAI 兼容接口（<code>/v1/chat/completions</code> 或 Responses API）。接中转站的思路和接任意 OpenAI 兼容服务一样：改 Base URL、换 Key、填对模型 ID。</p>"""),
        ("config", "配置项", """
        <pre><code>BASE_URL=https://你的站点/v1
API_KEY=你的Key
MODEL=站点目录里的完整模型ID</code></pre>
        <p>模型 ID 必须以站点目录为准。同一个模型在不同站点可能叫 <code>gpt-5.5</code>、<code>gpt-5-5</code> 或带前缀的名字，猜错就是 404。</p>
        <p>如果客户端提供“接口类型”选项，选 OpenAI 兼容；如果提供“是否支持 Responses API”，按站点文档选，选错会返回 400。</p>"""),
        ("verify", "三步验证", """
        <ol>
          <li>curl 一次 <code>/v1/chat/completions</code>，确认 200。</li>
          <li>在客户端里发一个短请求，确认有返回。</li>
          <li>让它读一个多文件的小仓库并改一处，确认工具调用链完整——这一步能暴露只做了文本转发的站点。</li>
        </ol>"""),
        ("choose", "编程场景选站看什么", """
        <p>编程任务的请求长、来回多，对下面三项最敏感：</p>
        <ul>
          <li><strong>在线率</strong>：断一次就要重跑整段上下文。</li>
          <li><strong>缓存</strong>：支持缓存写入与命中的站点，长会话的实际花费会低很多。</li>
          <li><strong>工具调用</strong>：只回文字不调工具的站点，在 Agent 场景里基本不可用。</li>
        </ul>"""),
    ]
    faq = [
        ("Codex 客户端提示 model not found 怎么办？", "模型 ID 和站点目录不一致。复制站点文档里的完整名字，包括版本号和连字符的写法。"),
        ("为什么同一个 Key 在别的客户端能用，这里不行？", "多半是接口类型选错：有的站点只实现了 Chat Completions，没实现 Responses API。把客户端里的接口类型切换成 Chat Completions 再试。"),
    ]
    return page(
        "/guides/codex/",
        "Codex 客户端接中转站：Base URL、模型 ID 与验证步骤（2026）",
        "Codex 客户端走 OpenAI 兼容协议，配置 Base URL、Key 和模型 ID 即可接入中转站；附三步验证方法与编程场景的选站重点。",
        "Codex 客户端怎么接中转站",
        "改地址、换 Key、填对模型 ID。三步验证完再决定要不要长期用。",
        sections, faq,
        [("/guides/", "接入指南首页"), ("/guides/base-url/", "Base URL 怎么填"), ("/guides/errors/", "报错排查表")],
    )


def key_page():
    sections = [
        ("scope", "一个项目一把 Key", """
        <p>中转站的 Key 通常可以绑定不同分组和额度。给每个项目单独发一把，好处是：某个项目被滥用时能立刻停掉，不用影响其他项目；用量账单也能分清是谁花的。</p>"""),
        ("limit", "把额度上限写进配置", """
        <p>大多数面板支持给单把 Key 设置额度上限、可用模型和过期时间。把这些打开，比事后查账单有用得多。</p>
        <ul>
          <li>给测试用的 Key 设很低的额度，跑通再说。</li>
          <li>生产用的 Key 限制可用模型范围，避免误调用昂贵模型。</li>
          <li>临时给同事用的 Key 设过期时间。</li>
        </ul>"""),
        ("leak", "泄露之后先做什么", """
        <ol>
          <li>立刻在站点后台禁用这把 Key，而不是先改代码——禁用是即时的。</li>
          <li>查用量明细，看有没有异常模型或异常时段的调用。</li>
          <li>重新生成新 Key，更新部署配置。</li>
          <li>检查日志和截图里有没有留下完整 Key，清理掉。</li>
        </ol>
        <div class="callout"><strong>不要在公开群里贴完整报错</strong>：请求头里的 Authorization 会一起贴出去，等于公开密钥。</div>"""),
        ("rotate", "定期轮换不是形式", """
        <p>把 Key 当成密码管理：换人、换机器、怀疑泄露时都换一次。轮换成本很低，泄露成本很高。</p>"""),
    ]
    faq = [
        ("中转站会看到我的请求内容吗？", "会。请求要经过站点网关再转发给上游，所以按“站点可能接触请求与响应内容”来评估。敏感数据先脱敏，关键业务优先官方 API。"),
        ("余额能退吗？", "各站规则不同，多数不支持随时提现。按近期用量充值，不囤大额余额，是最省心的做法。"),
    ]
    return page(
        "/guides/key-safety/",
        "中转站密钥与额度管理：按项目发 Key、限额与泄露处理（2026）",
        "中转站 Key 怎么管：一个项目一把 Key、给测试 Key 设低额度、限制可用模型、泄露后先禁用再排查，以及为什么不要囤大额余额。",
        "中转站密钥与额度管理",
        "Key 泄露的代价是余额，管理的成本只是多建几把 Key。这几条能省掉大部分麻烦。",
        sections, faq,
        [("/guides/", "接入指南首页"), ("/guides/errors/", "报错排查表"), ("/stations/", "中转站推荐榜")],
    )


PAGES = [
    ("guides", hub()),
    ("guides/base-url", base_url_page()),
    ("guides/errors", errors_page()),
    ("guides/claude-code", claude_code_page()),
    ("guides/codex", codex_page()),
    ("guides/key-safety", key_page()),
]

for slug, content in PAGES:
    target = ROOT / slug / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print(f"写入 {target.relative_to(ROOT)}")
print(f"共 {len(PAGES)} 个接入指南页面")
