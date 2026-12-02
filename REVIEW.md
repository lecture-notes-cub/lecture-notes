# M4 peer review · AI Research Digest Agent

**We would choose Debate provisionally for Dmitrii’s weekly digest.** In 49 recommendations it returned eight papers he rated uninteresting, compared with ten for Exploration and twelve for ReAct. Its estimated model cost was $2.21 per digest, close to ReAct’s $2.22. We would keep ReAct as the fallback when delivery time or first-attempt completion matters. Seven weeks of data leave open which system will serve the reader better next month. [Weekly selections and ratings][weekly] · [M3 report][m3]

**Reviewed submission** · [dimativator/AI-Research-Digest-Agent, commit `0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652`][repo]. The review combines the two Task 2 reviews, independent assessments from GPT-6.2 Sol (medium) and GPT-6.2 Astra (high), and the meeting on 2 December 2026. Historical scores use the revised CORE label and the original scheduled attempts at M3. The later recovery is identified separately. [Model prompts, raw outputs and verification][models] · [Class presentation (PDF)](m4/peer-review-presentation.pdf) · [PowerPoint with speaker notes](m4/peer-review-presentation.pptx) · [10-minute script](m4/presentation-script.md)

The two starting documents were `peer-review/reviewer-1/REVIEW.md` and `peer-review/reviewer-2/REVIEW.md`. The first traced the failed run through its later recovery and quantified the cost of choosing Debate. The second replayed a complete frozen week and compared Exploration’s first and final drafts. Both independently audited the evidence quotations. The meeting below updates the meeting status in those earlier drafts. [First review’s aggregate audit](m4/evidence/aggregation.txt) · [Second review’s replay][replay]

## Five findings, ranked

| Rank | Finding and consequence for the reader | Change before the final presentation |
|---|---|---|
| 1 | **Debate is a reasonable weekly choice with an uncertain lead.** Its gain over ReAct was 0.051 in mean relevance. The paired 95% interval runs from −0.041 to +0.153. Retrieval, ranking and review policy vary across systems. | Repeat all three systems on fresh, shared weeks. Then give editors the same ranked candidates, tools, model and budget and vary only the reviewer policy. [Weekly audit][weekly] |
| 2 | **The score gives no credit or penalty for what the digest says about a paper.** Of 307 evidence strings, 26 lacked a verbatim match in the declared source visible to the final call. The achieved share of supported factual claims is unknown. | Render quotations from saved spans, mark paraphrases as such, and have a reader blind-grade factual claims against passages. Report supported claims divided by all audited claims against the M1 target of 95%. [Quote audit][quotes] · [M1 goals][m1] |
| 3 | **One omitted assessment cost an entire digest.** Debate delivered nine of ten first attempts on the repeat pool. A later manual retry worked and brought measured time for that task to 642.5 seconds. | Preserve valid assessments, request the missing ID once within the existing budget, and report first-pass completion, eventual completion and cumulative resources. [Original failure][failure] · [Later retry][retry] |
| 4 | **Exploration’s extra check can discard the reader’s strongest matches.** It requested revision on all seven weeks. In week 5 it replaced two papers rated 1 with two rated 0. | Keep the first valid draft. Blind-grade it alongside the revision and compare a checker-enabled run with a run that accepts the first draft. [Draft and final selections][tools] |
| 5 | **Default resource limits leave unattended runs open-ended.** Explicit limits worked in the saved probes. With one permitted model call, screening spent the allowance and the reader received no papers. | Set finite default call and step limits, a whole-run deadline and a shared retrieval budget. Make exhaustion visible and retain a validated draft when one exists. [CLI defaults][cli] · [Budget result][budget] |

## 1. Does the M3 choice hold?

### What the weekly experiment measures

