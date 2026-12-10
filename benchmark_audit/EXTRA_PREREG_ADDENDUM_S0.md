# 补充实验预先登记的附录：替代 S0 与数据来源（Track 2、3；2026-12-06）

**在任何 Llama 第二 reader 调用和任何 LongMemEval 系统调用之前提交。**PI 已在对话中批准：
- 替代 S0 方案：离线逐字节一致加同期在线抽样复现，门槛 0.95，达不到就停下；
- 为此把预算上限提高到 $705。

本附录**不修改** [EXTRA_PREREG.md](EXTRA_PREREG.md) 的任何估计量和 SR1–SR9、LB0–LB4 判定规则，只替换运行手册 A2.5 中依赖响应缓存的条件，并写明缺失的原始数据用什么代替。

## 0. 为什么需要
- **响应缓存丢失**：`cache/llm_cache.sqlite` 只存在于已经停用的旧代理机器上。PI 确认无法找回。运行手册 A2.5 的"缓存命中率 ≥ 0.99"无法检验。
- **原始基准数据缺失**：`benchmark_audit/data/` 同样只在旧机器上，被 gitignore，本机没有：
  - LoCoMo `locomo10.json`；
  - MemoryAgentBench parquet；
  - LongMemEval `longmemeval_oracle.json`。
- **不受影响的部分**：实验 A 真正要用的数据都已提交：
  - 49 组上下文（`results_v2_packed/`）；
  - Qwen 的全部回答（`method/results/protocols_*`）；
  - 闭卷审计行，含题目原文（`benchmark_audit/results/closed_book_*`）；
  - 参照系统行，含当年发送的上下文（`method/results/refsys_*_F.jsonl`）。

## 1. 替代 S0（Track 2，替换 A2.5 中依赖缓存的条件）

### (a) 离线逐字节一致（`method/s0_reader_identity.py`，免费），以下全部满足才算通过：
1. **条目重建**：
   - 从提交的闭卷审计行重建可答条目；
   - id 集合与已提交的 Qwen 闭卷抽样完全相同；
   - 每个 Empty 参照系统行的题目文本和标准答案都被逐字复现。
2. **存档请求复现**：`prompts/exemplars/` 中 Track 2 复用的每一个调用点的真实请求，都要被新脚本（模型设为 Qwen3-235B）逐字节重建。这些请求在存档时都对照缓存核实过（`verified_in_cache: true`）。调用点包括：
   - 闭卷抽样 F1、F2、F0_T1、E_T1；
   - 参照系统的 π_F 与追问；
   - protocols 的 π_F、π_F+R；
   - 原生 π_A（主系统、@thr64k、full_history）；
   - π_A 评判；
   - 拒答分类器。
3. **上下文完整性**：49 个配置的每一行（解压后的 `results_v2/`）都要满足：
   - 上下文长度等于运行时记在 `method/results/protocols_*` 里的 `ctx_chars`；
   - id、题目、标准答案一致；
   - 存下的 Qwen π_A 回答与已提交的 `pred_A` 一致。

### (b) 分析复现
与运行手册 A2.5 相同，不变：`analyse_second_reader.py --reader qwen` 复现 `protocol_analysis.json`、`robustness_analysis.json` 的关键数值，差 < 0.001。

### (c) 同期在线抽样复现（`method/s0_reader_live.py`，约 $1–2）
- 在三个基准（LoCoMo 第 1–4 类、RULER-QA1、QA2）上，各从全部配置的（配置，可答题）对中均匀抽 150 对（seed 2026）。
- 用 Qwen3-235B 按 π_F 重新作答（请求同 `protocols.py`），按主实验的方式评判。
- **复现率** = correct_F 与已提交结果一致的比例；失败的调用算作不一致。
- **门槛：合并 ≥ 0.95。**

### 顺序与停止
- (a) → (b) → (c) → 阶段 2-0。
- 任一项不通过：停下，不发任何 Llama 调用，记进运行手册偏离记录并报告 PI。

