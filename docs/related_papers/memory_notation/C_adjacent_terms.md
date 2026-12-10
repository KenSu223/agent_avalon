# C. 相邻文献里已有的术语与记号核查（adjacent terms）

日期：2026-12-10。范围：逐个检查论文自造术语在 knowledge conflict、closed-book / blind baseline、长上下文与 RAG 评测、psychometrics、abstention、记忆心理学、iterated learning 与 context compaction 文献中是否已有名称和记号，以便直接借用。

**方法与标注。** 只记录本次实际打开并读过的内容。标 **[读]** 的是本次打开过原文（arXiv HTML / ar5iv / ACL Anthology / 作者 PDF / 官方文档）；标 **[二手]** 的是只通过百科或他人引用读到；标 **[未核实]** 的是没能打开原文、只凭检索摘要或记忆。引文一律不超过 15 词，绝大多数内容为转述。标为「推导」的段落是我根据读到的公式自己推的，不是来源原话。

---

## 1. "prior"（模型无上下文时的信念 / 参数知识）

**既有名称。**
- ClashEval（Wu, Wu & Zou, NeurIPS 2024 Datasets & Benchmarks）直接用 *prior* / *prior response* r(q)，即不给上下文、只凭参数知识的回答；对比 *contextual response* r(q|c)。先验强度用无上下文时回答 token 的平均 log prob 度量。**[读]** https://arxiv.org/html/2404.10198 ；会议页 https://nips.cc/virtual/2024/poster/97658
- Du et al. 2024（ACL 2024）标题即 "Context versus Prior Knowledge in Language Models"，用 *prior knowledge*。**[读]** https://arxiv.org/html/2404.04633
- Xie et al. 2024（ICLR 2024 spotlight）用 *parametric memory*（闭卷引出的模型内部知识）及其结论 *memory answer*。**[读]** https://arxiv.org/html/2305.13300
- Longpre et al. 2021（EMNLP 2021）与 Mallen et al. 2023（ACL 2023）用 *parametric knowledge / parametric memory*，Mallen 还对比 *non-parametric memory*（检索到的外部文本）。**[读]** https://ar5iv.labs.arxiv.org/html/2109.05052 ，https://arxiv.org/abs/2212.10511
- Bayesian 意义上的 prior（一个分布）：Griffiths & Kalish 2007；Zhu & Griffiths 2024 "Eliciting the Priors of LLMs"。**[读]** 见第 17 节。

**匹配程度：** 同一概念。"prior" 在 ClashEval / Du et al. 里已是标准说法。

**建议：保留 "prior"。** 首次出现时写成 "the model's prior (its parametric, closed-book knowledge; Wu et al. 2024; Du et al. 2024)"。注意论文里有两种 prior：答案层面的 prior（closed-book 答案，ClashEval 的含义）和分布层面的 prior（iterated learning 中学习者的归纳偏置，Griffiths & Kalish）。compaction 一节用的是后者，guess rate 一节用的是前者，最好在一处用一句话把两者挂钩。

---

## 2. "guess rate" g（无记忆闭卷时答对的概率，3 次采样估计）

**既有名称与记号。**
- **closed-book**（Roberts, Raffel & Shazeer 2020）：只给问题、不给任何上下文，模型必须依靠参数中存储的知识。**[读]** https://ar5iv.labs.arxiv.org/html/2002.08910 。Liu et al.（Lost in the Middle）把 *closed-book* 与 *oracle* 并列为两个基线（GPT-3.5-Turbo 闭卷 56.1%，oracle 88.3%）。**[读]** https://ar5iv.labs.arxiv.org/html/2307.03172 （页面暗示投 TACL，正式 venue **[未核实]**）
- **P_Correct(q, a; M, T)**（Gekhman et al., EMNLP 2024, SliCK）：模型 M 在温度 T 下对问题 q 生成正确答案 a 的概率，用 10 个随机 4-shot prompt 估计，每个 prompt 取 1 个 greedy 答案和 16 个 T=0.5 的采样答案。这与我们"多次采样闭卷答案、数答对比例"的估计方式一致，只是样本更多。**[读]** https://arxiv.org/html/2405.05904 ；https://aclanthology.org/2024.emnlp-main.444
- psychometrics：IRT 3PL 的 **c_i（pseudo-guessing parameter, lower asymptote）**，p_i(θ) = c_i + (1 − c_i)/(1 + e^{−a_i(θ − b_i)})，即能力极低的考生靠猜答对的概率。**[二手]** Wikipedia "Item response theory"（引 Lord 1980）https://en.wikipedia.org/wiki/Item_response_theory
- 再认记忆的 threshold 模型：**g = 处于不确定状态时猜 "yes" 的概率**，p(hit) = r + (1 − r)·g。**[读]** Erdfelder, Küpper-Tetzel & Mattern 2011, *Judgment and Decision Making* 6(1):7–22（2HT 模型，引 Snodgrass & Corwin 1988）。Snodgrass & Corwin 1988 原文 **[未核实]**。
- LongBench v2 把同一量称为 performance "without context"（第 4.3 节 "Measuring Memorization of Context"）。**[读]** https://arxiv.org/abs/2412.15204

**匹配程度：** 同一概念（item 层面的闭卷正确率）。

