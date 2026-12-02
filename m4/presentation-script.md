# AI Research Digest Agent

## Ten-minute M4 peer review presentation

**3 December 2026.** Iuliia Liutova presents slides 1–4. Dzhamilia Erkenova takes over at 5:00 and closes at 10:00. Allow about 132 spoken words per minute. Timing excludes audience questions.

[Open the slides (PDF)](peer-review-presentation.pdf) · [Download the editable PowerPoint](peer-review-presentation.pptx) · [Read the full review](../REVIEW.md)

## Slide 1. AI Research Digest Agent

**Iuliia · 0:00–1:05**

*Start with the reader and the question that triggers a run.*

Suppose you’re working on how to train language models with less memory. On Monday, you open arXiv and see hundreds of new papers. Which ones deserve an hour of your time? That’s the problem Dmitrii and Roman built the AI Research Digest Agent to solve.

It takes a researcher’s interests and a date range. It finds papers, reads abstracts and can inspect a passage when it needs more evidence. In the weekly experiment, it delivered seven recommendations. For each one, the reader gets a link, a short summary and an explanation of why the paper fits their work.

That last part matters. A title can sound relevant even when the experiment was done in a different setting. We wanted to know whether the agent notices that distinction, whether its summaries deserve the reader’s trust, and whether the digest actually arrives.

## Slide 2. Three ways to choose the reading list

**Iuliia · 1:05–2:30**

*Read the rows from top to bottom. Define BM25 and E5 in everyday language.*

The team built three versions. All three can screen papers, ask for more evidence and produce a digest. What changes is which papers they see first and who gets to challenge the selection.

ReAct starts with a keyword ranking called BM25. A single model chooses its next action. It might inspect a paper, search for another one, or decide it has enough evidence to finish. Exploration adds E5, a model that ranks papers by similarity to the researcher’s interests. After the agent has made its first valid list, a checker gets one chance to question that draft.

Debate uses the same initial ranking method as Exploration. Two reviewers then examine the candidates from different angles. One looks for a close fit. The other looks for papers the reader might otherwise miss. An editor sees their disagreements and makes the final call.

Keep one detail in mind for later. Moving from ReAct to Debate changes both the initial ranking and the decision process. That makes a difference when we interpret the winning score.

## Slide 3. Exploration sometimes discarded a stronger draft

**Iuliia · 2:30–3:45**

*Point first to week 2, then to the two lost rating points in week 5.*

We could actually test what the extra check did, because the team saved both the first draft and the delivered list. Dmitrii rated a paper one if he wanted to read it, half a point if it might be interesting, and zero otherwise. Seven papers can therefore earn up to seven points.

In week two, the checker questioned one paper. The agent replaced it with a paper on the geometry of low-rank adaptation, which Dmitrii rated one. The list went from three and a half to four and a half points. That’s the kind of improvement you’d hope for.

Then look at week five. The first draft earned five and a half. The revision dropped two papers Dmitrii wanted to read and added two he rated zero. It finished at three and a half. The checker requested a revision in all seven weeks. We would keep the first valid draft and grade both versions blind before deciding how much authority to give the checker.

## Slide 4. Paper relevance leaves summary accuracy untested

**Iuliia · 3:45–5:00**

*Use the ORCA example to distinguish a quotation mismatch from an unsupported claim, then hand over.*

The weekly score also has a blind spot. Imagine leaving the same seven papers in the digest and changing one word in a summary from “increased” to “decreased.” Every relevance point stays the same, even though a reader may walk away believing the opposite result.

We compared three hundred and seven evidence quotations with the source text the model could see. Twenty-six had no exact match. One example shows why we checked the cases individually. In the ORCA paper, the source text repeated numbers when it rendered the mathematics. The digest cleaned up the wording, but both reported loss reductions still agreed with the source.

At our meeting, the authors said that a faithful paraphrase can be useful. We agree. We would let the software copy direct quotations from saved passages, and ask a human to check whether the summary preserves the numbers and the conditions. That would give the team a way to measure its original goal of ninety-five percent supported claims. Dzhamilia will take you through the run that produced no digest at all.

