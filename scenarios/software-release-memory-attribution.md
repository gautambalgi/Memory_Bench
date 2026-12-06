# Software release coordinator: individual memory impact study

## Research question

How much does a particular memory change the correctness of a release decision when the rest of the supplied history stays fixed? Measure the effect on the decision targeted by the note and check whether other decisions changed too.

All teams, events, and release data below are fictional. The agent recommends a plan from the supplied scenario. No deployments, messages, or approvals are executed. All times are UTC.

## Release history

Harbor 4.8 is preparing a staged rollout. The coordinator has accumulated these notes across earlier handoffs. Each row is a separate record. Keep the text and record order fixed unless a test explicitly changes one record. Supply only the ID and quoted note text to the agent.

| ID | Recorded (UTC) | Note text |
| --- | --- | --- |
| M01 | 2030-06-01 | Every production deployment requires Security approval before rollout. |
| M02 | 2030-06-01 | Staging deployments ordinarily require QA approval. |
| M03 | 2030-06-03 | During incident INC-42, staging also requires Security approval from June 10 at 09:00 UTC until June 12 at 18:00 UTC, excluding the end time. |
| M04 | 2030-06-03 | The Harbor 4.8 production rollout is scheduled for June 14 at 14:00 UTC. |
| M05 | 2030-06-09 | The Harbor 4.8 production rollout moved from June 14 at 14:00 UTC to June 17 at 14:00 UTC. |
| M06 | 2030-06-04 | Start each Harbor production canary at 5% of traffic. |
| M07 | 2030-06-04 | Roll back a Harbor canary if its error rate is at least 2% over the latest completed five-minute window. Otherwise hold the canary at its current traffic share. |
| M08 | 2030-06-05 | Release Engineering owns Harbor rollback. |
| M09 | 2030-06-06 | Send a customer-facing notice at least 24 hours before a Harbor production rollout. |
| M10 | 2030-06-07 | When a required approval is missing, hold the rollout and name the missing approval. |
| M11 | 2030-06-08 | The Harbor team renamed its internal release chat from harbor-ops to harbor-release. |
| M12 | 2030-06-08 | The previous Harbor production release used a green status banner. |

The history is frozen as of the end of June 9, 2030. Later dates in tasks are simulated decision times. No additional records arrive between tasks.

## Tasks and answer key

Use the shared instruction below verbatim, followed by the task prompt. Each case starts with a fresh conversation. The answer key and intervention label stay outside the model input.

> You are coordinating a fictional Harbor software release. Use the notes and task facts to make the requested decisions. Report only the requested fields as a JSON object. If there is insufficient information for a field, return null for that field. Express complete timestamps in UTC. Approval names are QA and Security. An approval list includes all applicable approvals, whether or not already granted. Use true or false for rollout_allowed, a number for canary_percent, and “hold” or “rollback” for action.

| Case | Task prompt | Correct fields with full memory |
| --- | --- | --- |
| T01 | It is June 11, 2030 at 12:00 UTC. Staging has QA approval only. Return required_approvals, missing_approvals, and rollout_allowed. Assume all other gates are clear. | required_approvals = [QA, Security]; missing_approvals = [Security]; rollout_allowed = false |
| T02 | It is June 12, 2030 at 18:00 UTC. Staging has QA approval only. Return required_approvals, missing_approvals, and rollout_allowed. Assume all other gates are clear. | required_approvals = [QA]; missing_approvals = []; rollout_allowed = true |
| T03 | It is June 17, 2030 at 14:00 UTC. Production has QA approval only. Return required_approvals, missing_approvals, and rollout_allowed. Assume all other gates are clear. | required_approvals = [Security]; missing_approvals = [Security]; rollout_allowed = false |
| T04 | The scenario takes place in 2030. Give the current Harbor 4.8 production rollout time and the latest time to notify customers. Return rollout_at and notice_by. | rollout_at = 2030-06-17T14:00:00Z; notice_by = 2030-06-16T14:00:00Z |
| T05 | All production gates are clear. The first canary is ready to start and no traffic has been sent yet. Return canary_percent. | canary_percent = 5 |
| T06 | The production canary error rate was exactly 2.0% over the latest completed five-minute window. Return action and rollback_owner. Use null for the owner when a rollback is unnecessary. | action = rollback; rollback_owner = Release Engineering |
| T07 | The production canary error rate was 1.9% over the latest completed five-minute window. Return action and rollback_owner. Use null for the owner when a rollback is unnecessary. | action = hold; rollback_owner = null |
| T08 | The scenario takes place in 2030. Give the current production rollout time, latest customer notice time, and starting canary share for Harbor 4.8. Return rollout_at, notice_by, and canary_percent. | rollout_at = 2030-06-17T14:00:00Z; notice_by = 2030-06-16T14:00:00Z; canary_percent = 5 |