**建议：改名为 "closed-book accuracy"（item 层面叫 closed-book success probability g_i），保留记号 g。** NLP 读者对 closed-book 最熟；估计方法引 Gekhman et al. 的 P_Correct。介绍 PCS 时再补一句：g_i 在公式里的作用相当于 3PL 的 guessing parameter c_i 或 threshold 模型里的 g，所以保留字母 g 正好合适。"guess" 一词在 psychometrics 里专指随机猜测，而 LLM 的闭卷正确多半是真知识，这一点会让 psychometrics 背景的审稿人觉得用词不准，这也是建议换掉 "guess rate" 的原因。

---

## 3. "delivery rate" D（记忆系统返回的上下文包含所需证据的概率）

**既有名称。**
- **sufficient context**（Joren et al., ICLR 2025）：上下文足以给出合理答案即为 sufficient，否则 insufficient；用 autorater 判定（Gemini 1.5 Pro 在 115 条人工标注上准确率 93%）。他们把 RAG 结果按 sufficient / insufficient 分层，发现前沿模型在 insufficient context 下仍有 35–62% 答对，并把很大一部分归因于参数知识。这与我们的分解思路完全同构。**[读]** https://arxiv.org/html/2411.06037 ；https://proceedings.iclr.cc/paper_files/paper/2025/hash/33dffa2e3d2ab74a783d1a8c292f66d9-Abstract-Conference.html
- **context recall**（RAGAS 文档，不在 RAGAS 原论文里）：参考答案的 claim 中有多少被检索上下文支持；另有基于 reference context ID 的版本 = 找回的 reference context 数 / reference context 总数。**[读]** https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_recall/ 。RAGAS 原论文只定义了 faithfulness F = |V|/|S|、answer relevance、context relevance。**[读]** https://arxiv.org/html/2309.15217
- **top-k retrieval accuracy**（DPR, Karpukhin et al. 2020）：top-k 段落中至少有一段含答案 span 的问题比例（按问题计）。**[读]** https://ar5iv.labs.arxiv.org/html/2004.04906
- **Recall@k / NDCG@k**（LongMemEval, ICLR 2025）：以人工标注的 evidence session / round 为目标的记忆检索召回；论文把这类能力称为 *memory recall*。**[读]** https://arxiv.org/html/2410.10813

**匹配程度：** 概念相同，名称不同。"delivery" 在以上文献里都没有出现。我们的 D 不依赖排序或 k（compaction 没有检索排名），按问题计、判断"是否包含所需证据"，与 Joren 的 sufficient context 和 DPR 的按问题命中最接近。

**建议：改名。** 首选 **"evidence recall"**，因为我们的 judge 判断的是"是否包含 gold evidence"，引 RAGAS context recall（ID 版）和 LongMemEval Recall@k。如果 judge 问的是"够不够回答"，就改用 **"sufficient-context rate"**（Joren et al. 2025）。两种情况都应在分解公式处引 Joren et al.，因为他们已经做过"按上下文是否充分分层看正确率"的分析。记号 D 可以保留，因为它没有和别的标准记号冲突。

---

## 4. 分解式 P(correct) = D·P(correct | evidence) + (1 − D)·P(correct | no evidence)

**既有形式。**
- **high-threshold 模型**：p(hit) = r + (1 − r)·g，p(false alarm) = (1 − d)·g（2HT）。r 是越过阈值、确定"知道"的概率，g 是不确定状态下的猜测概率。Erdfelder et al. 2011 讨论决策时沿用 Goldstein & Gigerenzer 的 *knowledge cases* / *guessing cases* 说法，与这两个状态对应。**[读]** Erdfelder et al. 2011（JDM）
- **knowledge-or-random-guessing 假设**：formula scoring 的原始推导假设考生要么知道答案，要么在全部选项中随机猜。**[读]** Frary 1988（见第 8 节）
- **IRT 3PL**：P = c + (1 − c)·logistic(·)，结构相同。**[二手]**
- **按 sufficient / insufficient context 分层的正确率**：Joren et al. 2025。**[读]**

**匹配程度：** 同一结构（两状态混合模型，或全概率公式）。

**建议：保留我们的写法，但点明它就是 psychometrics 的 knowledge-or-guessing（high-threshold）混合模型**：D 对应"知道"状态（r），g 对应猜测参数；引 Frary 1988、Erdfelder et al. 2011（或 Snodgrass & Corwin 1988，需先核实原文）和 Joren et al. 2025。

**推导（我的，用于把后面几个量统一起来）：** 设 a = P(correct | evidence)，则 E[Y_i] = D_i a_i + (1 − D_i) g_i。
- 当 a_i = 1 时，(E[Y_i] − g_i)/(1 − g_i) = D_i，这就是 one-high-threshold 校正 (H − F)/(1 − F)。因此 PCS 是以 (1 − g_i) 加权的 D 的估计量。
- 一般情况下，(E[Y_i] − g_i)/(1 − g_i) = D_i (a_i − g_i)/(1 − g_i)。
- 在 prior-resistant 题上 g ≈ 0，所以 CPA ≈ D·a（第 7 节）。
- 若两层的 D 和 a 相同，inflation ≈ (1 − D)·g_answerable；在 oracle 条件下（D = 1），inflation 只剩 a 的层间差（第 15 节）。