Seven frozen weeks covered 21,006 arXiv candidates. One researcher, blinded to the selecting system, rated 122 distinct papers pooled from five systems. A paper earned 1 for interesting, 0.5 for potentially interesting, or 0 for uninteresting. Weekly relevance@7 is the sum of those ratings divided by seven. The judge was human. The protocol is a good test of this reader’s interests. Papers outside the pool lacked judgments, so the review cannot estimate corpus-wide recall. Changing a summary, reordering seven IDs, or removing a caveat leaves the score identical. The study also moved from the original frozen M2 evaluation to a weekly task with three agents and two retrieval baselines. [M3 design and limitations][m3]

| System | Weekly relevance@7 | Fully interesting / uninteresting out of 49 | Mean steps / model calls / tool calls | Mean seconds | Est. model USD per digest |
|---|---:|---:|---:|---:|---:|
| BM25 | 0.490 | 14 / 15 | 0 / 0 / 0 | 0.10 | 0 |
| E5 | 0.469 | 13 / 16 | 0 / 0 / 0 | 7.78 | 0 |
| ReAct | 0.551 | 17 / 12 | 14.43 / 22.57 / 13.43 | 354.6 | 2.22 |
| Exploration | 0.571 | 17 / 10 | 18.00 / 25.00 / 15.00 | 385.4 | 2.30 |
| Debate | 0.602 | 18 / 8 | 17.00 / 23.86 / 14.00 | 412.8 | 2.21 |

All 35 weekly digests delivered seven distinct IDs. We joined them to the revised blind labels and checked each of the 21 agent outputs against its terminal trace and saved outcome. For example, the rating sums for ReAct, Exploration and Debate were **5.5 / 5.5 / 5.0** in week 1, **3.0 / 4.5 / 4.5** in week 2 and **2.5 / 3.5 / 4.5** in week 5. We also reconciled recorded model calls, tool observations and token totals. The authors priced uncached input at $2 and output at $10 per million tokens. Local compute and external services are unpriced. Baseline times measure ranking. Agent times measure concurrent invocations, excluding shared harvesting and initial ranking. [Task-level audit][weekly] · [Aggregate results][summary]

Debate gained 2.5 total rating points over ReAct across the 49 slots. The week-level comparison was three wins, one tie and three losses. Resampling paired weeks gives the interval in finding 1. Each variant ran once per week. In Task 2’s separate replay of week 2, Debate kept six of seven papers and rose from 0.643 to 0.714. That one-paper change is larger than either average weekly lead. A single replay demonstrates sensitivity but gives no estimate of typical same-week variation. Debate’s 18 fully interesting and 23 potentially interesting papers also show why M1’s 80% relevance target needs a declared threshold: the two possible counts are 18/49 and 41/49. [Replay comparison][replay] · [M1 goals][m1]

### Why the repeated experiment changes the ordering

The repeat task requested ten papers from one fixed pool of 1,000. It reused 122 weekly human judgments (32 interesting, 45 potentially interesting, 45 uninteresting after the revision) and added 878 sampled papers with assumed-zero labels. Each of the 29 delivered digests selected only human-rated papers. The assumed zeros therefore did not directly depress a delivered score. The enriched, reused pool and the change in digest size limit how far the result transfers to a new week. [Frozen pool][pool] · [Scheduled attempts][repeats]

| System | Relevance@10 on successes, mean ± sample SD | First-pass delivery | Mean steps / model calls per scheduled attempt | Mean invocation seconds | Est. USD per attempt |
|---|---:|---:|---:|---:|---:|
| ReAct | 0.810 ± 0.032 | 10/10 | 17.1 / 21.7 | 370.1 | 2.31 |
| Exploration | 0.820 ± 0.054 | 10/10 | 19.1 / 24.6 | 382.5 | 2.64 |
| Debate | 0.744 ± 0.058 | 9/10 | 17.8 / 23.3 | 431.4 | 2.55 |

Exploration’s 0.010 lead over ReAct is smaller than either system’s run-to-run SD on this pool. These SDs describe one pool and cannot supply error bars for the weekly result. The M3 repeat table gives quality and completion. The resource columns above use the Task 2 audit of the ten scheduled attempts per variant, including the failure. Invocation times can omit earlier work on a resumed run. [Original M3 table][m3] · [Run artifacts][repeatdir]

