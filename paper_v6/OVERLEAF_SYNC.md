# 协作者版论文：本地 → GitHub → Overleaf

2026-12-06 建立。目的：在补充实验跑完之前，先把 v6 给协作者看、让他提意见和改；结果回来以后再同步进去，不覆盖他的修改。

## 东西在哪里

| 位置 | 是什么 |
|---|---|
| `paper_v6/latex/` | 本地主稿，含 `\pending{}` 占位和内部注释。新结果、数字、图都先进这里。 |
| `paper_v6/export_overleaf.py` | 从主稿导出干净版本的脚本。 |
| `paper_overleaf/` | 协作者版的 git 仓库（单独的仓库，不属于研究仓库）。 |
| `github.com/KenSu223/memory_prior_paper` | 私有仓库（已建好），`main` 和 Overleaf 关联。推送由你来做（项目的 guard hook 不允许 Claude 推送）。 |
| `paper_v6/collaborator_draft_preview.pdf` | 协作者现在会看到的 PDF。 |

`paper_overleaf/` 有两个分支：

- `export`：只放脚本导出的版本，每次导出提交一次；
- `main`：和 GitHub、Overleaf 同步，协作者的修改都在这里。

新结果通过把 `export` 合并进 `main` 进入协作者版。git 只应用两次导出之间的差别，所以协作者改过的句子会保留，只有两边改了同一句时才需要手动合并。

## 协作者版去掉了什么

脚本默认（协作者模式）：

- 去掉所有用到 `\pending{}` 的段落和图：§3.5 讲智能体作答的两段、图 3 占位、Limitations 占位、附录开头的红字说明；
- 附录保留 9 个小节标题（没有内容），正文 13 处 "(Appendix X)" 正常显示；
- 去掉 `main.tex` 和 `sections/` 里整行的 `%` 注释（内部备注、内部路径）；
- `sections/` 里每句一行。PDF 不变（已核对文字完全一致），只是让 git 合并按句子而不是按整段冲突；
- 不带 `scripts/`、编译产物，只带正文用到的图。

只要有 `\pending` 漏网，脚本就会报错退出，不会把占位导出去。

**没改的**：摘要、引言第 3 条发现、§4.2、§5 和结论里关于"先验在作答时进入"的说法照原样保留（你 12 月 6 日的决定）；§3.5 那部分结果在复测，需要你自己跟协作者说一声。

## 第 1 步：推送到 GitHub（一次，你来做）

私有仓库 `KenSu223/memory_prior_paper` 已经建好（2026-12-06），`paper_overleaf/` 的 `origin` 已经指向它，里面还是空的。在你自己的终端里进入 `paper_overleaf/`，把 `main` 和 `export` 两个分支推上去（`main` 设为跟踪分支）。

## 第 2 步：在 Overleaf 里关联（一次，你来做）

1. Overleaf → New Project → Import from GitHub → 选 `KenSu223/memory_prior_paper`。需要 Overleaf 付费版或学校授权的 GitHub 同步。
2. Menu → Compiler 选 pdfLaTeX（默认就是），主文件是 `main.tex`。
3. Share → 邀请协作者。

Overleaf 和 GitHub 之间不会自动同步，要在 Overleaf 的 Menu → GitHub 里手动点：

- "Push Overleaf changes to GitHub"：把协作者的修改送到 GitHub 的 `main`；
- "Pull GitHub changes into Overleaf"：把我们合并好的新版本拉进 Overleaf。

## 以后：结果回来了，怎么同步进去

1. **Overleaf**：先点 "Push Overleaf changes to GitHub"，让协作者的修改进到 GitHub。
2. **本地主稿**：新数字、图、§3.5 的段落等照常写进 `paper_v6/latex/`。
3. **导出并合并**（Claude 可以做，只在本地提交）：
   ```bash
   cd "/Users/kensu/Library/Mobile Documents/com~apple~CloudDocs/agent_avalon_memory-prior/paper_overleaf"
   git checkout export
   python3 -I ../paper_v6/export_overleaf.py .
   git add -A && git commit -m "Export from paper_v6: <这次加了什么>"
   git checkout main && git pull origin main && git merge export
   ```
   - 所有结果都齐了、不再需要隐藏时，导出时加 `--keep-pending`。这时如果还有 `\pending`，会原样出现在 PDF 里。
   - 有冲突时，按句子手动合并：保留协作者的措辞，加上新结果。
4. **推送到 GitHub**（你来做）：把 `main` 和 `export` 两个分支推上去。
5. **Overleaf**：点 "Pull GitHub changes into Overleaf"。

## 补回清单：协作者版缺什么、由哪项实验补、补到哪里

被删内容的原文、源文件和行号由导出脚本自动写进 `EXPORT_MANIFEST.md`（2026-12-06 那次导出：7 项正文内容、27 行注释）。下表是对应关系。Track 编号见根目录 `EXTRA_EXPERIMENTS_MASTER.md` v2。

