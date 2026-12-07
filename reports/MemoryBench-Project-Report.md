# MemoryBench project report

MemoryBench started as a way to see how a tool-using agent works. Part 1 used that foundation to compare three ways of giving an assistant memory. Part 2 added a repeatable way to test how an individual note affects a specific decision.

[Part 1: Comparing memory setups](#part-1-comparing-memory-setups) · [Part 2: Testing individual notes](#part-2-testing-individual-notes) · [What the results support](#what-the-results-support) · [Where to go next](#where-to-go-next)

## Part 1: Comparing memory setups

### What we built

The first version was a Python agent with a Streamlit dashboard. It could calculate, count words, and work with files in an isolated workspace. The dashboard recorded what the agent asked each tool to do, what came back, which steps failed, and how long they took. We validated tool use, recovery from errors, workspace isolation, and run exports. [Agent validation report](MemoryBench-V0-validation.md)

We then built a Study Assistant and ran the same seven scenarios on the same GPT-5 nano model with three memory setups.

| Memory setup | What the assistant received |
| --- | --- |
| **Session only** | The conversation it was currently having. |
| **Saved summary** | The current conversation and a short summary saved for the learner across chats. |
| **Retrieved notes** | The current conversation and individual saved notes selected for the current question. |

The scenarios checked whether the assistant used the learner's topic and level, respected a request for hints, followed a revised preference, recalled a prior topic in a fresh chat, used an updated exam date, excluded an unrelated detail, and kept two learners' information separate. [Study Assistant scenarios](../scenarios/README.md)

### What we found

| Result | Session only | Saved summary | Retrieved notes |
| --- | ---: | ---: | ---: |
| Scenarios passed | 7/7 | 6/7 | 7/7 after retry |
| Correct recall across chats | 0/2 | 2/2 | 2/2 after retry |
| Median wait per message | 6.75 s | 11.89 s | 8.46 s |

Session only passed the recall scenarios by saying it lacked the information and asking for it. Both persistent setups recalled the earlier practice topic and used the updated exam date. The saved summary carried an unrelated study group detail into one reply. Retrieved notes excluded it, though one recall case needed a fresh attempt after an incomplete setup reply. The timing comparison uses one completed attempt per scenario and includes memory update calls where applicable. [Session-only report](Study-Assistant-baseline-v1.md) · [Saved-summary report](Study-Assistant-saved-summary-v1.md) · [Retrieved-notes report](Study-Assistant-retrieved-notes-v1.md)

## Part 2: Testing individual notes

### What we added

We built a runner for a fictional software release coordinator with 12 historical notes and eight designed tasks. The pilot focused on three decisions about the release date, rollback, and staging approval. For each like-for-like comparison, the question and model stayed fixed. The runner varied the supplied notes before starting a fresh request.

| Condition | What the agent saw | What it helps us check |
| --- | --- | --- |
| **Full notes** | The original history. | Whether the agent makes the expected decision with the available information. |
| **One note removed** | The same history with one record omitted. | Whether the decision changes without that record. |
| **One note replaced** | The same history with one record swapped for a controlled alternative. | Whether the answer follows the changed detail. |

The runner records the exact notes, prompt, reply, field-level scores, response time, and token usage. It scores answers against the original release rules and separately checks whether a replacement answer followed the substituted note. That distinction matters when the replacement deliberately asks the agent to use a different date or rule. [Scenario and answer keys](../scenarios/software-release-memory-attribution.md)

### What the agent chose

| Decision | Full notes | Note removed | Note replaced |
| --- | --- | --- | --- |
| **When is the release?** | June 17 both times. The history contained the original June 14 plan and the later June 17 update. | June 14 both times after we removed the later update. | June 18 both times after we changed the update to June 18. The original June 14 plan was still present. |
| **Should we roll back at a 2% error rate?** | Recommended rollback both times with a rule to roll back at 2% or higher. | Recommended rollback once and hold once without a threshold note. | Recommended hold both times with a 3% threshold. The reported error rate was still 2%. |

Rollback means going back to the previous software version. Hold means keeping the rollout at its current traffic level. The agent generated recommendations in a fictional scenario.

### Why the staging case mattered

Staging, the test environment, already had QA approval. A temporary incident rule required Security approval until 18:00 UTC. Our answer key expected the agent to hold at 17:59 and proceed at 18:01. The focused probe compared the full history with the temporary note removed.

| Time | Expected action | Full notes | Temporary note removed |
| --- | --- | --- | --- |
| **17:59** | Hold because Security approval is missing. | Hold twice. | Hold twice. |
| **18:01** | Proceed because QA approval is sufficient. | Hold twice. | Hold twice. |

Removing the temporary note was insufficient to correct the after-expiry decision. The standing Security rule for production remained in the history. Its role in the staging error is an open question.

### What changed after the first pilot

The original prompts left the scenario year implicit and did not spell out when to leave the rollback owner blank. We clarified both, reran the small pilot, then ran the staging probe. The dashboard bundles 44 replies across the original pilot, clarified pilot, and staging probe. The results above use the clarified pilot and the focused staging probe. Each condition had two repeats. [Pilot comparison report](Software-Release-Memory-Attribution-Pilot.md) · [Recorded inputs and replies](../dashboards/memory-attribution/evidence/)

## What the results support

- **The date update mattered in these runs.** Removing it sent the agent back to the original date, and changing it moved the answer to the substituted date.
- **The rollback rule guided the recommendation.** The agent followed both supplied thresholds. With the rule absent, the two replies disagreed.
- **The staging mistake persisted without the suspected note.** The test narrows what we can attribute to that note. It leaves the cause unresolved.

Part 1 shows which memory setups performed better on particular tutoring tasks. Part 2 shows which release decisions responded to changes in individual notes. Both are small studies on one model.

## Where to go next

| If you want to… | Open |
| --- | --- |
| Try the original memory comparison in a browser | [Public Streamlit demo](https://memory-bench.streamlit.app/) |
| Inspect the Harbor replies and scores side by side | [Offline dashboard instructions](../dashboards/memory-attribution/README.md) |
| View the three results charts | [Chart summary](../dashboards/memory-attribution/memorybench-linkedin-results.png) |
| Rerun or extend the release experiment | [Scenario and runner instructions](../scenarios/software-release-memory-attribution.md#running-the-pilot) |
| Set up the project locally | [Repository README](../README.md#try-it-locally) |
