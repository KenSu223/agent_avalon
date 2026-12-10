# Agent-memory 论文如何形式化其方法：记号调研（notation survey）

调研日期：2026-12-10。目的：为我们的 ACL 2027 论文（memory benchmark 上的 D / g 分解 + prior-conflict 受控实验）挑选一套社区已在使用的记号，替换方法节里的大段 prose。

## 0. 方法说明（怎么读的、哪些没核实）

- 每篇论文都实际打开了全文：2023-12 以后的用 `https://arxiv.org/html/<id>`，更早的用 `https://ar5iv.labs.arxiv.org/html/<id>`。抽取时把 LaTeXML 的 `<math alttext>` 原样还原成 LaTeX，所以下面第 2 节的公式是 **逐字（verbatim）的 alttext**，只删掉了公式编号。
- "#eq" 一栏统计的是 LaTeXML 的 display equation（`ltx_equation` / `ltx_eqn_table`），用脚本自动计数；括号里另注附录中的数目。"0 (inline)" 表示只有行内数学、没有编号公式。
- 第一作者用 arXiv export API 核对过（表中 "X et al." 均与 arXiv 当前版本一致）。
- Venue 一栏来自 Semantic Scholar 元数据（2026-12-10 批量查询），**未逐一与会议论文集核对**，标为 `S2:`。只有 RMM 通过 ACL Anthology 页面（2025.acl-long.413）确认。引用数也来自同一次 S2 查询，只作量级参考。
- 两篇的 arXiv 标题已变：2508.03341（Nemori）现名 *What Deserves Memory: Adaptive Memory Distillation for LLM Agents*，正文仍称方法为 Nemori；2505.00675（Du et al.）现名 *Rethinking Memory in LLM based Agents: Representations, Operations, and Emerging Topics*（原标题 *Rethinking Memory in AI: Taxonomy, Operations, Topics and Future Directions*）。我读的是当前版本。
- **UNVERIFIED / 未读**：MemOS 的短版 2505.22101 没打开（只读了 2507.03724 长版）；MemGPT 只读了 ar5iv 渲染的版本（可能不是最新版）；Reflexion 等未列入用户清单的经典论文没有读。
- 用户清单之外，补充读了 6 篇有正式记号、对我们有用的论文：RMM（ACL 2025）、MEM1、Bae et al. 2022 *Keep Me Updated!*（S2: EMNLP 2022）、LD-Agent *Hello Again!*（S2: NAACL）、以及 prior-vs-context 方向的 ClashEval 和 *Sufficient Context*（它们给出了我们 guess rate g 和 evidence 指示量 D 最接近的现成记号）。

---

## 1. 总表（one row per paper）

缩写：PF = 是否有 Problem formulation / Preliminaries / Task definition 小节；Def = 是否有 Definition 环境；"—" = 论文没有给这个对象一个符号（只用 prose）。

### 1.1 系统论文（systems）