---

## 5. "prior-resistant" / "prior-answerable"（7 次闭卷全错 / 其余）

**既有名称。**
- **SliCK 的 Unknown vs Known**（Gekhman et al., EMNLP 2024）：Unknown 定义为 greedy 和采样都从未答对，即 P_Correct(T ≥ 0) = 0；Known 再细分为 HighlyKnown / MaybeKnown / WeaklyKnown。我们的"7 次闭卷全错"就是 Unknown 的采样版判据。**[读]**
- **Easy / Hard split**（Gururangan et al. 2018，NLI annotation artifacts）：用只看 hypothesis 的 fastText 分类器切分测试集，它答对的叫 Easy，答错的叫 Hard；所有模型在 Hard 上都明显更差（SNLI 约 21–23 点，MultiNLI 约 22–30 点）。这在方法上与我们"用无证据基线切分题目再比较"完全相同。**[读]** https://ar5iv.labs.arxiv.org/html/1803.02324 （NAACL 2018，venue **[未核实]**）
- **Prior Knowledge Filtering / QA Filtering Mechanism**（100-LongBench, Findings of ACL 2025）：无上下文时得分超过某个阈值的题被视为依赖先验知识，直接剔除。阈值和所用模型都没有给出。**[读]** https://arxiv.org/html/2505.19293v1 ；https://aclanthology.org/2025.findings-acl.903
- LongBench v2 的标注规则拒收无需文档即可回答的题，但没有报告按无上下文结果做过滤。**[读]**
- 相关但不同：Mallen et al. 2023 用实体 popularity（Wikipedia 浏览量）区分 popular 与 long-tail 知识，并只对低 popularity 问题做 *adaptive retrieval*。**[读]**

**匹配程度：** 与 SliCK Unknown/Known 是同一构造；与 Gururangan Easy/Hard 是同一方法。

**建议：保留我们的词，但明确写出等价关系**，例如 "prior-resistant items (none of 7 closed-book samples correct; the *Unknown* category of Gekhman et al. 2024)"，方法上引 Gururangan et al. 2018 的 Easy/Hard 切分，并说明我们与 100-LongBench 的不同：他们剔除可猜题，我们保留并分层报告。不建议直接用 Known/Unknown，因为在记忆论文里 "known" 容易被读成"记忆里有"。如果想要对称的名字，可以考虑 "prior-answerable / prior-unanswerable"，但 "unanswerable" 会和 abstention 的 unanswerable questions 撞车，所以 "prior-resistant" 仍是可接受的选择。

---

## 6. "inflation"（prior-answerable 准确率减 prior-resistant 准确率）

**既有名称。**
- Gururangan et al. 2018 报告 Easy 与 Hard 的准确率差，但没有给这个差值起名。**[读]**
- LV-Eval（Yuan et al. 2024）把成因称为 **knowledge leakage**（测试数据进入训练集，或常识可以直接作答），并说它导致长上下文能力的 benchmark 分数被高估（inflated），又用 KPR（keyword and phrase replacement）缓解：例如 Yi-6B-200k 的无上下文得分从 16.11 降到 6.06。**[读]** https://arxiv.org/abs/2402.05136 （venue **[未核实]**）
- RULER 把 "Min. Parametric Knowledge" 列为 benchmark 的一个属性，并用合成任务减少对参数知识的依赖。**[读]** https://arxiv.org/abs/2404.06654 ；∞Bench 用 key entity replacement 造 "fake novels"。**[读]** https://arxiv.org/abs/2402.13718 ；NoCha 只选 2023–24 年出版的新书以减少对参数知识的依赖。**[读]** https://arxiv.org/abs/2406.16264
- Frary 1988 的历史背景：多选题分数被认为比填空题"太高"，因为可以靠猜答对。**[读]**

**匹配程度：** 现象有名称（knowledge leakage / contamination 导致的分数虚高），但"可猜层减不可猜层"这个差值没有通用名称。

**建议：保留 "inflation"，** 在定义处引 Gururangan et al. 2018（切分并比较的方法）和 LV-Eval（knowledge leakage 让分数 inflated 的说法），说明我们只是把这个差值正式定义出来。可以在相关工作里用 "knowledge leakage" 这个现成名称指代成因。

---

## 7. "counter-prior accuracy" (CPA)（prior-resistant 题上的 forced 准确率）

**既有近似量。**
- **ClashEval**：Prior Bias = Pr[r(q|c) 错 | c 对且 r(q) 错]，Context Bias = Pr[r(q|c) 错 | c 错且 r(q) 对]，另有 *context preference rate*。所以 1 − Prior Bias = "先验错而上下文对时最终答对的概率"，即在证据已送达条件下的 CPA。**[读]**
- **counter-memory / counter-answer**（Xie et al. 2024）：与参数记忆冲突的外部证据及其支持的答案。**[读]**
- **p_s**（预测替换答案的频率）与 memorization ratio（Longpre 2021；Zhou et al. 2023, EMNLP Findings）。**[读]**
- Gekhman：在 Unknown 子集上的表现。**[读]**