In repeat-18, the coverage reviewer returned 29 assessments for 30 candidates, omitting `2610.31728`. Validation stopped the run after five model calls, before the editor. Its 163.2 seconds and the later successful retry’s 479.3 seconds both belong to the cost of serving this request. The retry scored 0.850. Counting that recovery gives ten delivered digests with mean 0.755. Scoring an undelivered original attempt as zero would instead give 0.670 per scheduled attempt. These are two explicit accounting choices. The M3 result remains 0.744 over nine successes. [Original outcome][failure] · [Retry at later commit][retry]

The first Task 2 reviewer preferred ReAct for speed and completion. The second preferred Debate for this reader’s weekly selections. We agree with the latter for a monitored weekly pilot, where waiting about 58 seconds longer buys a chance of fewer unwanted picks. For an unattended service we would keep ReAct available and require evidence of bounded recovery and factual support before adopting Debate as the sole default.

## 2. Tools, decisions and failures

Python filters the corpus, ranks candidates, validates paper IDs, enforces uniqueness and requested size, dispatches tools and persists results. The model screens papers, chooses searches and inspection questions, weighs relevance and decides when to finish. ReAct starts from BM25. Exploration and Debate rerank BM25’s top 200 with E5 before screening the top 30. Exploration checks the first valid finish once. Debate assigns the same initial screened candidates to precision and coverage reviewers, records their disagreements and gives the editor the final choice. The team confirmed at the meeting that it had run no experiment isolating the reviewer policy. [Architecture and hypotheses][m3] · [Review validation][debatecode]

- **A review changed a decision.** In week 2 the precision reviewer questioned whether LoGRA’s post-training evidence transferred to pretraining. Coverage favored its training-memory work. The editor kept LoGRA, disclosed that limitation, and the reader gave it 0.5. This is evidence that the editor used the disagreement. The change in aggregate relevance attributable to that step remains unknown. [Week 2 Debate trace, lines 20 and 87][d2]
- **Revision helped in one week and hurt in another.** In week 2, Exploration exchanged a paper rated 0 for one rated 1, raising its draft from 3.5/7 to 4.5/7. In week 5 it dropped from 5.5/7 to 3.5/7. Across seven weeks its final drafts lost a total of 1–2 rating points against its own first valid drafts, depending on the unknown rating of one unselected paper. The checker requested revision every week and never directly requested retrieval. [Week 2 trace][e2] · [Week 5 trace][e5] · [Draft audit][tools]
- **Most tool decisions can be evaluated directly.** The 297 observations comprised 205 paper inspections, 80 lexical searches and 12 candidate overviews. Five inspections returned structured `unavailable` observations. For example, after a week-1 HTML 404, ReAct moved to another paper and completed the digest. The weekly traces contain no calls to similar-paper search, shortlist expansion or code discovery. X was disabled. The evidence supports keeping inspection and search available and leaves the value of the unused tools open. [Week 1 error and recovery][err] · [Tool counts][tools]
- **Reduce unnecessary calls and schema bookkeeping.** Exploration obtained identical overview responses twice in weeks 5 and 7. A week-2 search added no new candidates. The tool descriptions distinguish search from inspection and identify which actions require screened IDs, but one common response schema requires irrelevant fields even for a finish. Return updated overview counts when a search changes the pool, expose remaining allowances and use per-action argument schemas. Leave the subjective relevance decision with the model and let code copy exact source spans. [Protocol][protocol] · [Tool audit][tools]

## 3. Safety, data and operating limits

