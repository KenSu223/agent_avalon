# 四种写作 skill 改同一份稿子：对比报告

日期：2026-11-07。基线：`../paper_v2/`（commit d59452d 的正文）。四个会话各改一份逐字节相同的副本，任务书相同，只有"允许用哪个 skill"不同。本报告由主会话在四个会话结束后独立核验后写成；页数、编译状态、文件一致性都是重新算过的，不是照抄各会话的汇报。

| 代号 | 目录 | 方法论 | 会话 |
|---|---|---|---|
| A | `emami/` | `emami-acl-writing` | Revise draft A |
| B | `rpc/` | `research-paper-composition` | Revise draft B |
| C | `supervisor/` | Supervisor-Skills 链：`tech-paper-template` → `intro-drafter` → `paper-writer` → `paper-polish` → `pre-submission-reviewer` | Revise draft C |
| D | `mlpw/` | `ml-paper-writing`（Orchestra 20-ml-paper-writing） | Revise draft D |

成品：每个目录下的 `main.pdf` 和 `REVISION_NOTES.md`。

## 1. 硬性检查（全部通过，四个版本无区别）

| 检查项 | A emami | B rpc | C supervisor | D mlpw |
|---|---|---|---|---|
| 用 tectonic 重新编译 | 通过 | 通过 | 通过 | 通过 |
| overfull box / undefined ref | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 正文页数（Limitations 起始页） | 8（第 9 页） | 8（第 9 页） | 8（第 9 页） | 8（第 9 页） |
| 总页数 | 13 | 13 | 13 | 14 |
| numbers.tex / fig_*.tex / make_*.py / main.tex 与基线逐字节一致 | 是 | 是 | 是 | 是 |
| tab_*.tex 改动 | 无 | 无 | 无 | 只改了三个 caption 的文字，数值未动（已逐行 diff 核对） |
| 正文中新出现的手打数字 | 只有模型名、判定阈值等设计参数 | 同左 | 同左 | 同左 |
| 只碰了自己的目录；未 commit | 是 | 是 | 是 | 是 |
| 实际加载的 skill（按会话记录检索） | 仅 emami-acl-writing | 仅 research-paper-composition | 恰好那五个，顺序正确 | 仅 ml-paper-writing |
| 禁用 skill（humanizer、paper-write、kill-argument、citation-audit、paper-claim-audit 等） | 未加载 | 未加载 | 未加载 | 未加载 |
| 参考文献改动 | 100-LongBench 改为 Findings of ACL 2025；新增 PFaithBench | 同左 | 同左 | 同左，另把第一作者改为 Anthology 的 "Van Yang" |
| 过程 | 一次跑完 | 中途撞到 5 小时用量上限，续跑后完成 | 同 B | 一次跑完 |

说明：四个版本的参考文献改动完全一样，说明这两处来自评审文档的提示，不是 skill 的差异。D 的三处 caption 改动是允许的（任务书允许改 caption 文字），而且把"选项固定 C 在前"的限定写进了 step4 表的 caption，是把限定放到离数字最近的地方，属加分项。

## 2. 改动幅度

"保留比例" = 原稿词语在新稿中按顺序匹配到的比例（difflib，按词）。越低说明重写越彻底。

| 章节 | A emami | B rpc | C supervisor | D mlpw |
|---|---|---|---|---|
| abstract | 68% | 67% | 83% | 54% |
| intro | 68% | 51% | **34%** | 63% |
| related | 58% | 41% | 56% | 61% |
| formulation | 51% | 66% | 59% | 68% |
| procedure | 65% | 74% | 83% | **93%** |
| audit | 68% | 71% | 69% | 83% |
| controlled | 57% | 58% | 55% | 59% |
| discussion | 44% | **38%** | 65% | 71% |
| limitations | 84% | 54% | 77% | 82% |
| 全文 | 67% | 65% | 66% | 74% |

| 篇幅（词） | 基线 | A | B | C | D |
|---|---|---|---|---|---|
| 正文（§1–§7） | 4552 | 4620 | 4607 | 4616 | 4517 |
| Limitations | 281 | 464 | 481 | 466 | 538 |
| Appendix | 746 | 1169 | 1274 | 1392 | **1813** |
| REVISION_NOTES | — | 4444 | 4819 | **7061** | 5827 |