**注意**：`EXTRA_EXPERIMENTS_MASTER.md` 第五节写的是把结果补进 `paper_v4/`。但现在分享给协作者的是 **`paper_v6`**，结果应该补进 `paper_v6/latex/`，再按上面的步骤导出、合并。

### A. 协作者版里删掉的内容

| # | 缺的内容 | `paper_v6/latex/` 里的位置 | 由什么补 |
|---|---|---|---|
| 1 | §3.5 图 3：各系统的 ΔK 和 ΔR 随删除比例的变化，两个模型家族 | `sections/03_results.tex` 第 70 行起的 figure（占位框） | Track 1：选项顺序平衡复测（`ORDER_CHECK_DESIGN.md` v1.0 和 `ORDER_CHECK_ADDENDUM.md` v1.1） |
| 2 | §3.5 第 2 段："The agent's answers are not prior-blind." 加上 ΔK 和删除比例的相关（两个家族）、产品压缩提示的 ΔK、Nemori 接近 0、Aider 的例子 | 同文件第 79 行 | Track 1 |
| 3 | §3.5 第 3 段："With storage ruled out, …" 加上按记忆状态分解作答（答对的 C 用户里有多少来自已删除条目；送达的 I 条目多少次被先验推翻），以及 "Updates show the same mechanism:" 加上更新实验（Qwen、Llama 各一个数） | 同文件第 81 行 | Track 1（v1.0，加附录 v1.1 的 E4c：更新按记忆状态分层；`tab_state` 顺序平衡重算） |
| 4 | Limitations（150–250 词，写作约定 §3） | `main.tex` 第 54–55 行 | 等 Track 1（顺序检查）、Track 2（第二 reader）、Track 4（人工审阅）的结果和你的决定 |
| 5 | 附录 9 节的内容（协作者版只有标题） | `sections/stubs.tex` | 主要是写作。预计要用实验结果的：E Full rescoring tables（Track 2、3）；F Controlled study by system（Track 1）；G Registered predictions and outcomes（各 Track 的登记判定）；D Checks of the scores（PCS 校准，Track 1 附录的 E3+ 常数 ½ 对照）。A、B、C、H、I 不需要新实验 |

`latex/figures/fig_controlled.pdf` 正文没有用到，不要把它当成定稿的图 3。

### B. 协作者版保留了、但依赖 Track 1 的论断

如果 Track 1 的判定是 D3，这些句子要和 §3.5 一起改（源文件里原来的注释写了这条规则，导出时注释被删了）：

- 摘要里讲 minimal pairs 的那句；
- 引言第 2 段（智能体怎么作答）和第 3 条发现；
- §3.5 标题后半句 "the prior answers in their place"；
- §4.2（作答时重建，而不是存储漂移）和 §4.3；
- §5 "Prior versus context" 里 "the agent almost never overrode counter-prior evidence" 那句；
- 结论里讲 minimal pairs 的那句；
- §2.2 "PCS also tracks judge-coded retention more closely than raw accuracy does (Appendix D)" 和 §2.3 的 TODO：校准数字可能随复测变化。

### C. 会改动已有内容的实验（协作者版里没删，但数字或句子会变）

- Track 0：0.1 拒答转移分解 → §3.3；0.2 T=0 空记忆基线 → §2.2 猜测率和 §3.1；0.3 早期检查点上的 ΔR → §3.5 讲存储的第一段。
- Track 1 附录 v1.1 的 E6（空记忆臂）→ §3.5 讲顺序检查的句子和附录。
- Track 2（第二 reader）、Track 3（LongMemEval-S 子集）→ §3.2、§3.3 的稳健性，以及附录 E。

### D. 协作者能看到的三个缺口（补完 A 以后会消失）

- §3.5 标题后半句在这一节里没有证据（缺 A1–A3）；
- §2.3 定义了 ΔK，但 Results 里没出现（缺 A1–A2）；
- 正文 13 处 "(Appendix X)" 指向空的附录小节（缺 A5）。

### 补的时候怎么做

1. 在 `paper_v6/latex/` 里把对应的 `\pending{…}` 换成真实内容。数字走生成的宏（`numbers.tex`、`generated/*.tex`），不手打。
2. 按上面"以后"的第 3 步导出、合并。导出后看 `EXPORT_MANIFEST.md`：补上的项会从清单里消失。正文内容剩 0 项时，协作者版就和完整版一致。
3. 补完 A 以后，回头检查 B 里的句子是否还和结果一致。

## 注意

- **协作者开始改以后，正文措辞以 `main` 为准。** 不要再在 `paper_v6/latex/sections/` 里改同一句话的措辞。否则下次导出会把旧措辞当成"新改动"，和协作者的修改冲突。`paper_v6` 只用来加新结果、数字、图和新段落。
- 想把协作者的修改拿回本地看：在 `paper_overleaf/` 里先 `git pull origin main`，再 `git diff export main`。
- `paper_overleaf/` 嵌在研究仓库的工作目录里，研究仓库的 `git status` 会把它显示为未跟踪目录。不要在研究仓库里 `git add` 它。
- 数字宏（`numbers.tex`、`generated/*.tex`）由脚本从结果文件生成，协作者不应手改。