## 2. 缺失原始数据的替代来源
- **闭卷抽样的条目**（阶段 2-0）：
  - 从 `benchmark_audit/results/closed_book_qwen3-235b-a22b-2507.jsonl`（proto forced）重建；
  - 这些行存的正是 `closed_book.load_*` 生成的条目字典（id、bench、sub、q、gold、qtype、abstention）；
  - 由 §1(a) 第 1 条核验。
- **参照系统的上下文**（阶段 2-0）：直接使用 `method/results/refsys_<system>_F.jsonl` 中保存的上下文，也就是主实验当年发送的上下文；由 §1(a) 第 2 条核验。
- **长上下文对照**（阶段 2-4，SR8）：需要 RULER 原文档。
  - 下载：只从 HuggingFace 官方数据集 `ai-hyz/MemoryAgentBench` 下载 `Accurate_Retrieval` 这一个文件，放进 `benchmark_audit/data/`（已 gitignore，不再分发）。项目说明里 MemoryAgentBench 是 MIT 许可、属于优先使用的数据。
  - 下载后先核验，两条都满足才使用：
    1. RULER-QA1、QA2 的题目和标准答案与已提交的闭卷审计行逐字一致；
    2. 按 `rescore.py` 的方式切成 1,000 词的块后，每个 RULER 行的 oracle、bm25_ev、bm25_noev 上下文都与已提交的参照系统上下文逐字节相同。
  - 拿不到文件或核验不通过：按 EXTRA_PREREG §A.3 记 SR8 为"未检验"。
- **LongMemEval 一致性核对**（Track 3 B1）：
  - `longmemeval_oracle.json` 不在本机，也不在 PI 授权下载的范围内。
  - 改为与已提交的闭卷审计 LongMemEval 行逐题核对。这些行是审计时从 oracle 文件生成的，正是 ĝ 和 R_D5 所用的条目；`q` 中含日期和题目，此外有 `gold`、`qtype`。
  - 核对字段与 B1 相同：question_id、question、answer、question_type、question_date。
  - 剔除规则不变：不一致的题从 ĝ 和分层中剔除；超过 5% 停下。

## 3. 文件命名
`method/results_llama/` 下的输出沿用主实验的文件名，使 `protocol_analysis`、`robustness_analysis` 和 Track 0 的脚本在 `RES = method/results_llama` 下原样读取：
- `protocols_<bench>_<system>.jsonl`；
- `refsys_<system>_F.jsonl`、`refsys_<system>_Freask.jsonl`；
- `prior_draws_llama3-3-70b-instruct*.jsonl`。

读题模型写在每行的 `reader` 字段。长上下文对照的文件名带 k 和读题模型，例如 `refsys_bm25_ev_k<k>_qa1_llama_F.jsonl`。

## 4. 对 A.1 的补充
- 阶段 2-0 的评测 prompt 抽样之后，按 `reask.py evalprior` 对 Llama 被正则判为拒答的抽样再追问一次，输出 `prior_draws_llama3-3-70b-instruct_evalprompt_reask.jsonl`。
- 原因：`protocol_analysis.analyse` 用它作为 π_F+R 下 PCS 的猜对率 g''，与主实验相同；A.1 没有列出这一步。
- 花费很小，只追问被判为拒答的抽样。

## 5. Track 3 的运行环境
- 旧机器上的 `fw-env` 和本地 CPU embedding 服务（bge-small-en-v1.5，127.0.0.1:8002）都已不在。
- **库**：按 `prompts/library/MANIFEST.json` 记录的版本重装：mem0ai 2.2.1、llama-index-core 0.14.25、langchain 1.4.3 等。装好后，存档的含 prompt 源文件必须与 MANIFEST 中的 sha256 逐一相同，否则停下。
- **embedding 服务**：用 `BAAI/bge-small-en-v1.5` 在 CPU 上重建 embedding 服务，接口与 `frameworks.py` 的调用相同（OpenAI 兼容的 `/v1/embeddings`）。
- 实验 B 的系统运行本来就是新运行，不与旧运行逐字比较；环境差异如实写进附录。

## 6. 披露
- 登记前看过的内容：Track 0 和论文已发表的 Qwen 结果。
- 没有看过的内容：任何 Llama 第二 reader 结果、任何 LongMemEval 系统结果。
- 脚本只做过 dry-run 和离线检查。
