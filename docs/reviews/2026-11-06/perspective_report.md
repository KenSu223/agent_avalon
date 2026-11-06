contract_role: perspective
## Dimension Scores

### D1: methodology_rigor
score: not_assessed

### D2: domain_accuracy
score: not_assessed

### D3: argumentative_coherence
score: not_assessed

### D4: cross_disciplinary_relevance
score: warn
trigger: "The central diagnostic contribution remains interpretable, but bounded gaps in definitions, reuse guidance, resource accounting, or generalization limits could mislead adjacent-field users."

### D5: writing_and_structure
score: not_assessed

### D6: venue_fit_and_contribution
score: not_assessed

## Review Body

Perspective: benchmark adoption, practical memory use, and resource comparability. This is a review of the current PCME evaluation-method paper, not of the original hypothesis that compaction selectively forgets surprising facts. The manuscript appropriately reports that strong compactors do not show that original mechanism. The 504 pairs are enough in breadth and scale to support a controlled diagnostic instrument; they do not establish a general benchmark of deployed agents or continual learning. Expanding the count of similarly templated pairs would add less value than clarifying the instrument's domain and testing transfer on a modest, distinct task family. This assessment does not certify the unresolved option-order robustness check recorded in STATUS.md; that is a separate validity issue for the quantitative claims.

### S1: A useful distinction between successful answers and successful memory

**Evidence Anchor**: text: paper_v2/sec/formulation.tex, Two-state model, "the probability that the evidence was written, survived later updates and compaction, and was retrieved for this question."

The delivery concept is understandable across retrieval, summarization, and persistent-memory architectures. It gives practitioners a concrete reason to supplement raw success rates, while separating a memory failure from the reader's ability to use supplied evidence.

### S2: Controlled contrasts and real-benchmark auditing complement one another

**Evidence Anchor**: dataset: framework_study/stimuli/items_v2_final.jsonl, R01, S01, P01, U001, N003; framework_study/stimuli/STEP3_DESIGN.md, sections 2–3

The resource spans rules, procedures, preferences, changes of value, and arbitrary controls. Explicit prior and immediate-comprehension gates make it more informative than simply collecting unusual facts. Combining these deliberately controlled cases with the existing-benchmark audit gives the instrument a defensible role as mechanism validation, without requiring it to represent the full distribution of user interactions.

### S3: The manuscript distinguishes a diagnostic result from a product evaluation

**Evidence Anchor**: text: paper_v2/sec/limitations.tex, "absolute retention values for specific products should not be read as product evaluations."

This qualification, the realistic-trigger audit, model-specific prior disclosure, and the failed-neutral-control report are valuable boundaries. The present PCME framing is more supportable than claiming demonstrated convergence of stored memories to a pretraining prior or demonstrated failure of continual learning.

### W1: The practical interpretation should carry the task and trigger mismatch into the results

**Severity**: Minor
**Evidence Anchor**: text: framework_study/prompts/aider_prompts.py, summarize, "summarize this partial conversation about programming."
**Confidence**: 5 — inspected the adapter, session generator, and actual prompt.

The controlled histories put office facts beside unrelated requests, whereas at least one prominently discussed product prompt explicitly summarizes programming. Compaction is forced after every short session. Dropping those facts can reflect the intended task scope and the imposed trigger, as well as a memory mechanism's limitations. The limitation is disclosed, so this does not undermine PCME's diagnostic motivation, but the recommendation paragraph and named-system table invite readers to transfer the absolute losses to practical deployments. Label these as prompt-adapter stress results wherever they support design advice. A stronger follow-up would use task-matched ongoing activities and an explicit future-use objective, with a trigger sensitivity check on the controlled histories themselves; the document-audit trigger check does not provide that transfer test.

### W2: Storage results do not identify an efficiency advantage of a memory design

**Severity**: Minor
**Evidence Anchor**: text: paper_v2/sec/discussion.tex, "local updates and append-only stores keep them, and a prior-aware write policy"
**Confidence**: 5 — inspected storage and retrieval settings in frameworks.py.

The controlled comparison combines LlamaIndex's 12-fact cap, whole-memory rewrites, uncapped append-only storage, and full history. Mem0 retrieves eight entries; Nemori's dump includes episodic and semantic stores. Shared backbones and histories do not equalize stored bytes, delivered tokens, write calls, or retrieval work. Therefore the results demonstrate guessing at different observed delivery levels, but do not establish which memory design offers the best retention at comparable resources. In particular, keeping everything does not isolate the benefit of Nemori's prior-aware component; STATUS.md explicitly notes that it retained both versions rather than selectively filtering congruent facts. Qualify the design recommendation and report descriptive storage/context sizes from saved snapshots. A stronger comparative claim would require a resource frontier and an ablation of the prior-aware component.

### W3: The dataset's target is recognition after storage, not applied memory use

**Severity**: Minor
**Evidence Anchor**: dataset: framework_study/stimuli/items_v2_final.jsonl, preference fields probe_task and behaviour_regex; framework_study/src/probe.py, QA request construction
**Confidence**: 5 — inspected the probe and counted the relevant item fields.

All current controlled probes provide the two candidate answers. Only 7 of the 58 preference pairs contain an executable probe_task and both behavior checks, and probe.py does not use those fields. Thus remembering a procedure here means selecting its order label, not carrying it out; remembering a preference means naming it, not following it in a new response. The present paper mostly respects this scope, but the release should call the resource a controlled recognition/retention diagnostic. It cannot by itself establish long-horizon adaptation, transfer of learned procedures, or practical personalization. A compact secondary application track using the existing preference tasks and several updated rules would be more informative than hundreds more pairs. Such a track is an extension, not a prerequisite for the narrower PCME contribution.

### W4: The release specification needs a clearer provenance and reuse contract

**Severity**: Minor
**Evidence Anchor**: text: framework_study/stimuli/datasheet.md, Creators, "LLMs were used only to measure the items"; Distribution and licence, "licence to be chosen by the PI"
**Confidence**: 5 — checked the datasheet against the item and evaluation code.

The creator statement simultaneously attributes authoring to Claude and says LLMs never generated the items. It should distinguish the authoring model from the measurement models. Before presenting this as a reusable benchmark resource, finalize its own-data licence, provide one executable local scoring example, and specify which reader/prompt/decoding combinations each frozen subset and prior measurement support. Separate the 504-item catalogue from the 432-item cross-family study subset. These are tractable release tasks; no human study is needed to repair them. An independent LLM review of item plausibility and ambiguity could supplement the existing gates, with agreement and exclusions reported honestly, while human validation remains an explicitly unperformed limitation.

~~~yaml suggested-references
[]
~~~