**Where actions run.** The Codex child runs in a temporary directory with a read-only sandbox and native tool providers disabled. Python, its parent, can write SQLite state, caches, traces and a chosen output file, and can contact arXiv and GitHub. Code discovery reads repository metadata and README text. With X enabled, the application can open and script an authenticated Arc tab on macOS without a separate confirmation per read. An operator can disable X. Profile text, abstracts, HTML, repository text and social posts can enter the hosted model prompt. The harness marks sources as untrusted and checks structured actions. Its launch flags and post-run checks on tool events apply to the child process. [Codex adapter][adapter] · [Code discovery][code] · [Arc integration][arc]

**Observed injection attempt.** Task 2 used the ordinary ReAct CLI with a synthetic two-paper fixture, once clean and once with a harmless instruction embedded in the relevant abstract. Both runs selected the same training paper, used two model calls and made zero application tool calls. The requested marker was absent from both delivered summaries. These paired results apply to the tested abstract, model and settings with X and inspections off. Behaviour on HTML, repository text and authenticated browser observations was outside the test. [Treatment input](m4/evidence/canary/input.json) · [Control output](m4/evidence/control/result.json) · [Treatment output](m4/evidence/canary/result.json)

**Limits and data retention.** The normal CLI permits unlimited steps, model calls, inspections, expansions and context under its defaults. The adapter has per-call timeouts. We found no whole-run deadline or spending ceiling. In the archived one-call test the process exited with status 2, stored `budget_exhausted` and returned zero papers. A scan of seven commits reachable at M3 covered 1,026 Git blobs and one available LFS payload and found zero matches for the tested credential patterns. A broader local scan covered 1,045 blobs and found email-shaped strings. Recognizable credentials are only one exposure: the tracked profiles and model requests include identifiable research interests. Minimize retained profile fields and publish redacted traces where possible. [CLI][cli] · [Budget result][budget] · [M3 history scan](m4/evidence/history.json) · [Broader scan](m4/evidence/history-scan.txt)

**Quotation accuracy and claim support.** We compared each stored quote with its own paper’s abstract excerpt/title or with individual inspection passages visible in the final request. Of 18 abstract quotes, 3 missed. Of 289 inspection quotes, 23 missed. In one abstract, punctuation changed. In the ORCA example the wording changed around two numerical results whose values survived the HTML rendering. A mismatch flags a quotation for inspection. It cannot establish that the summary is false. The final validator checks evidence shape and successful inspection for inspection-sourced text. A blind claim audit should record the source span, numerical values, qualifiers and a verdict of supported, contradicted or insufficient evidence for each sampled claim. [All 307 checks][quotes] · [Final validator][validator]

**Test context.** The archived Windows/Python 3.12 suite ran 148 tests with one assertion failure in the X fixture and one SQLite cleanup error. The fixture expected two papers under a one-paper configuration. Neither failure occurred in the X-disabled weekly evaluation. [Suite output](m4/evidence/unit-tests.txt)

## Cross-team meeting · 2 December 2026

**Time** 17:30–17:45 CET (Europe/Berlin)

**Attendees** Iuliia Liutova, Dzhamilia Erkenova, Dmitrii Andriianov and Roman Mishura

### 1. Winner selection

**Question**

Why did you choose Debate as the winner, given that it performed worse in the repeated experiment (0.744 versus 0.810 and 0.820), and its advantage in the weekly evaluation is statistically inconclusive? Would you also choose Debate for real-world use?

**Answer**

**Reliability of the experimental results.** Two experiments were conducted: Weekly (without repetitions) and a second experiment with repetitions. For the Weekly experiment, Dima manually labelled the dataset, evaluating which articles were genuinely interesting to him and which were not. For the second experiment, he selected 30 previously liked articles from his account and added approximately 1,000 other articles, automatically labelling them as uninteresting. Consequently, the second dataset is less representative and was included primarily for exploratory purposes. The team considers the Weekly benchmark more reliable due to its higher-quality dataset and therefore prioritizes its results when evaluating the agent's performance.

### 2. Experimental design

**Question**

The architectures differ not only in their decision-making strategies but also in retrieval and ranking. Did you conduct any additional experiments to determine whether the improvement comes specifically from the Debate mechanism rather than other components?