## Slide 5. One missing assessment stopped Debate

**Dzhamilia · 5:00–6:10**

*Follow the original attempt and the restart, counting both toward the reader’s wait.*

One Debate run shows the cost of a small omission. The coverage reviewer received thirty candidates and assessed twenty-nine. The validator spotted the gap. That was a useful check, because the editor needed a complete review. But the run stopped before delivering any papers.

We asked the team how they recovered. Their answer was to restart the application. The original attempt took about one hundred and sixty-three seconds. A later manual retry worked and took another four hundred and seventy-nine. The reader waited almost eleven minutes of processing time for one digest.

There’s an easier recovery to test. Keep the twenty-nine valid assessments and ask for the missing paper once, using the remaining budget. Report how many requests succeeded on the first attempt, how many eventually succeeded, and how much time the retries added. Here Debate delivered nine out of ten first attempts. Both alternatives delivered all ten.

## Slide 6. Was Debate the right choice?

**Dzhamilia · 6:10–7:50**

*Compare agents down each column. The two columns use different tasks and digest sizes.*

Now we can look at the team’s choice. For the weekly reading list, Debate gave Dmitrii eight unwanted papers in forty-nine slots. Exploration gave him ten and ReAct twelve. Debate’s estimated model cost was almost the same as ReAct’s, although it took about a minute longer. If I were choosing a system for Dmitrii to try next Monday, I’d choose Debate too.

The weekly average hides some disagreement. Debate beat ReAct in three weeks, tied once and lost three times. The uncertainty interval includes zero. We saw a different ordering in the repeated experiment, where Exploration came first and Debate last on completed runs.

At our December second meeting, the team explained why it trusted the weekly result more. Those ratings reflected Dmitrii’s actual reading interests week by week. The repeat experiment reused one fixed pool with a thousand papers. It included one hundred and twenty-two human-rated papers and eight hundred and seventy-eight assumed negatives. Every paper the agents actually delivered had a human rating. The limitation is how far this particular pool represents next week’s reading.

Our two original reviews weighted those trade-offs differently. We support a monitored pilot with Debate and would keep ReAct as a fallback. To reconsider the choice, run all three on fresh weeks, then switch the reviewer policy while keeping the ranked papers and tools identical.

## Slide 7. What we liked about the agent

**Dzhamilia · 7:50–9:00**

*Describe the actual LoGRA disagreement and the editor’s decision before discussing the logs.*

Our favorite part was being able to follow a real editorial disagreement. In week two, both Debate reviewers considered a paper called LoGRA. The coverage reviewer saw a connection to Dmitrii’s interest in memory-efficient training. The precision reviewer raised a narrower question. The evidence came from post-training. How much could it tell someone who cared about pretraining?

The editor kept the paper and told the reader about that limitation. Dmitrii gave it half a point. That’s a good example of what an agent can contribute even when a paper is only a partial match. It gives the reader a reason to open the paper and a reason to read it carefully.

We could reconstruct that decision because the team preserved the candidate lists, reviewer comments, final outputs and blind human ratings. They even retained the failed attempt. Those records let another team check where the agent helped, where it lost a good paper, and where a claim still needs evidence.

## Slide 8. What we would fix before the final presentation

**Dzhamilia · 9:00–10:00**

*Close with three things the authors could demonstrate on 17 December. Pause for questions.*

For the final presentation, we would ask the team to demonstrate three concrete changes. First, take the same ranked papers and compare an editor working alone with an editor who sees reviewer feedback. Repeat that on fresh weeks so the architecture decision rests on more than one run.

Second, pick a finished summary and put its claims next to the passages that support them. Show how many claims survive that check, especially when numbers or qualifications matter. Third, replay the missing-paper case. Show that the agent can recover the single missing assessment within budget, and include the full time the reader waited.

Our conclusion is that Debate is worth trying for this reader. The team already has the traces and human judgments it needs to test when that choice pays off. Thank you. Please ask us questions.
