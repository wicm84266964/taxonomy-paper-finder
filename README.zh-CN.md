# Taxonomy Paper Finder

这是一个面向分类学研究的统一文献 Skill，覆盖近期发现、智能复核、每日推荐、主题批量检索和合法开放 PDF 获取。

## 主要能力

- 从 arXiv、bioRxiv 和 PubMed 获取近期候选文献。
- 通过 OpenAlex、Crossref 和 Europe PMC 批量检索分类学元数据。
- 由智能体阅读证据并决定 shortlist、watchlist、reject 和 deep-read。
- 输出结构化复核报告以及 JSON、Markdown、HTML 摘要。
- 只把已选择的 primary、shortlist 或 deep-read 文献交给下载模块。
- 按 DOI 或标准化标题去重，校验 PDF 文件头，并通过 `download_manifest.csv` 断点续传。

## 每日推荐流程

```powershell
python scripts\fetch_candidates.py
python scripts\validate_report.py --report "<screening-report.json>"
python scripts\export_digest.py --report "<screening-report.json>"
```

人工或智能体确认后，再获取重点文献：

```powershell
python scripts\bridge_to_harvest.py `
  --report "<screening-report.json>" `
  --output "runs\selected" `
  --selection deep-reads
python scripts\oa_pdf_harvester.py `
  --records-input "runs\selected\records.csv" `
  --output "runs\selected" `
  --candidate-only --resume
```

默认只交接 deep-read 文献，避免每天自动下载全部候选。

## 主题批量检索

```powershell
python scripts\oa_pdf_harvester.py `
  --query "Tephritidae sp. nov." `
  --query "Tephritidae taxonomic revision" `
  --output "runs\tephritidae" `
  --max-results 2000 `
  --search-only
```

## 推荐边界

- 主要推荐理想数量约 5 篇。
- shortlist 最多 8 篇。
- deep-read 最多 3 篇。
- 不为凑数量保留低质量文献。
- 脚本只负责抓取、转换、验证和导出；最终判断由智能体基于实际证据完成。

## 合法与数据安全

只使用开放元数据和合法暴露的 PDF 地址。不使用 Sci-Hub、LibGen、付费墙绕过、验证码绕过或登录态抓取。下载文件仍受文章级许可证约束，未确认许可证前不要再分发。

不要把 PDF、运行输出、下载清单、本地凭据或 Agent 状态提交到仓库。

## 许可证

MIT License，详见 [LICENSE](LICENSE)。
