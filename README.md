# AI 推荐

使用 Python 3.12，无需第三方库。首次构建需设置环境变量 `EXPORT_DATA_API_KEY`（只填密钥，不含 `Bearer ` 前缀），运行 `python3 scripts/fetch_source.py`。脚本自动创建 `data/`，从禾维 AI 同步站点目录；失败或快照回退时不覆盖已有文件。已有 `data/source-data.json` 可离线构建，无需密钥。

```sh
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/build_pages.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

只预览 `dist/`。首页原文维护在根目录 `index.html`，保留 `PICKS_START/END` 和两处 `DATE_START/END` 标记；榜单和精选卡片改 `scripts/build_stations.py`。指南在 `scripts/build_guides.py` 修改后运行该脚本更新 `guides/`，随源文件一并保存。样式、图标改 `assets/`；新增静态资源需同步更新 `scripts/build_pages.py` 的白名单。每日构建仅在 `dist/` 生成首页、榜单、sitemap 和 llms.txt，不回写仓库。不要提交 `data/`、JSON 快照或 `dist/`。

在 Settings → Secrets and variables → Actions 添加 `EXPORT_DATA_API_KEY`，只有下载步骤接收密钥。Settings → Pages 选择 **GitHub Actions**，允许 `main` 部署到 `github-pages`。IndexNow 沿用已有公开验证文件，无需额外 Secret 或个人令牌。

每天北京时间 09:05、13:05、17:05、21:05、推送到 `main` 或在 `main` 手动运行 Daily data update 时，Actions 从零同步、检查 Git 索引和发布目录，只上传通过校验的 `dist/`。部署成功后读取线上 sitemap 通知 IndexNow；通知失败不影响站点发布。
