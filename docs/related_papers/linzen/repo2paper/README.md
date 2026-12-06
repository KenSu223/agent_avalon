# 只看仓库能不能写出 Linzen 那样的论文（实验记录，2026-12-02）

目的：练习"看到一个 GitHub 仓库，就写出一篇顶会论文"，并找出只看仓库写会在哪里偏离真实论文。合成的经验在 [PLAYBOOK.md](PLAYBOOK.md)，写给 Claude 以后照着做。

## 做法

三个上下文干净的 agent，每个只拿到一个仓库和目标会议，分两步：

1. **写**：只读仓库，写一篇完整论文，用 Tectonic 编译成 PDF。不能上网，不运行仓库里的代码。能从仓库文件算出来的数字可以用，算不出来的一律用红色占位符 `\PH{}` 标出。交稿后草稿冻结，用校验值确认之后没被改过。
2. **对比**：把真实论文给它，写 `COMPARISON.md`。内容包括：逐项对比；给每处差异归因（A 仓库里没有，B 仓库里有但没用好，C 原文写法更好，D 草稿不差或更好）；说明"认出论文"带来的影响；归纳经验；列出仓库能给什么、什么必须问作者。

给 agent 的仓库做过处理：

- 从各仓库 GitHub 默认分支克隆，去掉 git 历史。克隆时的 HEAD：hans `7299f6f`，LM_syneval `edb7378`，morcela `1897ab5`。
- README 里的论文标题、摘要、链接、引用信息，以及"见论文第 X 节"这类话都删掉了。做法见 `redact_readmes.py`。
- HANS 仓库里的 `berts_of_a_feather/` 删掉了。它是 2020 年另一篇论文的数据。
- 三个工作区放在项目外的临时目录，agent 看不到我们的 FRAMING.md 和真实论文。

## 结果

| | HANS | LM_syneval | MORCELA |
|---|---|---|---|
| 目标会议 | ACL 2019 长文 | EMNLP 2018 长文 | NAACL 2025 长文 |
| 草稿标题 | Same Words, Different Meaning | Chance by Design | How Much Should We Correct for Length and Frequency? |
| 真实标题 | Right for the Wrong Reasons | Targeted Syntactic Evaluation of Language Models | What Goes Into a LM Acceptability Judgment? |
| 草稿正文用了 | 8 / 8 页 | 约 7.3 / 8 页 | 约 6.8 / 8 页 |
| 占位符 | 23 个 | 89 个，另有 2 个图框 | 81 个，另有 3 个图框、1 个表框 |
| 认出了论文 | 是 | 是 | 是 |
| 最大的差距 | 仓库里没有的迁移实验和人类研究，在原文占约 29% | 原文的分条件案例研究和按词的分析，仓库的分析脚本本来就能做，草稿没安排 | 原文用约 12% 篇幅做机制分析，摘要最后一句就来自这里；这部分代码不在仓库里 |

三个 agent 都认出了自己那篇论文。所以经验只从"认出了也没能弥补的差异"里取，相似之处不算数。

## 文件

- `PLAYBOOK.md`：合成的经验。
- `<case>/draft/`：草稿，包括 `main.tex`、`main.pdf`、`NOTES.md`（写作决定和自报的认出情况）。
- `<case>/scripts/`：agent 从仓库数据算数用的脚本。
- `<case>/COMPARISON.md`：和真实论文的对比。
- 真实论文 PDF 在 `../pdf/`：A2 是 HANS，A1 是 LM_syneval，A7 是 MORCELA。