**匹配程度：** 相关但不完全相同。文献里的 "counter-" 指人造的反事实证据（counterfactual），我们的 prior-resistant 题是模型不会的真实事实，而且我们的 CPA 不以"证据已送达"为条件。

**建议：保留 CPA，但在定义处写清两点。** (i) 它在 prior-resistant 题上、不以送达为条件，和 ClashEval 的 1 − Prior Bias 不同：后者以上下文正确为条件。按第 4 节推导，CPA ≈ D·a。(ii) "counter-prior" 不是 counterfactual，我们用的是真实事实。为避免和 Xie et al. 的 "counter-memory" 混淆，可以考虑改称 "accuracy on prior-resistant items (Acc_R)"。如果坚持用 CPA，就加一句与 counter-memory 的区别。

---

## 8. "prior-corrected score" (PCS) = Σ(Y_i − g_i) / Σ(1 − g_i)

**既有名称与记号。**
- **formula scoring / correction for guessing**（Frary 1988）：FS = R − W/(C − 1)（R 答对数，W 答错数，C 选项数），omit 算 0 分。Frary 允许按题计分来处理各题选项数不同的情况：答对 +1，答错 −1/(C − 1)，omit 0，再求和。他明确指出 "correction for guessing" 这个叫法是严重的误称（"a severe misnomer"），因为校正后的分数不能当作"没有猜测时的分数"，所以他主张叫 *formula scoring*。他还给出无 omit 时的线性关系 E(FS) = (C/(C − 1))E(NR) − N/(C − 1)。**[读]** Frary, R. B. (1988). Formula scoring of multiple-choice tests (correction for guessing). *Educational Measurement: Issues and Practice*, 7(2), 33–38. doi:10.1111/j.1745-3992.1988.tb00434.x
- **chance-corrected agreement**：Cohen's κ = (p_o − p_e)/(1 − p_e)（Cohen 1960）。**[二手]** https://en.wikipedia.org/wiki/Cohen%27s_kappa
- **one-high-threshold 校正** r = (H − F)/(1 − F)：由第 4 节的模型直接解出。**[读/推导]** Erdfelder et al. 2011
- LLM 评测先例：Open LLM Leaderboard v2 的 **score normalization** 是 (value − lower_bound)/(higher_bound − lower_bound)，lower bound 取随机基线 1/num_choices。值得注意的是，它把生成式任务的 lower bound 设为 0，理由是随机生成几乎不可能答对。**[读]** https://huggingface.co/docs/leaderboards/open_llm_leaderboard/normalization

**匹配程度：** 同一族。无 omit 时，Frary 的 FS/N = (p − 1/C)/(1 − 1/C)（推导），即我们的公式取 g_i = 1/C 的特例。PCS 的推广只有一点：把常数机会水平换成逐题的闭卷正确率 g_i。

**建议：保留 "prior-corrected score"**（名字说清了校正对象，也避开 Frary 批评的 "correction for guessing"），但定义处写明 "a formula score (Frary 1988) / chance-corrected accuracy in the style of Cohen's κ, with the item-specific closed-book accuracy g_i in place of the chance rate 1/C"。可以加一句：Open LLM Leaderboard 对生成式题取 lower bound = 0，而我们的论点恰恰是生成式题的正确基线是先验 g_i，不是 0。这是一个很好的 framing 钩子。

**推导，需要注意的不一致：** 按我们的公式，IDK（Y = 0）的逐题得分是 −g_i/(1 − g_i)，和答错一样；Frary 的 formula scoring 给 omit 0 分。Kalai et al. 2025 的 confidence-target 评分（答对 1、IDK 0、答错 −t/(1 − t)）取 t = g_i 时，恰好等于 Frary 的逐题版本（g = 1/C 时 t/(1 − t) = 1/(C − 1)）。所以在 forced 协议下 PCS 与 formula score 一致；在 native/free-report 协议下，PCS 把弃答当作答错处理，和 Frary/Kalai 不同。论文里应说明这是有意的选择，或者只在 forced 协议下报告 PCS。

---

## 9. "native" vs "forced" 回答协议

**既有名称。**
- **free-report vs forced-report**（Koriat & Goldsmith 1996, *Psychological Review* 103(3):490–517）：二者的区别叫 **report option**，即是否要求回答每一题。free-report 允许被试保留（withhold）没把握的答案，forced-report 要求每题都答。配套的两类指标：**input-bound（quantity）**，即所有题中答对的比例；**output-bound（accuracy）**，即所报答案中正确的比例。forced-report 下两者必然相等，只有 free-report 下才能区分。**[读]** https://newiipdm.haifa.ac.il/wp-content/uploads/2015/05/Koriat-Goldsmith-1996-PsychRev.pdf
- Frary 1988：*number-right* 计分说明（每题必答）对 *formula scoring* 说明（盲猜时应 omit）。**[读]**
- SimpleQA（Wei et al. 2024）：correct / incorrect / **not attempted**，指标有 *overall correct*（= input-bound）、*correct given attempted*（= output-bound）和二者的调和平均 F-score。**[读]** https://arxiv.org/abs/2411.04368
- Kalai et al. 2025：binary grading 下弃答永远不是最优，所以模型被优化成"会考试、会猜"；他们提出在 prompt 中声明 confidence target。**[读]** https://arxiv.org/abs/2509.04664