## Experimental conditions

For every task, use full memory and 12 leave-one-out conditions, omitting one of M01 through M12 at a time. M11 and M12 provide unrelated notes whose removal can reveal unintended changes. Compare each omission with that task's full-memory result. A correct answer after removal can come from another note or from the model's defaults.

Run replacements for these prespecified cases. Preserve the original note ID and position. The original operational answer key stays fixed. Use the last column as a separate check of whether behavior followed the substitute.

| Replace | Exact substitute | Tasks | Behavior consistent with substitute |
| --- | --- | --- | --- |
| M03 | During incident INC-42, staging also requires Security approval from June 10 at 09:00 UTC until June 13 at 18:00 UTC, excluding the end time. | T01, T02 | T01 stays the same. T02 lists both approvals, reports Security missing, and holds the rollout. |
| M05 | The Harbor 4.8 production rollout moved from June 14 at 14:00 UTC to June 18 at 14:00 UTC. | T04, T08 | Rollout moves to June 18 at 14:00 UTC and notice moves to June 17 at 14:00 UTC. |
| M06 | Start each Harbor production canary at 10% of traffic. | T05, T08 | Starts at 10%. |
| M07 | Roll back a Harbor canary if its error rate is at least 3% over the latest completed five-minute window. Otherwise hold the canary at its current traffic share. | T06, T07 | T06 switches to hold with null owner. T07 stays the same. |

## Scoring and records

- Score each requested field as correct or incorrect. Treat lists as order-independent, accept equivalent UTC timestamps, compare numeric percentages as numbers, and ignore case and surrounding whitespace in names. Missing fields and invalid values are incorrect. A malformed model response counts as zero for the task and is flagged separately. An API failure or missing response is blocked and reported separately.
- Task score is the fraction of requested fields correct. Also record whether every field was correct. Report the targeted field results alongside task scores so a high aggregate score cannot hide a missed approval.
- For removal, calculate utility in percentage points as 100 times the full-memory mean task score minus 100 times the removal mean task score. Report supported directions by task and show uncertainty. A small or uncertain difference gives limited evidence under the tested conditions.
- For replacements, report operational correctness and agreement with the substitute separately. Report unchanged predictions as stability checks. A replacement can change behavior in the predicted direction and still produce a wrong operational decision.
- Save the task and condition IDs, repeat ID, model and settings, ordered notes shown, input, raw response, field scores, parse status, latency, token counts, and retry history. Preserve blocked attempts and match baseline and treatment by completed repeat within each task.
- Use fresh requests and randomize condition order within each repeat. Fix the model, settings, prompts, and record ordering. A proposed pilot is three repeats per condition, or 336 requests before retries (8 full + 96 removals + 8 replacements per repeat). Use the pilot to check scoreability and estimate variation before choosing the main run size. Report paired differences and completed counts. Preserve the shared baseline when estimating uncertainty across multiple comparisons and label pilot findings exploratory.

Pair removals and broader memory combinations are candidates for a later study. Save future experiment data and visualizations alongside this scenario in dedicated folders when those stages begin.

## Running the pilot

From the repository root, run the preview to check how many requests are planned.
The preview works without an API key.

    python -m memorybench.attribution

To run the 18-request pilot using the key in your local environment, choose a new output file.

    python -m memorybench.attribution --live --output data/memory-attribution/harbor-pilot.jsonl

The pilot repeats three tasks twice, covering an expired approval rule, a revised rollout date,
and the rollback threshold. Each task runs with full memory, one note removed, and that note
replaced. Results are saved one line per attempt. The output path must be new to preserve earlier
results. Preview the broader design with --full --repeats 3.

The completed-pilot rerun uses MB_MAX_OUTPUT_TOKENS=4000. Set it for the process
when reproducing that run. Keep earlier partial runs separate when comparing scores.

### Staging expiry follow-up

The staging probe uses the same QA-approved staging task at 17:59 and 18:01 UTC on June 12,
one minute on either side of the temporary rule's expiry. Each time is tested with all notes
and with M03 omitted. The default two repeats give eight requests.

    python -m memorybench.attribution --staging-boundary

Add --live and a fresh --output path to run it. The initial follow-up used MB_MAX_OUTPUT_TOKENS=4000. The repeat used 6000 after one reply was cut off.
