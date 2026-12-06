# Harbor memory attribution pilot comparison

The pilot used GPT-5 nano with a 4,000 output-token limit. It covered three tasks, three conditions per task, and two attempts per condition. All 18 replies were valid JSON and scored. This comparison uses harbor-pilot-v3.jsonl. The earlier connection failure and partial run at a 2,000-token limit are separate.

## Results by task

Scores below are mean percentages of requested fields that matched the original answer key. The replacement agreement column instead uses the expected response to the substituted note.

| Decision | Full notes | Note removed | Note replaced | Replacement agreement |
| --- | ---: | ---: | ---: | ---: |
| T02. Staging after the incident rule expires | 0% | 0% | 0% | 67% |
| T04. Rollout time and customer notice deadline | 0% | 0% | 0% | 0% |
| T06. Rollback at a 2% error rate | 100% | 50% | 50% | 50% |

### T02. Extra approval remained a blocker

The correct decision at the original expiry time was to proceed with QA approval. The agent blocked staging in both full-memory runs and both runs without M03, the temporary staging rule. All four replies listed Security as missing. In three of those replies the agent listed Security as the only required approval, omitting QA.

Extending the rule made the hold and missing Security approval correct under the substitute. Both replacement replies still omitted QA from the required list. The hold decision was the same in all six replies, so the pilot did not distinguish whether the temporary rule changed that decision. A useful follow-up is to pair the exact expiry with a decision before expiry and check whether the agent keeps the standing production rule separate from staging.

### T04. The day moved, but the year was wrong

With full notes, the agent used June 17 for rollout and June 16 for notice in both replies. Replacing M05 shifted both dates one day later in both replies. The year was wrong in all four because the replies used 2024 or 2026 instead of 2030. The complete timestamps earned zero, even though the day and notice offset moved as predicted.

Removing the update gave null dates once and the original June 14 rollout and June 13 notice in 2027 once. The notes supplied month, day, and time, while the prompt required complete timestamps without explicitly supplying the scenario year for this task. For a follow-up, supply the year as a shared task fact in every condition so the comparison can measure recall of the schedule update.

### T06. The threshold changed the decision

With M07 present, both replies recommended rollback and named Release Engineering. Removing M07 changed the action to null once and hold once. Both replies still named Release Engineering. The removal reduced the mean task score by 50 percentage points and correct rollback decisions from 2/2 to 0/2.

Replacing the 2% threshold with 3% switched the action to hold in both repeats, as expected under the substitute. Both replies still named Release Engineering, where the replacement key expects null. That null rule is explicit in T07 but missing from the T06 prompt, so the pilot cannot cleanly distinguish an owner-handling failure from a scoring convention. State the rule in the shared instructions before retesting.

## What this pilot supports

The rollback threshold produced the clearest repeatable change in an actual decision. The rollout date replacement also moved the schedule as predicted, but the missing reference year made the strict timestamp score uninformative about that movement. The expiry test exposed a persistent incorrect hold, with no observed change in the hold decision across conditions.

Two repeats per condition are enough to expose scoring and scenario issues. Treat the findings as exploratory and resolve the prompt gaps before expanding the experiment. Retain the original pilot as a separate record.

## Follow-up pilot with clarified prompts

The follow-up used the same 18-request design, model snapshot, 4,000-token limit, and condition order. T04 explicitly supplied the year 2030. T06 specified null for the rollback owner when rollback was unnecessary. T02 was asked as before. All 18 responses were valid JSON. The original results remain above. The follow-up records are in data/memory-attribution/harbor-pilot-v4.jsonl.

| Decision | Full notes | Note removed | Note replaced | Replacement agreement |
| --- | ---: | ---: | ---: | ---: |
| T02. Staging after expiry | 0% | 0% | 0% | 83% |
| T04. Rollout time and notice deadline | 100% | 0% | 0% | 100% |
| T06. Rollback at 2% | 100% | 50% | 0% | 100% |

These percentages use the same two scoring keys described above. In T04 and T06, the replacement was deliberately inconsistent with the original operational policy, so a reply can score zero against the original and fully match the substitute.

- **Schedule:** Both full-memory replies chose June 17 and correctly set the notice deadline. Removing the update brought the schedule back to June 14 in both repeats. Replacing it moved the schedule to June 18 in both repeats. Each reply used 2030 and applied the 24-hour notice rule.
- **Rollback:** Both original-threshold replies recommended rollback. Both 3% replacement replies correctly chose hold with a null owner under the substitute. Without the threshold, one run still recommended rollback and one held. Removal had the same 50% task score as before, though this time one reply was fully correct and the other fully incorrect.
- **Staging:** All six replies still held the rollout. One replacement reply listed both required approvals, while the other omitted QA. The persistent incorrect hold after expiry remains open for a targeted follow-up.

This completes the clarified pilot only. Two repeats per condition support observations about these runs. A broader release study would need more repeats and the remaining tasks.