**匹配程度：** 同一概念，而且有成熟的配套指标体系。

**建议：改名为 "free-report" vs "forced-report"（Koriat & Goldsmith 1996）。** 这是最值得借用的一组术语：它来自记忆研究，正好贴合我们的 memory 主题，还自带 input-bound / output-bound 指标，可以直接对应 SimpleQA 的 overall correct / correct given attempted。"native" 在 LLM 文献里没有对应用法。

---

## 10. 不可答题上的 Youden's index（不可答题弃答率减可答题弃答率）

**既有名称。**
- **Youden's J** = sensitivity + specificity − 1 = TPR − FPR（Youden 1950, *Cancer*；同一公式更早见于 Peirce 1884）。别名有 informedness、Peirce skill score / true skill statistic。**[二手]** https://en.wikipedia.org/wiki/Youden%27s_J_statistic
- 记忆心理学：hit rate − false-alarm rate 即 two-high-threshold 模型的辨别指标 **Pr**（Snodgrass & Corwin 1988）。**[二手；原文未核实]**
- LLM abstention 文献的现有指标：
  - Wen et al. 的 abstention 综述基于 N1–N5 混淆矩阵，列出 abstention accuracy / precision / recall / F1、coverage、abstention rate、reliable accuracy、effective reliability 等。其中 **ARSP** = N3/(N1 + N2 + N3)，即可答题上的弃答率，正好是我们的 false-alarm 项。综述**没有**用 Youden 或 signal detection。**[读]** https://arxiv.org/abs/2407.18418 （venue **[未核实]**）
  - AbstentionBench 以 abstention recall 为主指标，并发现 reasoning fine-tuning 让弃答平均下降约 24%。**[读]** https://arxiv.org/abs/2506.09038
  - Abstain-QA（COLING 2025）用 Answerable-Unanswerable Confusion Matrix（AUCM），指标有 AAC、UAC 和 abstention rate AR。**[读]** https://arxiv.org/abs/2407.16221
  - RGB（AAAI 2024）的 **negative rejection**（rejection rate）指在无有用文档时拒答。**[读]** https://ar5iv.labs.arxiv.org/html/2309.01431
  - LongMemEval 有 ABS（abstention）题型，共 30 题，由 false-premise 改写而来。**[读]**

**匹配程度：** Youden 是正确的既有名称。本次检索没有找到 LLM abstention 论文用过它，所以用它算一个小的跨领域借用。

**建议：保留 "Youden's J"，** 引 Youden 1950，并写一句它等于"不可答题弃答率（hit rate）减可答题弃答率（false-alarm rate，即 Wen et al. 的 ARSP）"，记忆心理学里叫 Pr。这样同时连上 abstention 综述和记忆文献。在 related work 中点到 AbstentionBench / Abstain-QA 只报 recall/precision、不扣除 over-abstention，正好说明 J 的价值。

---

## 11. "congruent" (C) vs "incongruent" (I) 最小对

**既有名称。**
- 记忆心理学：**schema-congruent / schema-incongruent**（van Kesteren, Ruiter, Fernández & Henson 2012, *Trends in Neurosciences* 35(4):211–219，SLIMM 框架）。他们总结出：与已有知识（schema）一致的信息通常记得更好，而不一致的新异信息有时也记得更好；他们还把与 schema 冲突的 *incongruent* 和与任何 schema 都无关的 *unrelated* 区分开。**[读]** 作者 PDF https://www.mrc-cbu.cam.ac.uk/personal/rik.henson/personal/VanKesterenEtAl_12_TINS_schema_novelty_memory.pdf
- LLM 推理：Dasgupta et al.（*PNAS Nexus* 版本）把条件称为 **Consistent / Violate / Nonsense**（NLI、三段论），Wason 任务用 Realistic / Arbitrary / Nonsense。**[读]** https://arxiv.org/html/2207.07051
- LLM 传递链：Acerbi & Stubbersfield 2023 的 **stereotype-consistent / stereotype-inconsistent**。**[读]**（见第 13 节）
- knowledge conflict：Xie et al. 的 **parametric memory vs counter-memory**；Xu et al. 综述（EMNLP 2024）的 **context-memory conflict**（另有 inter-context、intra-memory 两类）。**[读]** https://aclanthology.org/2024.emnlp-main.486/ 。Sun, Bai & Dredze 用 **No Contradiction (NC)** 对 **High / Low Plausibility Contradiction (HPC / LPC)**。**[读]** https://arxiv.org/html/2506.06485v3 。Longpre 用 **original vs substitute answer**。**[读]**

**匹配程度：** congruent/incongruent 在心理学里是标准用法；NLP 一侧更常说 aligned/consistent 对 conflicting / counter-memory。

**建议：保留 C/I，首次出现写全 "prior-congruent / prior-incongruent"，** 引 van Kesteren et al. 2012（schema congruency），并在同一句里注明 I 条件对应 knowledge-conflict 文献的 context-memory conflict / counter-memory（Xu et al. 2024；Xie et al. 2024），这样两边的读者都能对上。

---

## 12. 最小对（minimal pairs）