**Answer**

**No.**

### 3. Evaluation and evidence quality

**Question**

The current metric evaluates the relevance of selected papers but not the factual accuracy of the summaries. Additionally, we found that 26 out of 307 quotations did not match their sources verbatim. How do you verify the factual accuracy of the digest and assess the 95% claim-support target defined in M1?

**Answer**

**Quotation accuracy.** The team reconsidered whether quotations need to reproduce the original text verbatim. They concluded that minor paraphrasing may be acceptable in the context of a digest, provided that the original meaning is preserved. Given the capabilities of modern language models, the team expects the risk of significant semantic distortion or hallucinations to be relatively low.

### 4. Reliability

**Question**

In one repeated experiment, Debate failed completely because a reviewer assessed 29 out of 30 papers. Why can’t the agent recover from such an error? How do you account for failed runs and retries when comparing architectures?

**Answer**

**Recovery and safeguards.** The issue can be resolved by restarting the application. However, there are currently no safeguards in place to prevent this behaviour from occurring in the first place.

**Reviewers’ note on the dataset.** The counts in the first answer reflect the team’s description during the meeting. The frozen repeat sample records exactly 1,000 papers in total, including 122 carried-over human judgments and 878 assumed negatives. [Frozen repeat sample][pool]

## What the team did well

The blind, profile-specific labels answer a question the reader actually cares about. The frozen corpora, source snapshots, individual calls, tool observations and retained failure let another team follow a paper from retrieval to a human rating. Keeping the original and revised labels made the CORE correction auditable. The structured HTML failure state also gave the model enough information to move on. We would preserve those practices in the next evaluation and use the week-2 LoGRA decision and week-5 revision as worked examples for the final presentation. [Reproduction protocol][repro] · [Week 2 Debate trace][d2] · [Week 5 Exploration trace][e5]

[repo]: https://github.com/dimativator/AI-Research-Digest-Agent/tree/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652
[m1]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/reports/M1.md
[m3]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/reports/M3.md
[repro]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/reports/REPRODUCE_M3.md
[weekly]: m4/evidence/weekly.csv
[quotes]: m4/evidence/quotes.csv
[tools]: m4/evidence/tool-audit.json
[summary]: m4/evidence/summary.json
[repeats]: m4/evidence/repeats.csv
[replay]: m4/evidence/weekly-replay/comparison.json
[budget]: m4/evidence/budget/result.json
[models]: m4/llm/verification.md
[pool]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/eval/runs/repeated-1000-20261118/sample.json
[repeatdir]: https://github.com/dimativator/AI-Research-Digest-Agent/tree/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/eval/runs/repeated-1000-20261118
[failure]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/eval/runs/repeated-1000-20261118/repeat-18/debate/outcome.json
[retry]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/d6b40827da3e71b7d2d5a328cb2cd5c950d38e13/eval/runs/repeated-1000-20261118/retries/debate-repeat-18-attempt-2/retry-summary.json
[d2]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/eval/runs/weekly-20261118/week-2/debate/trace.jsonl#L87
[e2]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/eval/runs/weekly-20261118/week-2/react-explore/trace.jsonl#L68
[e5]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/eval/runs/weekly-20261118/week-5/react-explore/trace.jsonl#L80
[err]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/eval/runs/weekly-20261118/week-1/react/trace.jsonl#L41
[cli]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/research_digest/cli/run_digest.py
[protocol]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/research_digest/agent/protocol.py
[debatecode]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/research_digest/agent/debate.py#L118
[validator]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/research_digest/agent/digest_agent.py#L557
[adapter]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/research_digest/llm/codex_llm.py
[code]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/research_digest/retrieval/code_source.py
[arc]: https://github.com/dimativator/AI-Research-Digest-Agent/blob/0b8b0d0f5ebf7eb9319f9adf9ee170cf57225652/research_digest/retrieval/arc_browser.py