| # | Paper | Venue / 年份 (S2) · 引用 | Link | PF? / Def? | #eq（方法节） | LLM / policy 符号 | Memory 符号 | History / 输入符号 | Query / answer（gold） | 算子：write · update · read · generate |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MemGPT (Packer et al.) | S2: arXiv 2023 · 2092 | [2310.08560](https://arxiv.org/abs/2310.08560) | 无 / 无 | 0 | — | prose：main context、external context（archival / recall storage） | — | — | 全部 prose（queue manager、function executor） |
| 2 | Generative Agents (Park et al.) | S2: UIST 2023 · 6927 | [2304.03442](https://arxiv.org/abs/2304.03442) | 无 / 无 | 0 (inline) | — | "memory stream"（prose） | observations（prose） | — | 只有一个行内检索打分式；reflection、planning 为 prose |
| 3 | MemoryBank (Zhong et al.) | S2: AAAI · 985 | [2305.10250](https://arxiv.org/abs/2305.10250) | 无 / 无 | 0 (inline) | —（encoder $E(\cdot)$） | $M$（storage），$m$（memory piece），$\bm{h}_m$ | — | 当前对话上下文 $c$ 作检索 query | 检索：dense retrieval；更新：$R=e^{-\frac{t}{S}}$（Ebbinghaus） |
| 4 | Mem0 (Chhikara et al.) | S2: ECAI 2025 · 1026 | [2504.19413](https://arxiv.org/abs/2504.19413) | 无 / 无 | 0（附录 Algorithm 1） | 抽取函数 $\phi$（"implemented via an LLM"） | $M=\{m_1,\ldots,m_n\}$，$M'$；Mem0$^g$：$G=(V,E,L)$ | 消息对 $(m_{t-1},m_t)$，会话摘要 $S$，prompt $P$ | —；评测用 LLM-as-a-Judge，记作 **J** | write：$\phi(P)\to\Omega=\{\omega_i\}$；update：ADD/UPDATE/DELETE/NOOP（Alg. 1 `UpdateMemory(F,M)`）；read：top-$s$ 向量检索 |
| 5 | Zep / Graphiti (Rasmussen et al.) | S2: arXiv 2025 · 549 | [2501.13956](https://arxiv.org/abs/2501.13956) | 无 / 无 | 0 (inline) | — | $\mathcal{G}=(\mathcal{N},\mathcal{E},\phi)$，子图 $\mathcal{G}_e,\mathcal{G}_s,\mathcal{G}_c$ | episodes $n_i\in\mathcal{N}_e$，$t_{\text{ref}}$，双时间轴 $T,T'$ | query $\alpha$，context $\beta$ | read：$f(\alpha)=\chi(\rho(\varphi(\alpha)))=\beta$（search $\varphi$、rerank $\rho$、construct $\chi$） |
| 6 | A-MEM (Xu et al.) | S2: NeurIPS 2025 · 1573 | [2502.12110](https://arxiv.org/abs/2502.12110) | 无 / 无 | 10（+15 附录评测指标） | $\text{LLM}(\cdot)$，$f_{\text{enc}}$ | $\mathcal{M}=\{m_1,\ldots,m_N\}$，note $m_i=\{c_i,t_i,K_i,G_i,X_i,e_i,L_i\}$ | $c_i$（原始交互内容），$t_i$ | $q$；$\mathcal{M}_{\text{retrieved}}$ | note construction / link generation / memory evolution / retrieval，每步一个式子；生成步骤未形式化 |
| 7 | HippoRAG (Gutiérrez et al.) | S2: NeurIPS 2024 · 544 | [2405.14831](https://arxiv.org/abs/2405.14831) | 无 / 无 | 0 (inline) | LLM 记作 $L$，**检索编码器记作 $M$** | KG（节点 $N$、边 $E$、同义边 $E'$），矩阵 $\mathbf{P}$ | passages $P$ | $q$，$C_q$，$R_q$ | offline indexing / online retrieval（PPR），prose + 行内式 |
| 8 | HippoRAG 2 | S2: ICML 2025 · 344 | [2502.14802](https://arxiv.org/abs/2502.14802) | 无 / 无 | 0 | — | — | — | triples $T$，过滤后 $T'\subseteq T$ | query-to-triple + recognition memory（prose） |
| 9 | MemoryOS (Kang et al.) | S2: EMNLP 2025 · 209 | [2506.06326](https://arxiv.org/abs/2506.06326) | 无 / 无 | 5 | LLM（prose） | STM / MTM / LPM；$page_i$，$segment_i$ | $page_{i}=\{Q_{i},R_{i},T_{i}\}$ | $Q$ | read：$\mathcal{F}_{\text{Retrieval}}(STM,MTM,LPM\|Q)$；update：heat 分数驱动 |
| 10 | MemOS (Li et al., 长版) | S2: arXiv 2025 · 178 | [2507.03724](https://arxiv.org/abs/2507.03724) | 无 / 无 | 0 | — | MemCube；plaintext / activation / parameter memory | — | — | 无形式化（系统架构描述） |
| 11 | Nemori（现标题 *What Deserves Memory*；arXiv 当前版本第一作者为 Wenquan Ma，不是 "Nan"） | S2: ACL 2025(?) · 55 | [2508.03341](https://arxiv.org/abs/2508.03341) | 无 / 无（但方法节全程用式子） | 13（+5 附录） | $f_{\text{LLM}}$，$f_{\text{emb}}$，prompt $\mathcal{P}_{\cdot}$ | episodic DB $\mathcal{D}_e$，semantic DB $\mathcal{D}_s$；episodic memory $M_j$；管理系统 $\mathcal{M}$ | 消息缓冲 $\mathcal{B}_t=\{m_1,\ldots,m_z\}$，$m_i=(r_i,c_i,\tau_i)$ | $Q$；$a$ | partition / narrative / $\operatorname{Search}$ / $\operatorname{Evoke}$ / consolidation；生成 $a\leftarrow f_{\text{LLM}}(\ldots)$ |
| 12 | MemAgent (Yu et al.) | S2: ICLR · 293 | [2507.02259](https://arxiv.org/abs/2507.02259) | §2.3 概率形式化 / 无 | 4 | $\pi_\theta$ | 定长 memory $\mathbf{m}\in\mathbb{V}^M$，$\mathbf{m}^k$，$\mathbf{m}^0=\varnothing$ | chunks $\mathbf{c}^1,\ldots,\mathbf{c}^K$ | $(q,a)$；预测 $\hat{y}$ vs. gold $y$ | read $p(\mathbf{c}^k\mid\mathbf{m}^{k-1})$，write $p(\mathbf{m}^k\mid\mathbf{c}^k,\mathbf{m}^{k-1})$（overwrite） |
| 13 | Mem-α (Wang et al.) | S2: arXiv 2025 · 50 | [2509.25911](https://arxiv.org/abs/2509.25911) | §3.1.1 Task Setup / 无 | ≈5（+6 附录） | write policy $\pi_\theta$；**冻结的 generator $g$**；**固定 retriever $\phi$** | $\mathcal{M}_t$，$\mathcal{M}_0$ 为空 | $\mathcal{C}=\{c_1,\ldots,c_n\}$ | $\mathcal{Q}=\{q_1..q_m\}$；预测 $ans'_j$ vs. 参考 $ans_j$ | $\mathcal{M}_t$ 由 $T(\cdot,a^{(k)}_t)$ 逐操作更新；$ans'_j=g(q_j,\phi(\mathcal{M}_n,q_j))$ |
| 14 | Memory-R1 (Yan et al.) | S2: ACL(?) · 272 | [2508.19828](https://arxiv.org/abs/2508.19828) | "Task Formulation" 段落 / 无 | 6 | $\pi_\theta$（Memory Manager 与 Answer Agent 各一个） | $\mathcal{M}_{\text{old}}$，$\mathcal{M}_{\text{ret}}$，新内容 $m'$ | 抽取的新信息 $x$；对话集 $\mathcal{D}$ | $q$；$y$，$y_{\text{pred}}$ vs. $y_{\text{gold}}$ | update：$(o,m')\sim\pi_\theta(\cdot\mid x,\mathcal{M}_{\text{old}})$；answer：$y\sim\pi_\theta(\cdot\mid q,\mathcal{M}_{\text{ret}})$ |
| 15 | LightMem (Fang et al.) | S2: ICLR · 251 | [2510.18866](https://arxiv.org/abs/2510.18866) | §2 Preliminary / 无 | 8 | 压缩模型 $\theta$，$f_{\text{sum}}$ | $M$，$M'$，entries $E$ | raw data $D$，分段 $D^{(g)}$ | — | $D^{(g)}=f_{\text{seg}}(D;g)$，$E=f_{\text{sum}}(D^{(g)})$，$M'=f_{\text{update}}(M,R;U)$ |
| 16 | ReadAgent (Lee et al.) | S2: ICML 2024 · 207 | [2402.09727](https://arxiv.org/abs/2402.09727) | 无 / 无 | 0 | — | "gist memory"（prose） | pages | — | pagination → gisting → look-up（prose） |
| 17 | MemTree (Rezazadeh et al.) | S2: ICLR · 106 | [2410.14052](https://arxiv.org/abs/2410.14052) | 无 / 附录有 Definition、Theorem、Assumption | 4（+附录理论） | $f_{\text{emb}}$；LLM 聚合 $\text{Aggregate}$ | 树 $T=(V,E)$，节点 $v=[c_v,e_v,p_v,\mathcal{C}_v,d_v]$ | 新信息 $c_{\text{new}}$ | $q$，$e_q$ | insert：深度自适应阈值 $\theta(d)$；update：$c'_v\leftarrow\text{Aggregate}(\cdot)$；read：阈值过滤的相似度检索 |
| 18 | SeCom (Pan et al.) | S2: ICLR 2025 · 164 | [2502.05589](https://arxiv.org/abs/2502.05589) | §2.1 Preliminary / 无 | 2（方法）+5 | $f_{\text{LLM}}$；检索 $f_R$；分段 $f_{\mathcal{I}}$ | memory bank $\mathcal{M}$，unit $\bm{m}$ | $\mathcal{H}=\{\bm{c}_i\}_{i=1}^C$（$C$ 个 session），turn $\bm{t}_j=(u_j,r_j)$ | 目标请求 $u^*$；回复 $r^*$ | construction → retrieval $f_R(u^*,\mathcal{M},N)$ → generation $r^*=f_{\text{LLM}}(\cdot)$ |
| 19 | Recursively Summarizing (Wang et al.) | S2: Neurocomputing · 124 | [2308.15022](https://arxiv.org/abs/2308.15022) | §3 Approach Overview（形式化）/ 无 | 3 | $\boldsymbol{LLM}$，prompts $\mathrm{P}_m,\mathrm{P}_r$ | $M_i$（第 $i$ 个 session 结束后的 memory），$M_i=\{m_1,\ldots,m_J\}$ | $S=\{S_1,\ldots,S_N\}$，当前上下文 $C_t$ | 回复 $r_t$（gold 也记 $r_t$） | update：$M_i=\boldsymbol{LLM}(S_i,M_{i-1},\mathrm{P}_m)$；generate：$r_t=\boldsymbol{LLM}(C_t,M_N,\mathrm{P_r})$；Markov 分解 |
| 20 | Think-in-Memory (Liu et al.) | S2: arXiv 2023 · 74 | [2311.08719](https://arxiv.org/abs/2311.08719) | 无 / Definition 3.1 | 1 | agent $\mathcal{A}$ | memory cache $\mathcal{M}$（hash table） | turns $(Q,R)$ | 新 query $Q_x$，回复 $R_y$ | LSH 映射 $\mathbb{F}(\cdot)$；insert / forget / merge（表格） |
| 21 | MIRIX（第一作者 Yu Wang，共 2 位作者） | S2: arXiv 2025 · 190 | [2507.07957](https://arxiv.org/abs/2507.07957) | 无 / 无 | 0 | — | 六类 memory component（prose） | — | — | 全部 prose |
| 22 | ReasoningBank (Ouyang et al.) | S2: ICLR · 398 | [2509.25140](https://arxiv.org/abs/2509.25140) | §3.1 Problem Formulation / 无 | 0 (inline) | $\pi_{\mathcal{L}}(\cdot\mid\mathcal{M},\mathcal{A})$，backbone $\mathcal{L}$ | $\mathcal{M}$（初始为空） | 轨迹 $(o_{0:t},a_{0:t})$；任务流 $\mathcal{Q}=\{q_1,\ldots,q_N\}$ | — | retrieval / extraction / consolidation（prose） |
| 23 | ACE (Zhang et al.) | S2: ICLR · 659 | [2510.04618](https://arxiv.org/abs/2510.04618) | 无 / 无 | 0 | 三个角色：Generator / Reflector / Curator | context / "playbook" | — | — | incremental delta update、grow-and-refine（prose）；提出 *context collapse* 现象 |
| 24 | Dynamic Cheatsheet (Suzgun et al.) | S2: EACL · 234 | [2504.07952](https://arxiv.org/abs/2504.07952) | §2.1（形式化）/ 无 | 5（3 个编号块） | $\texttt{Gen}$，$\texttt{Cur}$，$\texttt{Retr}$ | $M_i$ | $x_1,\ldots,x_n\sim\mathcal{D}_{\text{test}}$ | 输入 $x_i$；候选解 $\tilde{y}_i$ | $\tilde{y}_i=\texttt{Gen}(x_i,M_i)$，$M_{i+1}=\texttt{Cur}(M_i,x_i,\tilde{y}_i)$；基线 DC-$\emptyset$（空 memory） |
| 25 | ACON (Kang et al.) | S2: arXiv 2025 · 209 | [2510.00615](https://arxiv.org/abs/2510.00615) | §3.1 Problem Formulation（POMDP）/ 无 | 11 | **agent LLM 记作 $\mathcal{M}(\cdot;\theta,\mathcal{P}_{\sf agent})$**；压缩器 $f(\cdot;\phi,\mathcal{P})$ | 压缩历史 $\bm{h}'_t$ | $\bm{h}_{t-1}=(o_0,a_0,\ldots)$，$\bm{H}$ | 任务 $o_0$；终态 reward $\mathcal{R}(s_T)$ | $\bm{h}'_t=f(\bm{h}_t;\phi,\mathcal{P}_{\sf hist})$；目标 $\max_\psi \mathbb{E}[\mathcal{R}]-\lambda\mathbb{E}[C]$ |
| 26 | ReSum (Wu et al.) | S2: arXiv 2025 · 185 | [2509.13313](https://arxiv.org/abs/2509.13313) | §2 Preliminary / 无 | 6 | $\pi_\theta$；摘要工具 $\pi_{\text{sum}}$ | 摘要 $s$，压缩状态 $q'=(q,s)$ | $\mathcal{H}_t=\mathcal{H}_{t-1}\circ(\tau_t,a_t,o_t)$ | $q$ | $s\sim\pi_{\text{sum}}(\cdot\mid\mathcal{H}_t)$，$\mathcal{H}_t\leftarrow(q')$ |
| 27 | MEM1 (Zhou et al.) | S2: ICLR · 301 | [2506.15841](https://arxiv.org/abs/2506.15841) | 无 / 无 | 0（+2 附录指标） | $\pi_\theta$ | internal state `<IS_t>` | tuple $\tau_t$ | — | 每轮把 (IS, query, info) consolidate 成新 IS（prose + tag） |
| 28 | RMM (Tan et al.) | **ACL 2025（Anthology 2025.acl-long.413 已确认）** · 189 | [2503.08026](https://arxiv.org/abs/2503.08026) | §3 Problem Formulation（纯 prose）/ 无 | 3 | LLM；retriever $f_\theta$；reranker $g_\phi$ | memory bank $B$（Alg. 1）；$\mathcal{M}_K$，$\mathcal{M}_M$ | 当前 session 消息 $S$ | $q$；回复 $a$ | 抽取+合并（prose）；reranker 更新 $\Delta\phi=\eta(R-b)\nabla_\phi\log P(\mathcal{M}_M\mid q,\mathcal{M}_K;\phi)$ |
| 29 | Keep Me Updated! (Bae et al.) | S2: EMNLP 2022 · 104 | [2210.08750](https://arxiv.org/abs/2210.08750) | §3.1 Task Definition / 无 | 5 | 生成器 $p_\theta$，摘要器 $p_\phi$ | $M=\{m_1,\ldots,m_n\}$，下一 session 的 $M'$ | 当前对话 $D_t$，整段 session $D$，摘要 $S=\{s_1..s_k\}$ | 回复 $c_{t+1}$ | $p(c_{t+1}\|D_t,M)$；$M'$ 由 $M$ 与 $S$ 合成（具体的 memory operation 只用 prose 描述，见其附录 C.2；操作名本次未核对） |
| 30 | LD-Agent / *Hello Again!* (Li et al.) | S2: NAACL · 191 | [2406.05925](https://arxiv.org/abs/2406.05925) | §3.1 Task Definition / 无 | 4 | 生成器 $G$，摘要函数 $A(\cdot)$，编码器 $\phi(\cdot)$ | 长期 $M_L$，短期 $M_S$ | 历史 $H$（$N$ 个 session，$H^i$），当前 session $C$ | 当前 utterance $u'$；回复 $r$ | read：$m=\psi(M_L,\gamma)$；update：$M'_L=M_L\cup\{\phi(\cdot,A(M_S))\}$；generate：$r=G(\cdot)$ |

### 1.2 综述 / 统一框架（surveys & frameworks）

| # | Paper | Venue (S2) · 引用 | Link | PF? / Def? | #eq | LLM 符号 | Memory 符号 | History 符号 | Query / answer | 算子 |
|---|---|---|---|---|---|---|---|---|---|---|
| 31 | Zhang et al., *A Survey on the Memory Mechanism of LLM-based Agents* | S2: ACM TOIS · 978 | [2404.13501](https://arxiv.org/abs/2404.13501) | §3 "What is the Memory"，**Definition 1–3**（Task / Environment / Trial and Step） | 4（+4 评测） | $\text{LLM}\{\cdot\}$ | $M_t^k$（memory），$m_t^k$（写入内容），$\hat{M}_t^k$（读出） | trial $\xi_T$，跨 trial $\Xi^k$，外部知识 $D_t^k$ | 下一动作的 context $c_{t+1}^k$；$a_i$ vs. $\hat{a}_i$ | **$W$（writing）、$P$（management）、$R$（reading）**；已核实，用户的记忆正确 |
| 32 | CoALA (Sumers et al.) | S2: TMLR · 652 | [2309.02427](https://arxiv.org/abs/2309.02427) | 无 / 无 | memory 相关节 0（背景节 3 个产生式） | LLM = probabilistic production system，$P(Y_i\mid X)$ | working / episodic / semantic / procedural memory（prose） | decision cycle | — | retrieval actions、learning actions、reasoning、grounding（词汇，不是式子） |
| 33 | Du et al., *Rethinking Memory…* | S2: — · 40 | [2505.00675](https://arxiv.org/abs/2505.00675) | §2.4 Memory Operations / 无 | 6 | — | $\mathcal{M}_t$ | 经验 $\mathcal{E}_{[t,t+\Delta_t]}$，新知识 $\mathcal{K}$ | 输入 $\mathcal{Q}$ | $\texttt{Consolidate}$、$\texttt{Index}$、$\texttt{Update}$、$\texttt{Forget}$、$\texttt{Retrieve}$、$\texttt{Compress}$ |
| 34 | *Memory in the Age of AI Agents* (Hu et al.) | S2: arXiv 2025 · 353 | [2512.13564](https://arxiv.org/abs/2512.13564) | **§2 "Preliminaries: Formalizing Agents and Memory"** / 无 | 11 | agent policy $\pi_i$ | $\mathcal{M}_t\in\mathbb{M}$ | 轨迹 $\tau$，可见历史 $h_t^i$，信息产物 $\phi_t$ | 任务 $\mathcal{Q}$；检索信号 $m_t^i$ | formation $F$、evolution $E$、retrieval $R$；$\bot$ 表示 null retrieval |
| 35 | Wu et al., *From Human Memory to AI Memory* | S2: arXiv 2025 · 156 | [2504.15965](https://arxiv.org/abs/2504.15965) | 无 / 无 | 0（全文仅 12 处行内数学） | — | 3D-8Q taxonomy（object / form / time） | — | — | 无算子记号 |

### 1.3 Benchmark 论文

| # | Paper | Venue (S2) · 引用 | Link | PF? / Def? | #eq | LLM 符号 | Memory 符号 | History 符号 | Query / answer | 算子 / 评测 |
|---|---|---|---|---|---|---|---|---|---|---|
| 36 | LongMemEval (Wu et al.) | S2: ICLR · 1064 | [2410.10813](https://arxiv.org/abs/2410.10813) | **§3.1 Problem Formulation**；**§4.1 Long-Term Memory System: Formulation**；附录 C 函数式 / 无 | 0 (inline) | **reader LLM 记作 $\mathcal{M}$** | key-value datastore $D=[(k_1,v_1),\ldots]$ | $\mathbf{S}\equiv[(t_1,S_1),\ldots,(t_N,S_N)]$ | 实例 $(\mathbf{S},q,t_q,a)$ | indexing / retrieval / reading；附录 C：$\mathcal{I}$、$\mathcal{I}_{online}$、$\mathcal{Q}$、$\mathcal{S}$、$\mathcal{R}$；oracle retrieval 设置（prose）；Recall@$k$、NDCG@$k$；GPT-4o judge |
| 37 | MemoryAgentBench (Hu et al.) | S2: ICLR · 364 | [2507.05257](https://arxiv.org/abs/2507.05257) | §3.3 Datasets and Agents Formulation / 无 | 0 | — | — | chunks $c_1,\ldots,c_n$ | questions $q_1..q_m$，answers $a_1..a_m$ | 逐 chunk 增量写入（prose）；附录 H.2 有 zero-shot（无历史）基线 |
| 38 | LoCoMo (Maharana et al.) | S2: ACL 2024 · 1270 | [2402.17753](https://arxiv.org/abs/2402.17753) | 无 / 无 | 0 | **LLM 记作 $\mathcal{M}$**；虚拟 agent $\mathcal{L}_1,\mathcal{L}_2$ | 短期 $\mathcal{H}_s$，长期 $\mathcal{H}_l$ | session $k$，$h_k$，摘要 $w_k$，observation $o_{k_j}$ | — | $w_k$ 由 $h_k$ 与 $w_{k-1}$ 生成（数据生成流程，不是被测系统）；QA 用 F1；evidence turn ID 标注 |

### 1.4 辅助：prior vs. context 的现成记号（对 g 与 D 最有用）

| # | Paper | Venue (S2) · 引用 | Link | PF? / Def? | #eq | 记号 |
|---|---|---|---|---|---|---|
| 39 | ClashEval (K. Wu et al.) | S2: NeurIPS 2024 · 186 | [2404.10198](https://arxiv.org/abs/2404.10198) | §3.1 Definitions and Metrics / 无 | 0 (inline 定义) | QA 实例 $x=(q,c)$；**prior response $r(q)$**（只用参数知识）；**contextual response $r(q\|c)$**；论文自述沿用 Longpre et al. (2021)、Xie et al. (2023) 的记号 |
| 40 | Sufficient Context (Joren et al.) | S2: ICLR · 178 | [2411.06037](https://arxiv.org/abs/2411.06037) | §3.1，prose 形式的 "Definition (Sufficient Context)" | 0 | 实例 $q=(Q,C;A)$，推理时 $q'=(Q,C)$，预测 $A'$；用 LLM 判定 $A'$ 与 $A$ 是否一致 |

---

## 2. 每篇论文的关键公式（verbatim LaTeX alttext）

只收短公式；RL 目标函数等长式子略去。行内式在 prose 中出现的，注明 "inline"。

### Mem0（2504.19413）
- 方法节没有编号公式；抽取是 inline：prompt $P=(S,\{m_{t-m},...,m_{t-2}\},m_{t-1},m_{t})$，extraction function $\phi(P)$ 产出 $\Omega=\{\omega_{1},\omega_{2},...,\omega_{n}\}$。
- Algorithm 1（附录 B）：`Input: Set of retrieved memories` $F$，`Existing memory store` $M=\{m_{1},m_{2},\ldots,m_{n}\}$，`Output` $M^{\prime}$；
  - `ADD`: $M\leftarrow M\cup\{(id,f,\text{"ADD"})\}$
  - `UPDATE`: $M\leftarrow(M\setminus\{m_{i}\})\cup\{(id_{i},f,\text{"UPDATE"})\}$
  - `DELETE`: $M\leftarrow M\setminus\{m_{i}\}$
- Mem0$^g$：$G=(V,E,L)$，关系三元组 $(v_{s},r,v_{d})$。
- 评测：F1、BLEU-1，以及 LLM-as-a-Judge，记为 J（10 次独立运行取均值 ± 1 sd）。

### Zep（2501.13956）
- $\mathcal{G}=(\mathcal{N},\mathcal{E},\phi)$，$\phi:\mathcal{E}\to\mathcal{N}\times\mathcal{N}$
- 检索函数 $f:S\to S$，query $\alpha\in S$，context $\beta\in S$：
  - $\varphi:S\to\mathcal{E}_{s}^{n}\times\mathcal{N}_{s}^{n}\times\mathcal{N}_{c}^{n}$
  - $f(\alpha)=\chi(\rho(\varphi(\alpha)))=\beta$
- 双时间戳：$t_{\text{valid}}$，$t_{\text{invalid}}\in T$；$t^{\prime}\text{created}$，$t^{\prime}\text{expired}\in T^{\prime}$。

### A-MEM（2502.12110）
- (1) $m_{i}=\{c_{i},t_{i},K_{i},G_{i},X_{i},e_{i},L_{i}\}$
- (2) $K_{i},G_{i},X_{i}\leftarrow\text{LLM}(c_{i}\;\|t_{i}\;\|P_{s1})$
- (3) $e_{i}=f_{\text{enc}}[\;\text{concat}(c_{i},K_{i},G_{i},X_{i})\;]$
- (6) $L_{i}\leftarrow\text{LLM}(m_{n}\;\|\mathcal{M}_{\text{near}}^{n}\;\|P_{s2})$
- (7) $m_{j}^{*}\leftarrow\text{LLM}(m_{n}\;\|\mathcal{M}_{\text{near}}^{n}\setminus m_{j}\;\|m_{j}\;\|P_{s3})$
- (8) $e_{q}=f_{\text{enc}}(q)$
- (10) $\mathcal{M}_{\text{retrieved}}=\{m_{i}|\text{rank}(s_{q,i})\leq k,m_{i}\in\mathcal{M}\}$

### HippoRAG / HippoRAG 2（2405.14831 / 2502.14802）
- HippoRAG inline：LLM $L$、retrieval encoder $M$；query nodes $R_{q}=\{r_{1},...,r_{n}\}$，$r_{i}=e_{k}$，$k=\argmax_{j}cosine\_similarity(M(c_{i}),M(e_{j}))$。
- HippoRAG 2：triples $T$，过滤后 $T^{\prime}\subseteq T$。无编号公式。
- 注意：这里 $M$ 是编码器，和"memory"冲突。

### MemoryOS（2506.06326）
- (1) $page^{chain}_{i}=\{Q_{i},R_{i},T_{i},meta^{chain}_{i}\}$
- (2) $segment_{i}=\{page_{i}\mid\mathcal{F}_{\text{score}}(page_{i},segment_{i})>\theta\}$
- (4) $Heat=\alpha\cdot N_{\text{visit}}+\beta\cdot L_{\text{interaction}}+\gamma\cdot R_{\text{recency}}$
- (5) $\mathcal{F}_{\text{Retrieval}}(STM,MTM,LPM|Q)$

### Nemori（2508.03341）
- $\mathbf{O}\leftarrow f_{\text{LLM}}(\mathcal{P}_{\text{par}}\parallel\mathcal{B}_{t})$
- $(N_{j},c_{j})\leftarrow f_{\text{LLM}}(\mathcal{P}_{\text{nar}}\parallel P_{j})$
- $\mathbf{C}=\{U_{1},U_{2},\dots,U_{K_{e}}\}\leftarrow\operatorname{Search}(\mathcal{D}_{e},\mathbf{v}_{j},K_{e})$
- $\mathcal{S}_{in}\leftarrow\operatorname{Evoke}(M_{in},\mathcal{M})$
- $\hat{P}_{in}\leftarrow f_{\text{LLM}}(\mathcal{P}_{\text{ant}}\parallel c_{in}\parallel\mathcal{S}_{in})$（预测）
- $\mathcal{K}_{in}=\{k_{1},\dots,k_{d}\}\leftarrow f_{\text{LLM}}(\mathcal{P}_{\text{dis}}\parallel P_{in}\parallel\hat{P}_{in})$（prediction-error distillation）
- 生成：$a\leftarrow f_{\text{LLM}}(\mathcal{P}_{\text{ans}}\parallel Q\parallel\mathcal{R}_{e}\parallel\mathcal{R}_{p}\parallel\mathcal{R}_{s})$
- 附录 A.1（flat summarization 变体，和我们的 rolling summary 同构）：$\mathcal{S}_{sum}\leftarrow f_{\text{LLM}}(\mathcal{P}_{\text{sum}}\parallel\mathcal{K}_{in}\parallel\mathcal{S}_{sum})$
- 附录 A.2（naive RAG 变体，append-only）：$\mathcal{D}_{s}\leftarrow\mathcal{D}_{s}\cup\{(k_{q},f_{\text{emb}}(k_{q}))\}$

### MemAgent（2507.02259）
- (4) $p(\mathbf{x}_{1:N})=\sum_{\mathbf{m}^{1:K-1}}\prod_{k=1}^{K}\underbrace{p(\mathbf{c}^{k}\mid\mathbf{m}^{k-1})}_{\text{read}}\;\underbrace{p(\mathbf{m}^{k}\mid\mathbf{c}^{k},\mathbf{m}^{k-1})}_{\text{write}}$，base case $\mathbf{m}^{0}=\varnothing$
- (3) $R(\hat{y},y)=\displaystyle\bm{1}_{\mathrm{\texttt{is\_equiv}(y,\hat{y})}}$（$\hat{y}$ 预测，$y$ ground truth）

### Mem-α（2509.25911）
- $a_{t}=\big(a_{t}^{(1)},\ldots,a_{t}^{(K_{t})}\big)$，$a_{t}^{(k)}\in\mathcal{A}_{\text{write}}=\{\texttt{memory\_insert},\texttt{memory\_update},\texttt{memory\_delete}\}$
- $\mathcal{M}_{t-1}^{(0)}=\mathcal{M}_{t-1},\qquad\mathcal{M}_{t-1}^{(k)}=T\!\big(\mathcal{M}_{t-1}^{(k-1)},\,a_{t-1}^{(k)})\ \ \text{for }k=1,\ldots,K_{t},\qquad\mathcal{M}_{t}=\mathcal{M}_{t-1}^{(K_{t})}$
- 评测流水线（inline）：$ans_{j}^{\prime}=g\big(q_{j},\,\phi(\mathcal{M}_{n},q_{j})\big)$（$\phi$ 固定 BM25 retriever，$g$ 冻结 generator）
- 正确率奖励：$r_{1}=\frac{1}{m}\sum_{j=1}^{m}\mathbb{I}[\text{metric}(\hat{r}_{j},r_{j})]$
- 压缩奖励：$r_{3}=1-\frac{l_{m}}{l_{c}}$（memory 长度 / chunk 总长度）

### Memory-R1（2508.19828）
- (1) $(o,m^{\prime})\sim\pi\theta(\cdot\mid x,\mathcal{M}_{\text{old}})$（原文 alttext 即缺下标）
- (4) $R_{answer}=\mathrm{EM}(y_{\text{pred}},y_{\text{gold}})$
- (5) $y\sim\pi_{\theta}(\cdot\mid q,\mathcal{M}_{\text{ret}})$

### LightMem（2510.18866，§2 Preliminary，inline）
- $D^{(g)}=f_{\text{seg}}(D;g),g\in\{\text{turn},\text{session},\text{topic}\}$
- $E=f_{\text{sum}}(D^{(g)})$
- $M^{\prime}=f_{\text{update}}(M,R;U)$（$M$ 旧 memory bank，$R$ 新 entries，$U$ 更新 / 遗忘策略）

### MemTree（2410.14052）
- $v=[c_{v},e_{v},p_{v},\mathcal{C}_{v},d_{v}]$
- $\theta(d)=\theta_{0}e^{\lambda d}$
- $c_{v}^{\prime}\leftarrow\text{Aggregate}(c_{v},c_{\text{new}}\mid n)$；$e_{v}\leftarrow f_{\text{emb}}(c_{v}^{\prime})$

### SeCom（2502.05589，§2.1 Preliminary）
- $\mathcal{H}=\{\bm{c}_{i}\}_{i=1}^{C}$；$\bm{c}_{i}=\{\bm{t}_{j}\}_{j=1}^{T_{i}}$；$\bm{t}_{j}=(u_{j},r_{j})$
- retrieval（inline）：$\{\bm{m}_{n}\in\mathcal{M}\}_{n=1}^{N}\leftarrow f_{R}(u^{*},\mathcal{M},N)$
- generation（inline）：$r^{*}=f_{\text{LLM}}(u^{*},\{\bm{m}_{n}\}_{n=1}^{N})$
- (2) $\{\bm{m}_{n}\in\mathcal{M}\}_{n=1}^{N}\leftarrow f_{R}(u^{*},f_{Comp}(\mathcal{M}),N)$

### Recursively Summarizing（Wang et al. 2308.15022）——与我们的 rolling summary 完全同构
- (1) $P(r_{t}|C_{t},S)=P(r_{t}|C_{t},M_{N})P(M_{N}|S)$
- inline：$P(M_{N}|S)=\prod_{i=1}^{N}P(M_{i}|S_{i},M_{i-1})$（作者明确称之为 sequential / Markov process）
- (2) $M_{i}=\boldsymbol{LLM}(S_{i},M_{i-1},\mathrm{P}_{m})$
- (3) $r_{t}=\boldsymbol{LLM}(C_{t},M_{N},\mathrm{P_{r}})$

### Think-in-Memory（2311.08719）
- (1) $\mathbb{\mathbf{F}}(x)=\mathop{\arg\max}\left(\left[xR;-xR\right]\right)$（LSH）
- Definition 3.1（Inductive Thought）：关系三元组 $(E_{h},r_{i},E_{t})$。

### ReasoningBank（2509.25140，§3.1，inline）
- agent policy $\pi_{\mathcal{L}}(\cdot|\mathcal{M},\mathcal{A})$；$\pi_{\mathcal{L}}(o_{0:t},a_{0:t};\mathcal{M},\mathcal{A})\rightarrow a_{t+1}$；任务流 $\mathcal{Q}=\{q_{1},q_{2},...,q_{N}\}$。

### Dynamic Cheatsheet（2504.07952）
- (1) $\tilde{y}_{i}=\texttt{Gen}(x_{i},M_{i})$
- (2) $M_{i+1}=\texttt{Cur}(M_{i},x_{i},\tilde{y}_{i})$
- (3)–(5) $R_{i}=\texttt{Retr}(x_{i},\{(x_{j},\tilde{y}_{j})\}_{j<i},k)$，$M_{i}=\texttt{Cur}(M_{i-1},x_{i},R_{i})$，$\tilde{y}_{i}=\texttt{Gen}(x_{i},M_{i})$
- 基线 DC-$\emptyset$：memory 始终为空（prompt 中放 "(empty cheatsheet)"），用于隔离 memory curation 的贡献；另有 Full-History Appending (FH)。

### ACON（2510.00615）
- (1) $\mathcal{M}(o_{t},{\bm{h}}_{t-1};\theta,{\mathcal{P}}_{\sf agent})\mapsto a_{t}$
- (3) ${\bm{h}}_{t}^{\prime}=f({\bm{h}}_{t};\phi,{\mathcal{P}}_{\sf hist})\;\;\text{if }|{\bm{h}}_{t}|>T_{\sf hist},\quad{\bm{h}}_{t}\;\;\text{otherwise}$
- (4) $o_{t}^{\prime}=f(o_{t},{\bm{h}}_{t-1};\phi,{\mathcal{P}}_{\sf obs})$（同样带阈值）
- (7) $\max_{\psi}\;\mathbb{E}\!\left[\,{\mathcal{R}}\!\big(s_{T}(\psi)\big)\,\right]\;-\;\lambda\,\mathbb{E}\!\left[\,C\!\big({\bm{H}}^{\prime}(\psi)\big)\,\right],\quad\lambda\geq 0$
- Algorithm 1 中对照条件："baseline (no compression)" 记作上下文 ${\bm{H}}_{i}$、成功 $r_{i}^{\mathrm{base}}\in\{0,1\}$。

### ReSum（2509.13313）
- $\mathcal{H}_{T}=\big(q,\tau_{1},a_{1},o_{1},\ldots,\tau_{T-1},a_{T-1},o_{T-1},\tau_{T},a_{T}\big)$
- $\mathcal{H}_{t}\,=\,\mathcal{H}_{t-1}\circ(\tau_{t},a_{t},o_{t})$
- $s\sim\pi_{\text{sum}}(\cdot\mid\mathcal{H}_{t})$；$\mathcal{H}_{t}\leftarrow(q^{\prime})$，其中 $q^{\prime}=(q,s)$

### RMM（2503.08026）
- (3) $\Delta\phi=\eta\cdot(R-b)\cdot\nabla_{\phi}\log P(\mathcal{M}_{M}|q,\mathcal{M}_{K};\phi)$
- Algorithm 1 签名：输入 query $q$、当前 session 消息 $S$、memory bank $B$、retriever $f_{\theta}$、reranker $g_{\phi}$、LLM；输出 response $a$。

### Keep Me Updated!（Bae et al. 2210.08750）
- (1) $p(c_{t+1}|D_{t},M)=\prod_{i}p_{\theta}(w_{i}|D_{t},M,w_{<i})$
- inline：$M=\{m_{1},m_{2},\cdots,m_{n}\}$，第一 session 时 $M=\varnothing$，下一 session 的 memory 记作 $M^{\prime}$（由 $M$ 和摘要 $S$ 组合）。

### LD-Agent（2406.05925）
- (3) $M^{\prime}_{L}=M_{L}\cup\{(\phi(t_{r_{c}},A(M_{S}))\}$，$M_{S}=\{(t^{\prime},u^{\prime})\}$
- (4) $r=G(u^{\prime},m,M_{S},P_{u},P_{a})$
- inline：$m=\psi(M_{L},\gamma)$（检索，$\gamma$ 为语义阈值）

### Zhang et al. survey（2404.13501，§3.4）——最常被当作"统一记号"来源
- $m_{t}^{k}=W(\{a^{k}_{t},o^{k}_{t}\})$（memory writing）
- $M_{t}^{k}=P(M_{t-1}^{k},m_{t}^{k})$（memory management）
- $\hat{M}_{t}^{k}=R(M_{t}^{k},c_{t+1}^{k})$（memory reading）
- $a^{k}_{t+1}=\text{LLM}\{R(P(M_{t-1}^{k},W(\{a^{k}_{t},o^{k}_{t}\})),c_{t+1}^{k})\}$（统一复合式）
- 评测（§6.1.2）：$\text{Correctness}=\frac{1}{N}\sum_{i=1}^{N}\mathbb{I}\left[a_{i}=\hat{a}_{i}\right]$
- Remark 中指出各系统是对 $W,P,R$ 的不同实例化（例如 Generative Agents 的 $R$ 是 recency/importance/relevance，$P$ 是 reflection）。

### Du et al. survey（2505.00675，§2.4）
- (1) $\mathcal{M}_{t+\Delta_{t}}=\texttt{Consolidate}(\mathcal{M}_{t},\mathcal{E}_{[t,t+\Delta_{t}]})$
- (2) $\mathcal{I}_{t}=\texttt{Index}(\mathcal{M}_{t},\phi)$
- (3) $\mathcal{M}_{t+\Delta_{t}}=\texttt{Update}(\mathcal{M}_{t},\mathcal{K}_{t+\Delta_{t}})$
- (4) $\mathcal{M}_{t+\Delta_{t}}=\texttt{Forget}(\mathcal{M}_{t},\mathcal{F})$
- (5) $\texttt{Retrieve}(\mathcal{M}_{t},\mathcal{Q})=m_{\mathcal{Q}}\in\mathcal{M}_{t}\ \text{with }\text{sim}(\mathcal{Q},m_{\mathcal{Q}})\geq\tau$
- (6) $\mathcal{M}_{t}^{comp}=\texttt{Compress}(\mathcal{M}_{t},\alpha)$

### Memory in the Age of AI Agents（2512.13564，§2）
- $a_{t}=\pi_{i}(o_{t}^{i},m_{t}^{i},\mathcal{Q})$
- $\mathcal{M}_{t}\in\mathbb{M}$
- $\mathcal{M}_{t+1}^{\mathrm{form}}=F(\mathcal{M}_{t},\phi_{t})$；$\mathcal{M}_{t+1}=E(\mathcal{M}_{t+1}^{\mathrm{form}})$
- $m_{t}^{i}=R(\mathcal{M}_{t},o_{t}^{i},\mathcal{Q})$
- 只在开头检索一次：$m_{t}^{i}=R(\mathcal{M}_{0},o_{0}^{i},\mathcal{Q})$ 若 $t=0$，否则 $\bot$（null retrieval）
- 最简 formation（只累积原始观测）：$\mathcal{M}_{t+1}^{\mathrm{form}}=\mathcal{M}_{t}\cup\{o_{t}^{i}\}$

### LongMemEval（2410.10813）
- §3.1（inline）：实例 $(\mathbf{S},q,t_{q},a)$，$\mathbf{S}\equiv[(t_{1},S_{1}),(t_{2},S_{2}),...,(t_{N},S_{N})]$，$t_{q}>t_{N}$；$\mathbf{S}$ 在测试时逐个 session 提供给系统。
- §4.1：memory = key-value datastore $[(k_{1},v_{1}),(k_{2},v_{2}),...]$；三阶段 indexing / retrieval / reading，reading 由 LLM $\mathcal{M}$ 完成。
- 附录 C（inline）：$D=[(k_{1},v_{1}),\ldots]$；offline index $\mathcal{I}(S,D)$；online index $\mathcal{I}_{online}(S,D)$（可删改已有条目）；query formulation $\mathcal{Q}(q)$；salience scoring $\mathcal{S}(q',D)$；reading $\mathcal{R}(M,D')$。
- 评测条件：oracle retrieval（只给 evidence sessions）对比读全部历史，均为 prose，无符号。

### MemoryAgentBench（2507.05257，§3.3，inline）
- 数据统一成 ${c_{1},c_{2},\cdots,c_{n}}$（chunks）、${q_{1},q_{2},\cdots,q_{m}}$（questions）、${a_{1},a_{2},\cdots,a_{m}}$（answers）。
- 附录 H.2：zero-shot 设置 = 不给历史直接答题，用来排除 base LLM 预训练知识的解释（与我们的 g 思路相同，但没有符号）。

### LoCoMo（2402.17753，§3.3，数据生成 agent 的记号）
- 每个 session $k$ 结束生成摘要 $w_k$（基于 $h_k$ 与 $w_{k-1}$），存入 $\mathcal{H}_{s}$；每个 turn $h_{k_j}$ 转为 observation $o_{k_j}$ 存入 $\mathcal{H}_{l}$。评测部分无公式。

### ClashEval（2404.10198，§3.1，inline）
- $x=(q,c)$；prior response $r(q)$；contextual response $r(q|c)$
- Accuracy $=Pr\big[r(q|c)\text{ is right }\mid c\text{ is right or }r(q)\text{ is right}\big]$
- Prior Bias $=Pr\big[r(q|c)\text{ is wrong}\mid c\text{ is right and }r(q)\text{ is wrong}\big]$
- Context Bias $=Pr\big[r(q|c)\text{ is wrong}\mid c\text{ is wrong and }r(q)\text{ is right}\big]$

### Sufficient Context（2411.06037，§3.1）
- $q=(Q,C;A)$，推理时 $q^{\prime}=(Q,C)$，预测 $A^{\prime}$。
- Definition（prose）：$q^{\prime}=(Q,C)$ 有 sufficient context 当且仅当存在一个基于 $C$ 的 plausible answer $A^{\prime}$。

（MemGPT、Generative Agents、MemoryBank、MemOS、MIRIX、ACE、ReadAgent、MEM1、CoALA、Wu et al. 2025 的方法节没有值得摘录的编号公式；Generative Agents 唯一的式子是行内的 $score=\alpha_{recency}\cdot recency+\alpha_{importance}\cdot importance+\alpha_{relevance}\cdot relevance$，MemoryBank 是行内的 $R=e^{-\frac{t}{S}}$。）

---

## 3. Synthesis

### (a) 有没有 de facto standard notation？

**结论：没有一套被普遍照抄的符号表，但有一个高度收敛的"骨架"，并且有明确的出处。**

1. **骨架（几乎所有带公式的论文都在用）**：一个随时间递推的 memory state，加一个读操作和一个生成步骤：
   $\mathcal{M}_t = U(\mathcal{M}_{t-1}, x_t)$，$c = R(\mathcal{M}, q)$，$\hat a = \mathrm{LLM}(q, c)$。
   - 递推式：Zhang et al. survey（$M_t^k=P(M_{t-1}^k,m_t^k)$）、Wang et al.（$M_i=\boldsymbol{LLM}(S_i,M_{i-1},\mathrm{P}_m)$）、Dynamic Cheatsheet（$M_{i+1}=\texttt{Cur}(\cdot)$）、Mem-α（$\mathcal{M}_t$ 由 $T$ 逐步得到）、Du et al.（$\texttt{Update}$ / $\texttt{Consolidate}$）、*Memory in the Age*（$F$ 后接 $E$）、LightMem（$f_{\text{update}}$）、MemAgent（write 分布）。
   - 读 + 生成：Zhang（复合式 $\text{LLM}\{R(\cdot)\}$）、SeCom（$f_R$ 接 $f_{\text{LLM}}$）、Mem-α（$g(q_j,\phi(\mathcal{M}_n,q_j))$）、Memory-R1（$y\sim\pi_\theta(\cdot\mid q,\mathcal{M}_{\text{ret}})$）、Nemori、LD-Agent。
2. **最常被引用的记号出处**（按 S2 引用数和"被别人当框架用"的程度）：
   - **Zhang et al. 2024（ACM TOIS，约 980 引）的 $W$ / $P$ / $R$**（writing / management / reading），带 Definition 环境和一个统一复合式，最接近"标准"。
   - **LongMemEval（ICLR，约 1060 引）的 indexing / retrieval / reading 三阶段**：benchmark 侧最常被引用的分解；正文主要是 prose，函数式（$\mathcal{I},\mathcal{Q},\mathcal{S},\mathcal{R}$）放在附录 C。它和 LoCoMo、ACON 都把 **LLM 记作 $\mathcal{M}$**，这和多数系统论文把 memory 记作 $\mathcal{M}$ 正面冲突。
   - **CoALA（TMLR，约 650 引）** 提供的是词汇（working / episodic / semantic / procedural memory；retrieval / learning actions），**没有算子公式**，适合借术语，不适合借符号。
   - 2025 年的两篇综述各自提出了算子集合：Du et al. 的六个操作（Consolidate / Index / Update / Forget / Retrieve / Compress，引用还少）；*Memory in the Age of AI Agents* 的 $F/E/R$（一年约 350 引），其 §2 是目前写得最完整的 "Preliminaries: Formalizing Agents and Memory"。
3. **符号层面的多数派**（计数基于第 1 节）：
   - memory 用花体 $\mathcal{M}$（A-MEM、Mem-α、Memory-R1、SeCom、TiM、ReasoningBank、Du、*Memory in the Age*）或正体 $M$（Wang、DC、Mem0、MemoryBank、LightMem、Zhang、Bae、LD-Agent）。单条 memory 用小写 $m$（A-MEM、Mem0、Bae、SeCom、MemoryBank）。
   - question 用 $q$（LongMemEval、MemoryAgentBench、Memory-R1、Mem-α、A-MEM、MemTree、RMM、ReSum、ClashEval）。
   - gold answer 用 $a$（LongMemEval、MemoryAgentBench、Zhang），预测用 $\hat a$ 或 $\hat y$（Zhang、MemAgent）。
   - RL 类论文一律用 $\pi_\theta$ 表示 LLM（MemAgent、Mem-α、Memory-R1、ReSum、MEM1、ReasoningBank 的 $\pi_{\mathcal{L}}$、*Memory in the Age* 的 $\pi_i$）；非 RL 论文用 $\mathrm{LLM}(\cdot)$ 或 $f_{\text{LLM}}$。
   - 正确性指示函数用 $\mathbb{I}[\cdot]$ 或 $\bm{1}[\cdot]$（Zhang、Mem-α、MemAgent）。
4. **评测条件几乎都没有符号**：oracle（LongMemEval）、full-context / long-context agent（LoCoMo、MemoryAgentBench、DC 的 FH）、no-memory / zero-shot（DC-$\emptyset$、MemoryAgentBench 附录 H.2、ACON 的 no-compression $r_i^{\mathrm{base}}$）都只用 prose 或下标名称。**能直接借用的 "prior answer" 记号来自 knowledge-conflict 文献**：ClashEval 的 $r(q)$ 与 $r(q\mid c)$（ClashEval 自述沿用 Longpre et al. 2021、Xie et al. 2023）。"context 是否包含所需证据" 最接近的形式定义是 *Sufficient Context* 的 Definition。
5. **把"跨 session 的迭代压缩"写成 Markov 链的先例**：Wang et al. 写过 $P(M_N\mid S)=\prod_i P(M_i\mid S_i,M_{i-1})$，MemAgent 写过 read / write 两个条件分布。这正好可以承接我们的 iterated-learning 论述，不必自己发明记号。
6. **相关现象（非记号）**：ACE 把 LLM 全量重写累积上下文时内容骤缩、准确率下降的现象命名为 *context collapse*，并提出 *brevity bias*；这与我们"反复 compaction 漂向 prior"的论点相邻，值得在 related work 中引用。

### (b) 为我们的设置推荐的记号

设计原则：(i) $\mathcal{M}$ 只表示 memory，不表示模型（与 A-MEM、Mem-α、Memory-R1、Du、*Memory in the Age* 一致；有意不跟 LongMemEval / LoCoMo / ACON 把 LLM 记作 $\mathcal{M}$）；(ii) 读写算子用单字母大写，沿用 Zhang 的 $W/R$ 和 Du 的 Update；(iii) 回答模型用 $\pi$，便于写条件概率和"空 memory"条件；(iv) prior answer 沿用 knowledge-conflict 文献的 $r(q)$ 思路。

| 概念 | 推荐符号 | 采用同一选择的论文 |
|---|---|---|
| 一个 benchmark 实例 | $(\mathcal{H}, q, a)$ | LongMemEval 的 $(\mathbf{S},q,t_q,a)$；MemoryAgentBench 的 chunks / $q_j$ / $a_j$ |
| session 历史 | $\mathcal{H}=(S_1,\ldots,S_N)$ | $S_i$：LongMemEval、Wang et al.；$\mathcal{H}$：SeCom、ReSum、LD-Agent（$H$）；$N$ 个 session：LongMemEval、Wang、LD-Agent |
| session / compaction 步编号 | $t\in\{1,\ldots,N\}$ | $\mathcal{M}_t$ 的 $t$：Zhang、Mem-α、Du、*Memory in the Age*。（LongMemEval 的 $t_i$ 是时间戳，我们不用时间戳，故无冲突；Wang 和 DC 用 $i$，同样可接受） |
| 第 $t$ 个 session 之后的 memory state | $\mathcal{M}_t$，$\mathcal{M}_0=\varnothing$ | $\mathcal{M}_t$：Mem-α（$\mathcal{M}_0$ 为空）、Du、*Memory in the Age*；$M_i$：Wang、DC；$\mathbf{m}^0=\varnothing$：MemAgent；$M=\varnothing$：Bae |
| 单条 memory 条目 | $m\in\mathcal{M}_t$ | A-MEM、Mem0、Bae、SeCom、MemoryBank |
| update / compaction 算子 | $\mathcal{M}_t=U(\mathcal{M}_{t-1},S_t)$；随机版本 $\mathcal{M}_t\sim U(\cdot\mid\mathcal{M}_{t-1},S_t)$ | Du 的 $\texttt{Update}(\mathcal{M}_t,\cdot)$；LightMem 的 $f_{\text{update}}(M,R;U)$；Wang 的 $\boldsymbol{LLM}(S_i,M_{i-1},\mathrm{P}_m)$ 和 $P(M_i\mid S_i,M_{i-1})$；DC 的 $\texttt{Cur}$；MemAgent 的 write 分布 |
| （可选）先抽取再整合 | $U(\mathcal{M},S)=P(\mathcal{M},W(S))$ | Zhang 的 $W/P$；Mem0 的 $\phi$ 抽取 + ADD/UPDATE/DELETE/NOOP；Memory-R1、Mem-α 的操作集合。注意 $P$ 容易和概率混淆，建议改写为 $U(\mathcal{M},W(S))$ |
| 读取 / 检索算子 | $c=R(\mathcal{M}_N,q)$ | Zhang 的 $\hat M=R(M,c)$；*Memory in the Age* 的 $R(\mathcal{M}_t,o,\mathcal{Q})$；Mem-α 的 $\phi(\mathcal{M}_n,q_j)$；SeCom 的 $f_R(u^*,\mathcal{M},N)$。LongMemEval 的 $\mathcal{R}$ 指 *reading*，不是 retrieval，写作时注意区分 |
| 返回给回答模型的 context | $c$ | Zep 的 context $\beta$；ClashEval 的 $c$；*Sufficient Context* 的 $C$ |
| 回答模型（固定） | $\pi$；$\hat a\sim\pi(\cdot\mid q,c)$（或 $\hat a=\mathrm{LLM}(q,c)$） | Memory-R1 的 $y\sim\pi_\theta(\cdot\mid q,\mathcal{M}_{\text{ret}})$；MemAgent、ReSum 的 $\pi_\theta$；Mem-α 的冻结 generator $g$；Zhang 和 Wang 的 $\mathrm{LLM}(\cdot)$ |
| 预测答案 / gold | $\hat a$ / $a$ | $\hat a_i$ vs. $a_i$：Zhang；$a$：LongMemEval、MemoryAgentBench；$\hat y$ vs. $y$：MemAgent |
| 正确性指示 | $Y=\mathbb{1}[J(q,\hat a,a)=1]$，$J$ 为 LLM judge | $\mathbb{I}[a_i=\hat a_i]$：Zhang；$\bm{1}_{\texttt{is\_equiv}(y,\hat y)}$：MemAgent；$\mathbb{I}[\text{metric}(\cdot)]$：Mem-α；Mem0 把 LLM-as-a-Judge 记为 J |
| 准确率 | $\mathrm{Acc}=\frac{1}{\lvert\mathcal{Q}\rvert}\sum_{(q,a)\in\mathcal{Q}}Y$ | Zhang 的 Correctness 式；Mem-α 的 $r_1$；$\mathcal{Q}$ 表示问题集合：Mem-α、ReasoningBank |
| 所需证据 | $\mathcal{E}_q\subseteq\mathcal{H}$（gold evidence turns / sessions） | LongMemEval 的 answer-location 标注和 evidence sessions；LoCoMo 的 evidence turn ID |
| 证据是否在 context 中 | $E=\mathbb{1}[\mathcal{E}_q\text{ 被 }c\text{ 覆盖}]$，$D=\Pr[E=1]$ | 形式上最接近 *Sufficient Context* 的 Definition；若想用 Definition 环境，Zhang（Def. 1–3）、TiM、MemTree 都有先例 |
| guess rate（空 memory） | $g=\Pr[Y=1\mid c=\varnothing]$，即 $\hat a\sim\pi(\cdot\mid q,\varnothing)$ | ClashEval 的 prior response $r(q)$ 与 $r(q\mid c)$；DC-$\emptyset$；MemoryAgentBench 的 zero-shot 基线；*Memory in the Age* 用 $\bot$ 表示 null retrieval |
| 分解式 | $\Pr[Y=1]=D\,\Pr[Y=1\mid E=1]+(1-D)\,\Pr[Y=1\mid E=0]$，并以 $g$ 估计 $\Pr[Y=1\mid E=0]$ | 没有现成论文写过这个分解；用的全是上面已有的符号 |
| 对照条件 | $c^{\star}=\mathcal{E}_q$（oracle），$c=\mathcal{H}$（full context），$c=\varnothing$（no memory），可写成 $\mathrm{Acc}_{\text{oracle}}$、$\mathrm{Acc}_{\text{full}}$、$\mathrm{Acc}_{\varnothing}$ | LongMemEval 的 oracle retrieval；LoCoMo、MemoryAgentBench 的 long-context agent；DC 的 FH 和 DC-$\emptyset$（均为 prose 或名称） |
| prior-conflict 实验 | slot 真值 $v^{\star}$（写在 session 里），模型先验值 $v^{\pi}=\arg\max_v\pi(v\mid q,\varnothing)$；条件分为 $v^{\star}=v^{\pi}$（agree）与 $v^{\star}\neq v^{\pi}$（conflict）；记忆保留 $\mathbb{1}[v^{\star}\in\mathcal{M}_t]$，回答 $\mathbb{1}[\hat a_t=v^{\star}]$ | $v^{\pi}$ 对应 ClashEval 的 $r(q)$；conflict 条件下答成先验即 ClashEval 的 "Prior Bias"；迭代 compaction 的链 $\mathcal{M}_0\to\mathcal{M}_1\to\cdots$ 对应 Wang 的 $\prod_i P(M_i\mid S_i,M_{i-1})$ |

**三类被测系统如何实例化 $(U,R)$**（这样方法节可以一行一个系统，不用 prose）：

- **retrieval over raw turns（RAG）**：$U(\mathcal{M},S)=\mathcal{M}\cup\mathrm{turns}(S)$，$R(\mathcal{M},q)=\mathrm{top}\text{-}k_{m\in\mathcal{M}}\,\mathrm{sim}(q,m)$。同构于 *Memory in the Age* 的 $\mathcal{M}^{\mathrm{form}}_{t+1}=\mathcal{M}_t\cup\{o_t\}$、Nemori 附录 A.2 的 append、SeCom 的 turn-level memory bank、A-MEM 式 (10)。
- **fact extraction（Mem0 式）**：$U(\mathcal{M},S)=\mathrm{Apply}(\mathcal{M},\mathrm{Op}(W(S),\mathcal{M}))$，$\mathrm{Op}\in\{\textsc{Add},\textsc{Update},\textsc{Delete},\textsc{Noop}\}$，$R$ 为 top-$k$ 检索。同构于 Mem0 的 $\phi$ 加 Algorithm 1、Memory-R1 的 $(o,m')\sim\pi_\theta(\cdot\mid x,\mathcal{M}_{\text{old}})$、Mem-α 的 $T(\mathcal{M},a^{(k)})$、Zhang 的 $P(M,W(\cdot))$。
- **rolling summary**：$U(\mathcal{M},S)=\mathrm{LLM}_{\text{c}}(\mathcal{M},S)$（$\mathcal{M}$ 是一段文本，长度预算 $B$），$R(\mathcal{M},q)=\mathcal{M}$（整段摘要作为 context）。同构于 Wang 的 $M_i=\boldsymbol{LLM}(S_i,M_{i-1},\mathrm{P}_m)$ 与 $r_t=\boldsymbol{LLM}(C_t,M_N,\mathrm{P_r})$、Nemori 附录 A.1 的 $\mathcal{S}_{sum}$、MemAgent 的 overwrite、ReSum 的 $\pi_{\text{sum}}$、LoCoMo 中 $w_k$ 由 $(h_k,w_{k-1})$ 生成。

**一个可以直接放进方法节的最小 LaTeX 块**（符号全部来自上表）：

```latex
% Setting
\mathcal{H}=(S_1,\dots,S_N),\qquad \mathcal{M}_0=\varnothing,\qquad
\mathcal{M}_t = U(\mathcal{M}_{t-1}, S_t)\quad (t=1,\dots,N)
% Read and answer
c = R(\mathcal{M}_N, q),\qquad \hat a \sim \pi(\cdot \mid q, c),\qquad
Y = \mathbb{1}\!\left[J(q,\hat a, a)=1\right]
% Evidence and guessing
E = \mathbb{1}\!\left[\mathcal{E}_q \text{ covered by } c\right],\quad D=\Pr[E=1],\quad
g = \Pr[\,Y=1 \mid c=\varnothing\,]
\Pr[Y=1] = D\,\Pr[Y=1\mid E=1] + (1-D)\,\Pr[Y=1\mid E=0],\qquad \Pr[Y=1\mid E=0]\approx g
% Prior-conflict study
v^{\pi}=\arg\max_{v}\pi(v\mid q,\varnothing),\qquad
\text{agree: } v^{\star}=v^{\pi},\quad \text{conflict: } v^{\star}\neq v^{\pi},\qquad
\text{kept}_t=\mathbb{1}[v^{\star}\in\mathcal{M}_t]
```

**写作时要避开的符号冲突**：
- $\mathcal{M}$ 不要表示 LLM（LongMemEval、LoCoMo、ACON 这样用）；$M$ 也不要表示编码器（HippoRAG 这样用）。
- $c$ 在 SeCom 是 session，在 MemoryAgentBench 是 chunk。我们用 $S_t$ 表示 session，$c$ 只表示 context。
- $R$ 在 LongMemEval 附录 C 是 *reading*，在 Zhang / *Memory in the Age* 是 *retrieval / reading*，在 MemAgent 是 reward。我们的 $R$ 固定为"从 memory 构造 context"。
- $P$ 在 Zhang 是 management 算子，和概率 $\Pr$ 冲突；Mem0 的 $P$ 是 prompt。建议统一用 $U$，概率一律写 $\Pr$。
- $D$ 在 LightMem 表示原始数据，在 LongMemEval 附录 C 表示 datastore。我们的 $D$ 是概率，首次出现时应明确定义。

**方法节的"形式化程度"参照**：带 Preliminaries / Problem formulation 的系统论文，方法节通常有 3–13 个 display equation（Wang 3、DC 5、Memory-R1 6、LightMem 8、A-MEM 10、ACON 11、Nemori 13）。按上面的 LaTeX 块，我们大约需要 6–8 个编号式，处在同类 ACL / ICLR 论文的常见区间内。