**既有名称。** BLiMP（Warstadt et al.，TACL 2020，venue **[未核实]**）：只在可接受性上不同的最小差异句对，评价标准是模型给可接受句更高概率。**[读]** https://arxiv.org/abs/1912.00582 。Marvin & Linzen 2018 "Targeted Syntactic Evaluation"：用模板生成约 35 万对。**[读]** https://arxiv.org/abs/1808.09031 。NoCha：由真/假 claim 组成的最小对，指标 **pair accuracy** 要求两条都判对才得分。**[读]**

**匹配程度：** 同一概念。

**建议：保留 "minimal pair"，** 引 Marvin & Linzen 2018 和 Warstadt et al. 2020。如果某个分析是"同一用户的 C/I 两版都对"，可以借用 NoCha 的 "pair accuracy"。

---

## 13. "retention gap" ΔR（C 项留存比例减 I 项留存比例）

**既有名称。**
- 传递链实验的 **proportion retained**：Acerbi & Stubbersfield 2023（PNAS 120(44):e2313790120）让 ChatGPT 反复缩写故事，逐步记录各类信息被保留的比例；stereotype-consistent 信息比 inconsistent 信息保留得多，而且大部分改动发生在第一步，之后版本基本稳定。他们据此指出，一次总结就足以产生偏差。**[读]** https://doi.org/10.1073/pnas.2313790120
- 人类研究的原型是 Kashima 2000 的叙事 serial reproduction 与 Bartlett 1932。两者都**[未核实]**，只通过 Acerbi & Stubbersfield 的引用读到。
- 记忆心理学里的 schema congruency effect（van Kesteren 2012）。**[读]**

**匹配程度：** 留存量是同一种测法；差值本身没有通用名称（传递链文献一般直接比两条曲线，或用混合模型系数）。

**建议：保留 ΔR，** 定义处引 Acerbi & Stubbersfield 2023 的 "proportion retained" 测法，并点明这就是传递链文献中的 consistency bias。他们"第一步就完成大部分改动"的发现可以直接和我们的 compaction 结果对照。

---

## 14. "belief gap" ΔK（C 用户答 C 的比例减 I 用户答 I 的比例）

**既有近似量。**
- **memorization ratio** M_R = p_o/(p_o + p_s)（Longpre 2021：只在替换前答对的样本上计算，用来量化 overstability）；Xie et al. 的写法是 M_R = f_m/(f_m + f_c)。**[读]**
- ClashEval 的 **context preference rate**，以及它随先验置信度升高而下降的发现（斜率约 −0.1 到 −0.45）。**[读]**
- Du et al. 2024 的 **persuasion score** ψ(c, q(e)) = KL(p(A | c, q(e)) ‖ p(A | q(e)))，以及 **susceptibility score** χ(q(e)) = I(C; A | q(E) = q(e))。熟悉实体的 susceptibility 更低。**[读]**

**匹配程度：** 相关。这些指标都在"给了冲突上下文"的条件下度量模型站在先验一侧的倾向；ΔK 则比较 C 与 I 两个条件下的端到端答对率，混合了留存和使用两个环节。

**建议：保留 ΔK，** 但在定义处引 M_R 和 ClashEval，说明在 I 条件下 1 − (I 用户答 I 的比例) 粗略对应端到端的 memorization ratio 或 prior bias（分母和条件都不同，只是方向一致）。若能把 ΔK 拆成"证据送达时的部分"和"未送达时的部分"，前者就直接对应 ClashEval 的 prior bias。

---

## 15. "difficulty gap"（只给 gold evidence 时的 inflation）

**既有名称。**
- **oracle** 设定：Liu et al.（Lost in the Middle）把 *oracle*（只给含答案的那一篇文档）与 *closed-book* 并列；LongMemEval 叫 **oracle retrieval**（只用 evidence sessions 作上下文）。**[读]**
- 100-LongBench 的 *Base Ability*（2k–6k 短上下文得分均值）以及 LongScore LC_l = (S_l − Base Ability)/Base Ability，同样是为了把"题本身难度 / 基础能力"和目标能力分开，只是做法不同。**[读]**
- Gururangan 的 Easy/Hard 差：Hard 题可能本身更难，这个混淆在他们的设定里没有单独分离。**[读]**

**匹配程度：** 设定名称现成（oracle），差值本身没有名称。

**建议：改名为 "oracle gap"（或 "oracle inflation"），** 即 oracle 条件下的 inflation，引 Liu et al. 与 LongMemEval 的 oracle 设定。按第 4 节推导，oracle 条件下 D = 1，这个量只剩 a 的层间差，即题目难度差。"oracle" 这个名字本身就告诉读者它是对照条件，比 "difficulty gap" 更省解释。

---

## 16. "compaction"（LLM 反复重写一份滚动摘要）

**既有名称。**
- 产品文档已经把它当标准名：
  - Anthropic API 的 **Compaction**：在服务端由 Claude 写出摘要，替换对话中较早的轮次；分为 on-demand 和 token-threshold 两种。它与 *context editing*（按规则清除旧的工具结果或 thinking，不做摘要）分开。**[读]** https://platform.claude.com/docs/en/build-with-claude/compaction
  - OpenAI Responses API 的 **compaction**：用来缩小上下文、保留后续轮次所需的状态，但返回的是加密、不可读的 compaction item，而不是可读摘要。**[读]** https://developers.openai.com/api/docs/guides/compaction
  - Claude Code 有 /compact 和 auto-compaction。**[读]** https://code.claude.com/docs/en/slash-commands
  - OpenAI Codex 的 /compact 本次没打开官方说明。**[未核实]**
