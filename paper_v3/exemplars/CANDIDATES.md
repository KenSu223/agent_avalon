# 范文候选：ACL / COLM 2025–2026 获奖或 spotlight 论文

2026-12-01 整理。目的：从中挑 3 到 5 篇放进本文件夹，作为 paper_v3 的写作模板。

## 怎么看奖项

- **ACL 没有 spotlight。** 等级从高到低是 Best Paper、Outstanding Paper、Best Theme / Resource / Social Impact，然后是 SAC Highlight。
- **COLM** 有 Outstanding Paper 和 Spotlight 两级。
- 奖项都核对过官方页面：
  - [ACL 2025 awards](https://2025.aclweb.org/program/awards/)
  - [ACL 2026 best papers](https://2026.aclweb.org/program/best_papers/) 和 [ACL 2026 SAC highlights](https://2026.aclweb.org/program/sac_highlights/)
  - [COLM 2025 accepted papers](https://colmweb.org/2025/AcceptedPapers.html) 和 [COLM 2026 accepted papers](https://colm.eventhosts.cc/Conferences/2026/AcceptedPapers)

## 我们的文章属于哪一类

- **形式**：指出一个评测量错了东西，给出修正的计分方法，再用受控刺激（最小对）定位问题出在哪一步。
- **内容**：记忆、先验压过证据、同质化 / 知识坍缩。

下面按"适合当写作模板的程度"排序。前 5 篇是我建议放进本文件夹的。

## A. 建议作为模板（形式最像）

| # | 论文 | 会议与奖项 | 像在哪里 | 学它什么 |
|---|---|---|---|---|
| 1 | **Hidden in plain sight: VLMs overlook their visual representations**（Fu, Bonnen, Guillory, Darrell）[arXiv 2506.08008](https://arxiv.org/abs/2506.08008) | COLM 2025 **Outstanding Paper** | 信息在流水线前段（视觉编码器）里明明还在，最终答案却被 LLM 的语言先验决定；论文逐层定位损失发生在哪。我们的第二部分正是"压缩时删得一样多，先验在读取时进入"。 | 怎样用"定位瓶颈"的逻辑组织 Results，每一节回答一个"在哪一步"的问题。 |
| 2 | **Fairness through Difference Awareness: Measuring Desired Group Discrimination in LLMs**（Wang, Phan, Ho, Koyejo）[arXiv 2502.01926](https://arxiv.org/abs/2502.01926) | ACL 2025 **Best Paper** | 现有基准量的是一个过窄的概念；提出新指标，并把基准分成描述性和规范性两类；指出常用的缓解办法反而有害。 | "测量批评 + 新指标 + 对已有基准的分类"的叙事。对应我们的"可猜 / 抗先验"题目划分和修正分数。 |
| 3 | **Pattern Recognition or Medical Knowledge? The Problem with Multiple-Choice Questions in Medicine**（Griot et al.）[ACL 2025.acl-long.266](https://aclanthology.org/2025.acl-long.266/) | ACL 2025 main，**SAC Highlight** | 用一个虚构器官出题：模型平均 64%，医生只有 27%。说明分数来自捷径而不是被测能力。和我们"空记忆的读者也能答对很多题"是同一个论证。 | 怎样用一个反直觉的数字开篇并一路撑住论点；怎样用虚构内容做对照。奖项级别低于前两篇。 |
| 4 | **A Theory of Response Sampling in LLMs: Part Descriptive and Part Prescriptive**（Sivaprasad, Kaushik, Abdelnabi, Fritz）[arXiv 2402.11005](https://arxiv.org/abs/2402.11005) | ACL 2025 **Best Paper** | LLM 的输出被拉向一个概念的"理想值"，而不只是统计上的典型值；借用认知科学的原型理论，并在新造的概念上做受控实验。 | 用认知科学框架提出现象、再用受控刺激验证的写法。对应我们的迭代学习 / Bartlett 框架和最小对。附录很长，主体仍是 8 页。 |
| 5 | **What AI Benchmarks Actually Measure: Adapting Convergent and Discriminant Validity to Interrogate Fifty-Six AI Benchmarks**（Desai, Truong, Wallach, Koyejo et al.）[arXiv 2609.08812](https://arxiv.org/abs/2609.08812) | COLM 2026 **Spotlight** | 用效度分析检查 56 个基准；例如 BBQ 准确率和推理基准更相关，和其他偏见基准反而不相关。即"基准量到的是别的东西"。 | 怎样把"量错了"讲成一个可检验的效度问题，以及跨很多基准时图表怎么做到一图一信息。 |

## B. 内容很近，适合学框架或放进 Related work

| # | 论文 | 会议与奖项 | 和我们的关系 |
|---|---|---|---|
| 6 | **Memory efficiency and resource-rational encoding in sentence processing**（Xu, Dillon, Futrell）[ACL 2026.acl-long.1550](https://aclanthology.org/2026.acl-long.1550/) | ACL 2026 **Best Paper** | 把记忆当作有限资源，背后的理论认为工作记忆会**优先**编码出乎意料的成分。这和"压缩会丢掉意外事实"的直觉相反，正好可以用来定位我们的结果（删除对先验不敏感）。形式是认知建模，不适合当结构模板。 |
| 7 | **Language Models Resist Alignment: Evidence From Data Compression**（Ji et al.）[arXiv 2406.06144](https://arxiv.org/abs/2406.06144) | ACL 2025 **Best Paper** | "弹性"：继续微调后，模型会回到预训练形成的分布。这是"回归预训练先验"在另一个场景的版本。 |
| 8 | **Planted in Pretraining, Swayed by Finetuning: A Case Study on the Origins of Cognitive Biases in LLMs**（Itzhak, Belinkov, Stanovsky）[arXiv 2507.07186](https://arxiv.org/abs/2507.07186) | COLM 2025 **Spotlight** | 用因果设计区分偏差来自预训练、指令微调还是随机种子。我们"先验在写入还是读取时进入"的问题可以照它的设计来讲。 |
| 9 | **Llama See, Llama Do: A Mechanistic Perspective on Contextual Entrainment and Distraction in LLMs**（Niu et al.）[arXiv 2505.09338](https://arxiv.org/abs/2505.09338) | ACL 2025 **Outstanding Paper** | 上下文和先验的竞争：反事实上下文的影响更强。属于 knowledge-conflict 一线，适合放进 Related work。 |
| 10 | **ImplicitMemBench: Measuring Unconscious Behavioral Adaptation in Large Language Models**（Qin et al.）[arXiv 2604.08064](https://arxiv.org/abs/2604.08064) | ACL 2026 **Best Resource** + SAC Highlight | 获奖的记忆评测，用认知科学的构念（程序性记忆、启动、条件反射）组织基准。主题最近，但它是资源论文，形式和我们不同。 |
| 11 | **Losing our Tail, Again: (Un)Natural Selection & Multilingual LLMs**（Vanmassenhove）[ACL 2026.acl-long.532](https://aclanthology.org/2026.acl-long.532/) | ACL 2026 **SAC Highlight**，oral | 立场论文：分布的长尾在消失。适合我们投"同质化与知识坍缩"主题时在引言和结论里借用框架，不适合当结构模板。 |
| 12 | **Fluid Language Model Benchmarking**（Hofmann et al.）[arXiv 2509.11106](https://arxiv.org/abs/2509.11106) | COLM 2025 **Spotlight** | 用项目反应理论按题目估计难度来改进评测。我们按题目估计"可猜概率"，思路相近。 |

## C. 主题几乎一样，但没有获奖

- **100-LongBench**（ACL 2025 Findings，[2025.findings-acl.903](https://aclanthology.org/2025.findings-acl.903)）：把基础知识和长上下文能力分开计分。我们已经引用（`yang-etal-2025-100`）。
- **Mem2ActBench**（ACL 2026 main，[2026.acl-long.370](https://aclanthology.org/2026.acl-long.370/)）：明确要求每道题不能只靠参数知识回答，并评测了 7 个记忆框架。**我们还没引用，建议加进 Related work 的 "Controlling for the prior" 一段。**
- **Agentic Memory: Learning Unified Long-Term and Short-Term Memory Management for LLM Agents**（ACL 2026，SAC Highlight）：记忆管理方法论文，可作为被评测的系统类型引用。
- **MEMENTO: Teaching LLMs to Manage Their Context**（COLM 2026 Spotlight）：上下文管理，和压缩相邻。

## 范围外，但很像

不在 ACL / COLM，只列出备查：

- **When LLMs Play the Telephone Game**（ICLR 2025，[arXiv 2407.04503](https://arxiv.org/abs/2407.04503)）：LLM 传递链中的文化吸引子，是迭代学习框架最直接的先例。
- **What and Whose Knowledge? Measuring Epistemic Diversity in LLMs**（EMNLP 2026，[arXiv 2510.04226](https://arxiv.org/abs/2510.04226)）：用大规模审计测知识坍缩。

## 没有找到的

ACL / COLM 2025–2026 中，没有一篇获奖论文同时讲"agent 记忆 + 先验"。最接近的组合是：

- 形式：#1 到 #3；
- 内容：#6、#7、#10。

## 核实程度

- 奖项：都来自上面列出的官方页面。
- 论文内容：来自 arXiv 或 Anthology 的摘要，没有通读全文。
- COLM 2025 的 spotlight 标记：页面后半部分只有模型摘要，可能有漏掉的 spotlight。
