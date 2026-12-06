# Tal Linzen 论文集（写作参考）

收集于 2026-12-01，用来看 Linzen 组怎么把一个项目写成顶会论文。分析见 [FRAMING.md](FRAMING.md)。

- 论文清单来自 ACL Anthology 上 Linzen 的作者页（共 78 条），非 ACL 的会议用 OpenAlex 补查。
- PDF 都是 ACL Anthology 上的正式发表版，在 `pdf/` 里。
- 代码仓库都取自论文正文里的链接。每个仓库都在 GitHub 上查过：存在，并且有代码或数据。星标和许可证是 2026-12-01 的查询结果。代码没有运行过，能否复现没有验证。

## 分组

- **A 组，同类论文**：现有评测把两种来源混在一起；论文构造受控测试把它们分开，并给出修正。和我们的论文最接近。
- **B 组，他的典型范式**：把语言学或认知科学里的争论变成一个可测的模型实验。
- **C 组，话题相邻**：记忆、生成同质化。

## 清单

正文页数指 References 之前的页数；TACL 期刊没有 8 页限制，不列。

| 编号 | 论文 | 发表 | 正文 | 代码 | 为什么选 |
|---|---|---|---|---|---|
| A1 | Marvin & Linzen. *Targeted Syntactic Evaluation of Language Models* | EMNLP 2018 长文 | 8 页 | [BeckyMarvin/LM_syneval](https://github.com/BeckyMarvin/LM_syneval)（MIT，★45） | perplexity 把搭配、语义、句法混在一起；用最小对单独测句法 |
| A2 | McCoy, Pavlick & Linzen. *Right for the Wrong Reasons: Diagnosing Syntactic Heuristics in Natural Language Inference* | ACL 2019 长文 | 9 页 | [tommccoy1/hans](https://github.com/tommccoy1/hans)（MIT，★132） | 测试集高分可能来自启发式；HANS 里启发式必然答错。和我们"答对可能来自先验"的论证结构最像 |
| A3 | Min, McCoy, Das, Pitler & Linzen. *Syntactic Data Augmentation Increases Robustness to Inference Heuristics* | ACL 2020 短文 | 5 页 | [Aatlantise/syntactic-augmentation-nli](https://github.com/Aatlantise/syntactic-augmentation-nli)（MIT，★17） | HANS 的续篇。给两个竞争假设起名，写出各自的预测，再用实验区分 |
| A4 | Kim & Linzen. *COGS: A Compositional Generalization Challenge Based on Semantic Interpretation* | EMNLP 2020 长文 | 9 页 | [najoungkim/COGS](https://github.com/najoungkim/COGS)（MIT，★64） | 同分布测试 96–99%，泛化测试 16–35%。随机种子带来的方差也作为发现报告 |
| A5 | Dziri, Rashkin, Linzen & Reitter. *Evaluating Attribution in Dialogue Systems: The BEGIN Benchmark* | TACL 2022 | — | [google/BEGIN-dataset](https://github.com/google/BEGIN-dataset)（已归档，可下载，★39） | 给评测指标做元评测：指标依赖词面重合这种伪相关 |
| A6 | McCoy, Smolensky, Linzen, Gao & Celikyilmaz. *How Much Do Language Models Copy From Their Training Data? Evaluating Linguistic Novelty in Text Generation Using RAVEN* | TACL 2023 | — | [tommccoy1/raven](https://github.com/tommccoy1/raven)（MIT，★6） | 生成的文本好，可能是从训练数据复制来的。"功劳该算给谁"的论证和我们相同 |
| A7 | Tjuatja, Neubig, Linzen & Hao. *What Goes Into a LM Acceptability Judgment? Rethinking the Impact of Frequency and Length* | NAACL 2025 长文 | 8 页 | [lindiatjuatja/morcela](https://github.com/lindiatjuatja/morcela)（★2） | 常用公式 SLOR 对长度和词频的校正是固定的，而且校正过头；改为从数据估计。最新的 ARR 格式，有 Limitations 一节 |
| B1 | Linzen, Dupoux & Goldberg. *Assessing the Ability of LSTMs to Learn Syntax-Sensitive Dependencies* | TACL 2016 | — | [TalLinzen/rnn_agreement](https://github.com/TalLinzen/rnn_agreement)（MIT，★62） | "针对性评测"这条路线的起点：自然语料里多数例子太容易，要看有干扰名词的难例 |
| B2 | McCoy, Frank & Linzen. *Does Syntax Need to Grow on Trees? Sources of Hierarchical Inductive Bias in Sequence-to-Sequence Networks* | TACL 2020 | — | [tommccoy1/rnn-hierarchical-biases](https://github.com/tommccoy1/rnn-hierarchical-biases)（★23） | 训练数据同时符合两条规则，只在测试的关键例句上分开，以此测归纳偏置 |
| B3 | Yedetore, Linzen, Frank & McCoy. *How poor is the stimulus? Evaluating hierarchical generalization in neural networks trained on child-directed speech* | ACL 2023 长文 | 9 页 | [adityayedetore/lm-povstim-with-childes](https://github.com/adityayedetore/lm-povstim-with-childes)（★6） | 把语言习得里"刺激贫乏"的争论变成模型实验；负结果写成对这场争论的证据 |
| B4 | Linzen. *How Can We Accelerate Progress Towards Human-like Linguistic Generalization?* | ACL 2020 主题论文 | 短 | 无（立场论文） | 他对"同分布评测"的总批评（他叫 PAID），是 A 组背后的立场 |
| C1 | Armeni, Honey & Linzen. *Characterizing Verbatim Short-Term Memory in Neural Language Models* | CoNLL 2022 | — | [KristijanArmeni/verbatim-memory-in-NLMs](https://github.com/KristijanArmeni/verbatim-memory-in-NLMs)（★3） | 借用人类短时记忆实验的范式，区分 LM 记住的是原词还是要点 |
| C2 | Timkey & Linzen. *A Language Model with Limited Memory Capacity Captures Interference in Human Sentence Processing* | Findings of EMNLP 2023 | — | [wtimkey/cue-based-retrieval-rnn](https://github.com/wtimkey/cue-based-retrieval-rnn)（MIT，★3） | 记忆容量受限的模型更像人。"瓶颈"和我们的压缩有关。Findings，不是主会 |
| C3 | Wang, Pan, Linzen & Black. *Multilingual Prompting for Improving LLM Generation Diversity* | EMNLP 2025 主会 | 9 页 | [仓库](https://github.com/mangocyann/Multilingual-Prompting-for-Improving-LLM-Generation-Diversity)只有一个写着 "Coming Soon" 的 README，**代码实际未发布** | 生成同质化，对应 ACL 2027 的同质化主题 |

## 没有下载的

- Lovering, Jha, Linzen & Pavlick. *Predicting Inductive Biases of Pre-Trained Models*. ICLR 2021。[OpenReview](https://openreview.net/forum?id=mNtmhaDkAr)，代码 [cjlovering/predicting-inductive-biases](https://github.com/cjlovering/predicting-inductive-biases)（★10）。OpenReview 要求人机验证，arXiv 当时限流，所以没下载。论点：一个特征越容易从表示里提取，模型就越会用它。这和"先验决定留下什么"相通。需要的话请手动下载放进 `pdf/`。
- 标题里直接写零结果的例子：Huang et al. *Large-scale benchmark yields no evidence that language model surprisal explains syntactic disambiguation difficulty*，Journal of Memory and Language。期刊论文，没有收。
- 同样是结论句标题：van Schijndel, Mueller & Linzen. *Quantity doesn't buy quality syntax with neural language models*，EMNLP 2019。正文没有给自己的代码仓库，没有收。