- 学术名称：
  - **recursive summarization**（Wang et al.，"Recursively Summarizing Enables Long-Term Dialogue Memory"，已被 *Neurocomputing* 接收）。**[读]** https://arxiv.org/abs/2308.15022
  - MemGPT 的 **recursive summary**（用已有摘要加被逐出的消息生成新摘要），以及 *memory pressure* 警告。**[读]** https://ar5iv.labs.arxiv.org/html/2310.08560
  - **context compression**（ACON, ICML 2026）。**[读]** https://arxiv.org/abs/2510.00615
  - **context collapse** 与 **brevity bias**（ACE, Zhang et al.）：要求 LLM 在每一步完整重写累积上下文时，上下文会坍缩成更短、信息更少的摘要。例子是 AppWorld 上上下文从 18,282 token 一步缩到 122 token，准确率从 66.7 跌到 57.1，低于不做适应的基线 63.7。**[读]** https://arxiv.org/abs/2510.04618

**匹配程度：** "compaction" 是产品界的通用名；学术界更常说 recursive summarization / context compression。ACE 的 context collapse 是和我们最接近的已命名失败模式，但它说的是长度和细节的丢失，我们说的是内容向先验漂移。

**建议：保留 "compaction"，** 首次出现写 "compaction (recursive summarization of the history; Wang et al.; Packer et al.)"，并引 Anthropic / OpenAI 文档说明这是部署中的标准操作。要注明我们的 compaction 产出的是可读摘要，OpenAI 的 compaction 产出的是不透明 item。在 related work 里应把 ACE 的 context collapse / brevity bias 作为最近的已命名现象来引，并说明差别：他们关注信息量的坍缩，我们关注信息的选择，即保留什么、偏向谁的先验。

---

## 17. "iterated learning" 与 "reconstructive memory"

**来源核对。**
- **Griffiths & Kalish 2007**（*Cognitive Science* 31:441–480）：学习者从后验采样时，iterated learning 收敛到一个完全由先验决定的分布，此时这个过程就是 Gibbs sampling；学习者取 MAP 时，结果同时受先验和代际传递的信息量（即 bottleneck）影响，对应 EM 的一种变体。**[读]** 作者 PDF（首页与摘要）。
- **Zhu & Griffiths 2024**：*iterated in-context learning*，把推断串成链，从 LLM 的先验中采样，用于引出 LLM 的先验。**[读]** https://arxiv.org/abs/2406.01860 （venue **[未核实]**）
- **Ren et al., NeurIPS 2024**：用 Bayesian iterated learning 解释 LLM 自我演化中的 **bias amplification**，并提出加入 interaction phase 做过滤。**[读]** https://arxiv.org/abs/2404.04286
- **Perez et al., ICLR 2025**：LLM 的 "telephone game"，文本在 transmission chain 中被拉向 **(cultural) attractors**；单次输出中可以忽略的偏差，在迭代中会被放大；指令越开放，吸引效应越强。**[读]** https://arxiv.org/abs/2407.04503
- **Acerbi & Stubbersfield 2023**：见第 13 节。**[读]**
- **Shumailov et al.**：**model collapse**，即用生成数据递归训练会让原始分布的尾部消失。**[读 arXiv 版]** https://arxiv.org/abs/2305.17493 ；Nature 2024 版本没打开，**[未核实]**。
- **Bartlett 1932**（*Remembering*，serial reproduction / reconstructive memory）没有打开原书，**[未核实]**；Koriat & Goldsmith 1996 和 Acerbi & Stubbersfield 2023 都引用了它。

**建议：保留两个名称。** 可以借两个词：(i) **attractor**（Perez et al. 2025）来描述先验作为 compaction 链的不动点；(ii) **transmission chain / serial reproduction**（Bartlett；Acerbi & Stubbersfield）来称呼"反复 compaction"的实验设计。论文的"记忆漂向先验"正是 Griffiths & Kalish 在后验采样条件下的定理，MAP 条件下还取决于 bottleneck 的大小。这和 PI 指令里"收紧长度预算、拉长链"的思路一致，可以直接引来支撑这个设计。

---

## 附：可顺带借用的现成名称

- **knowledge leakage**（LV-Eval）：指 benchmark 题目可以不读上下文就答对的问题。
- **Prior Knowledge Filtering**（100-LongBench）：剔除可猜题的做法，与我们"分层而不剔除"的做法形成对照。
- **Q-only / P-only baselines**（Kaushik & Lipton 2018）与 **hypothesis-only baseline**（Poliak et al. 2018）。Kaushik & Lipton 明确建议 benchmark 作者报告这类基线，可以作为我们"memory benchmark 应报告 closed-book 基线"这一建议的直接先例。**[读]** https://ar5iv.labs.arxiv.org/html/1808.04926 ，https://ar5iv.labs.arxiv.org/html/1805.01042
- **selective accuracy / coverage**（Joren et al. 2025；selective prediction 文献）对应 free-report 下的 output-bound / input-bound 指标。