四个版本都把评审要求的限定塞进正文后超了约一页，再把东西挪到附录来压回 8 页。挪动的内容高度一致：PCS 校准图、abstention 散点图、弱压缩模型结果、失败的中性对照、64k 触发检查、假设表。C 挪得最多，正文变得最依赖指针；D 把附录拆成 11 节，最细。

## 3. 对评审"必须改正"清单的覆盖

按 `docs/reviews/2026-11-07/project_overview_fact_check.md` 的 14 条必改项和 11-06 评审的要点，用短语检索加人工核对。数字是正文中出现次数。

| 必改项 | A | B | C | D |
|---|---|---|---|---|
| 阅读成功率改为系统相关的 p_si | 6 | 6 | 5 | 6 |
| 分解式写成描述性而非因果 | 有 | 有（措辞不同） | 有 | 有（措辞不同） |
| 先验 = 预训练+后训练+prompt，不单指预训练 | 2 | 2 | 1 | 2 |
| 强制作答只是降低、未消除拒答 | 4 | 1 | 2 | 1 |
| "driven by"（应删） | 0 | 0 | **1（abstract 仍保留）** | 0 |
| "abstention, not memory, explains most"（应软化） | 已改为 track | 已改 | **仍在 intro 贡献 3** | **仍在 intro 贡献 3** |
| H2 结果写成"区间含零/不支持"而非"没有" | 4 | 2 | 3 | 3 |
| 抗先验定义为经验性的 | 1 | 1 | 1 | 3 |
| "ground truth" 改为 judge-coded | 0 | 1（否定句，"not ground truth"） | 0 | 0 |
| PCS 是 forced accuracy 的仿射变换、不能重排 | affine | affine | affine ×2 | "rescales ... cannot change a ranking" |
| 2·Acc−1 固定修正与 PCS 一样好 | 有 | 有 | 有 | 有 |
| 删除不是普遍不看先验：报告 3/4 等价、中性改写不定、LlamaIndex/Llama 例外 | 有 | 有 | 有 | 有，但保留了 "largely blind to the prior in the tested rewrite systems" |
| 跨家族是 432 对而非 504 | 4 | 3 | 4 | 5 |
| QA1 是 11 个系统 | 有 | 有 | 有 | **无** |
| 选项固定 C 在前 + 待跑的 order-balanced re-probe | 12 | 13 | 13 | 11（含表 caption） |
| 过期的 "150-item 人工验证" 句 | 已重写 | 已重写 | 已重写 | 已重写 |
| "stale memory" 机制改成答案不对称 | 有 | 有 | 有 | 有（附录仍提 stale memory，作为待做分析） |
| Ethics 的 "false general facts" | 已删 | 已删 | 已删 | 已删 |
| 评判模型点名 | 有 | 有 | 有 | 有 |
| 结论限定在 "tested regime" | 1 | 4 | 2 | 2 |
| 安全框架词、em-dash | 0 | 0 | 0 | 0 |

另一处需要你裁决的分歧：C 把"审计了四个基准"改成"三个"，理由是 PrefEval 没有 closed-book 对照、Table 1 只列三个；A、B、D 都保留"四个"。STATUS 第 5 阶段记录 PrefEval 的 7%，所以两种说法各有依据，要看最终表里有没有 PrefEval。

## 4. 各版本的风格指纹（读了 abstract、intro、discussion、limitations 后的判断）

**A `emami-acl-writing`。** 保留原稿骨架（贡献 bullets 带章节指针、结果按 finding 小标题），改动集中在论断强度：intro 加了一句立场（"a correct answer counts as evidence of memory only when the reader could not have produced it without the delivered evidence"）和 prior 的操作性定义；贡献 2 明说哪些组件是继承的；discussion 改成"Conclusion and recommendations"并加了一段结论。是唯一一个把 abstract 的受控研究规模改成 432（跨家族子集）而不再提 504 的版本，也是唯一指出评判 prompt 同样 C 在前、re-probe 不会改它的版本。"provisional" 标记用得最明确。最像 ACL 常见结构，改得最稳。

