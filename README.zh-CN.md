# Taxonomy PDF Harvest

这是一个**通用 agent skill 包**，用于为分类学、生物多样性、新物种、动物分类、植物分类等方向的文献任务收集合法可访问的学术 PDF 和元数据。

它不绑定任何特定 agent 平台。只要 agent 或人工操作者能够读取本地文件、运行 Python、管理输出文件夹，就可以使用这个 skill。

## 它能做什么

- 检索开放学术元数据来源：OpenAlex、Crossref、Europe PMC。
- 按 DOI 或标准化标题对记录去重。
- 输出可复用的元数据文件：`records.csv`、`doi_list.txt`、`summary.json`。
- 只从开放元数据记录、公开落地页或可选 Unpaywall 查询暴露的候选 PDF URL 下载 PDF。
- 保存前校验 PDF 文件头，避免把 HTML 错误页当成 PDF。
- 通过 `download_manifest.csv` 支持可恢复的下载流程。

## 它不会做什么

- 不使用 Sci-Hub、LibGen、付费墙绕过、验证码绕过或登录态网页抓取。
- 不保证所有 open-access PDF 都可以再分发。分享下载到的 PDF 前，应检查每篇文章的具体许可证。
- 仓库不包含采集到的 PDF 或生成的运行输出。

## 仓库结构

```text
taxonomy-pdf-harvest/
├── AGENT.md
├── SKILL.md
├── scripts/
│   └── oa_pdf_harvester.py
└── references/
    └── query_patterns.md
```

## 快速开始

先检索元数据：

```powershell
python ".\scripts\oa_pdf_harvester.py" `
  --query "Tephritidae sp. nov." `
  --query "Tephritidae new species" `
  --query "Tephritidae taxonomic revision" `
  --output ".\runs\tephritidae_search" `
  --max-results 2000 `
  --search-only
```

再从保存的 `records.csv` 下载 PDF：

```powershell
python ".\scripts\oa_pdf_harvester.py" `
  --records-input ".\runs\tephritidae_search\records.csv" `
  --output ".\runs\tephritidae_pdf_2020_2026" `
  --year-from 2020 `
  --year-to 2026 `
  --sort recent `
  --candidate-only `
  --resume `
  --timeout 10 `
  --delay 0.1
```

完整工作流见 [AGENT.md](AGENT.md)。分类群检索词扩展方式见 [references/query_patterns.md](references/query_patterns.md)。

## 可选 Unpaywall 查询

当记录有 DOI 但候选 PDF URL 较少时，可以启用 Unpaywall。Unpaywall API 需要提供 email：

```powershell
python ".\scripts\oa_pdf_harvester.py" `
  --records-input ".\runs\tephritidae_search\records.csv" `
  --output ".\runs\tephritidae_unpaywall_fill" `
  --email "name@example.com" `
  --use-unpaywall `
  --unpaywall-missing-only `
  --candidate-only `
  --resume
```

## 合法与合规使用

请只把这个包用于合法访问开放学术材料。使用时应遵守出版社条款、API 条款、适用的 robots 规则，以及文章级许可证。

不要把下载到的 PDF、私有凭据、本地 agent 状态或生成的采集输出提交到仓库。

## 许可证

MIT License。详见 [LICENSE](LICENSE)。