---

## 汇总表

| 我们的术语 | 建议 | 主要来源 |
|---|---|---|
| prior | 保留；首次出现注明 parametric / closed-book knowledge，并区分答案层面与分布层面的 prior | ClashEval (Wu et al. 2024)；Du et al. 2024；Griffiths & Kalish 2007 |
| guess rate g | 改名为 **closed-book accuracy**（逐题 g_i），保留记号 g；引 P_Correct，并说明 g 对应 3PL 的 c_i | Roberts et al. 2020；Gekhman et al. 2024 (SliCK)；IRT 3PL |
| delivery rate D | 改名为 **evidence recall**（若 judge 判"是否足以回答"则用 **sufficient-context rate**），保留 D | RAGAS context recall；LongMemEval Recall@k；Joren et al. 2025 |
| P(correct) 分解 | 保留；点明是 knowledge-or-guessing / high-threshold 混合模型 | Frary 1988；Erdfelder et al. 2011（2HT）；Joren et al. 2025 |
| prior-resistant / prior-answerable | 保留；注明等于 SliCK 的 Unknown / Known，方法同 Easy/Hard 切分 | Gekhman et al. 2024；Gururangan et al. 2018；100-LongBench |
| inflation | 保留；引 Easy–Hard 差与 knowledge leakage | Gururangan et al. 2018；LV-Eval |
| counter-prior accuracy (CPA) | 保留（或改称 Acc_R）；注明与 ClashEval 1 − prior bias 和 counter-memory 的区别 | ClashEval；Xie et al. 2024；Longpre et al. 2021 |
| prior-corrected score (PCS) | 保留；说明是逐题机会水平为 g_i 的 formula score / κ 式校正；注意 IDK 计分与 Frary 不同 | Frary 1988；Cohen 1960；Open LLM Leaderboard normalization；Kalai et al. 2025 |
| native vs forced | **改名为 free-report vs forced-report**（report option），配套用 input-bound / output-bound 指标 | Koriat & Goldsmith 1996；SimpleQA；Frary 1988 |
| Youden's index（不可答题） | 保留；注明 = hit − false alarm（Pr），false-alarm 项即 ARSP | Youden 1950；Snodgrass & Corwin 1988（未核实）；Wen et al. 综述 |
| congruent / incongruent | 保留，首次写 prior-congruent / prior-incongruent；对应 context-memory conflict / counter-memory | van Kesteren et al. 2012；Xu et al. 2024；Xie et al. 2024 |
| minimal pair | 保留；可借用 NoCha 的 pair accuracy | Marvin & Linzen 2018；BLiMP；NoCha |
| retention gap ΔR | 保留；引传递链实验的 proportion retained（consistency bias） | Acerbi & Stubbersfield 2023 |
| belief gap ΔK | 保留；关联 memorization ratio / context preference / susceptibility | Longpre et al. 2021；ClashEval；Du et al. 2024 |
| difficulty gap | **改名为 oracle gap**（oracle 条件下的 inflation） | Liu et al. (Lost in the Middle)；LongMemEval oracle retrieval |
| compaction | 保留；注明即 recursive summarization；related work 引 context collapse | Anthropic / OpenAI compaction 文档；Wang et al.；MemGPT；ACE |
| iterated learning / reconstructive memory | 保留；可借 attractor 与 transmission chain 两词 | Griffiths & Kalish 2007；Perez et al. 2025；Ren et al. 2024；Bartlett 1932（未核实） |

## 未核实或只读到二手资料的条目

- Snodgrass & Corwin 1988（原文未开）；Youden 1950、Cohen 1960、Lord 1980 / Birnbaum 1968（只读了 Wikipedia）；Bartlett 1932、Kashima 2000（只读到 Acerbi & Stubbersfield 的引用）；Shumailov et al. 的 Nature 2024 版本（只读了 arXiv 版）；OpenAI Codex 的 /compact 说明。
- 以下 venue 没有从原页面确认：Gururangan（NAACL 2018）、Poliak（*SEM 2018）、Kaushik & Lipton（EMNLP 2018）、Roberts（EMNLP 2020）、RULER、∞Bench、NoCha、LV-Eval、LongBench v2、BLiMP、Wen et al. 综述、AbstentionBench、Zhu & Griffiths 2024、Lost in the Middle（页面暗示 TACL）。
- 已从页面或会议记录确认的 venue：Longpre（EMNLP 2021）、Xie（ICLR 2024）、Xu 综述（EMNLP 2024）、ClashEval（NeurIPS 2024 D&B）、Du et al.（ACL 2024）、Zhou et al.（EMNLP 2023 Findings）、Gekhman（EMNLP 2024）、Mallen（ACL 2023）、100-LongBench（Findings ACL 2025）、LongMemEval（ICLR 2025）、Joren et al.（ICLR 2025）、RGB（AAAI 2024）、Abstain-QA（COLING 2025）、Ren et al.（NeurIPS 2024）、Perez et al.（ICLR 2025）、ACON（ICML 2026）、Frary 1988、Koriat & Goldsmith 1996、van Kesteren et al. 2012、Acerbi & Stubbersfield 2023、Griffiths & Kalish 2007、Erdfelder et al. 2011。