**B `research-paper-composition`。** 风格最鲜明的两点都来自 skill 规则：intro 不含任何实验数字和发现（Aider 0%/97% 的例子被移到 §6），贡献写成一段紧凑的编号段落；discussion 改名"What the evidence establishes"，开头先摆三个对自己不利的结果（H2 不成立、中性对照失败、固定修正和 PCS 一样好），再说站得住的是什么。这是四版里对审稿人最坦诚的框架。Claim 改动表最长（39 行），自评最直白，包括"skill 驱动的选择审稿人可能不喜欢"（intro 没有抓人的数字；Procedure 把方法步骤和验证结果混在一起）。

**C Supervisor 链。** intro 重写最彻底（只保留 34% 原文，824 词，最长），完全按 tech-paper-template 的流程走：背景 → 三个缺口 → 目标 → 三个障碍各配一个模块 → 四条贡献。链条清楚，但读起来像方法论文模板，偏长偏公式化；好处是 intro 里直接写明"we do not claim to remove the prior exactly: ... affine transformation"。副产品最值钱：骨架表和自洽检查找出的 17 条不一致（5 CRITICAL、8 MAJOR、4 MINOR，每条标了来源评审），以及 pre-submission-reviewer 的五维审计（修前 0 CRITICAL / 3 MAJOR，自评 8/10）；还派了一个干净上下文的子代理重新核了全部 41 条参考文献。缺点：abstract 仍有 "driven by"，intro 仍有 "explains most"，说明 paper-polish 和 pre-submission-reviewer 都没抓到这两处评审明确要软化的句子；正文被挪空得最多。

**D `ml-paper-writing`。** 改动最轻（保留 74%，procedure 几乎没动），abstract 按五句公式重写、以 "We introduce PCME" 开头，更像 ML 会议腔。独有的加分：把限定写进表 caption；逐条重新核验了全部参考文献并修正了 100-LongBench 的第一作者；Limitations 最长，明确写了 T=1 测先验、T=0 打分的不匹配和"不支持任何关于持续学习的论断"。缺点：保留了 "abstention, not memory, explains most" 和 "largely blind to the prior"（虽加了 "in the tested rewrite systems"），QA1 是 11 个系统这点没写进去。

## 5. 四版共同的结论

- 真正改变论断的内容几乎都来自三份评审文档，四个版本的改法高度趋同（同样的参考文献改动、同样的附录挪动、同样的判定模型点名、同样的 C-first 披露）。skill 的差异主要体现在结构和腔调，不在科学内容。
- 四个版本都把"order-balanced re-probe 没跑"列为最大的科学风险，都承认判定一致率、固定修正的 MAE、强制协议下的残余拒答率没有宏，只能定性描述。要补这些数字必须扩展 `make_numbers.py`，这是任务书禁止的。
- 四个版本的正文都正好 8 页，没有任何余量。

## 6. 我的推荐（基于 abstract / intro / discussion / limitations 的阅读加客观检查，没有逐字读完四版的 §3–§6）

以 **A（emami）为底稿**：结构最接近 ACL 读者的预期，论断校准最干净（没有残留的 driven by / explains most / blind），"provisional" 标记最明确。再从其他三版移植三样东西：

1. B 的 discussion 开头（先摆三个负结果），以及 B 的 39 行 claim 改动表作为核对清单。
2. C 的 17 条不一致清单和五维审计表，作为终稿前的检查单；C 的子代理文献核验结果可直接复用。
3. D 的 caption 级限定（step4 表 caption 里写 C-first），以及 D 的逐条文献核验记录。

无论选哪版，终稿前还要做：裁决"三个还是四个基准"；决定 abstract 写 504 还是 432；跑 order-balanced re-probe；扩展 `make_numbers.py` 加判定一致率和残余拒答率的宏；恢复 `inconsolata`。

要更可靠的排序，下一步可以做盲审：把四份 PDF 去掉目录名，交给干净上下文的审稿代理按同一量表打分。
