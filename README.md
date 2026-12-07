# MemoryBench

MemoryBench is a Python and Streamlit workbench for testing how AI agents use tools and memory. Each part explores a different question and links to its own scenarios, results, and dashboard.

[Read the project report](reports/MemoryBench-Project-Report.md) for the walkthrough of Parts 1 and 2, what each experiment found, and links to the results.

## Experiment index

| Part | Case study | Question | Where to try it |
| --- | --- | --- | --- |
| [Part 1](#part-1-comparing-memory-setups) | Study Assistant | How do three memory setups compare on the same tutoring tasks? | [Public Streamlit demo](https://memory-bench.streamlit.app/) |
| [Part 2](#part-2-testing-individual-memory-notes) | Harbor software release | Which specific notes change a release decision when removed or replaced? | [Download dashboard (ZIP)](https://raw.githubusercontent.com/gautambalgi/Memory_Bench/main/dashboards/memory-attribution/harbor-dashboard.zip) · [View charts](dashboards/memory-attribution/memorybench-linkedin-results.png) |

## Part 1: Comparing memory setups

### What we built

We started with an agent that can calculate, count words, and work with files in its run workspace. Its dashboard records tool calls, results, errors, and timing. We then used a Python Study Assistant to compare three memory setups:

| Setup | Context available to the assistant |
| --- | --- |
| **Session only** | The current chat. |
| **Saved summary** | The current chat and a saved summary for the learner. |
| **Retrieved notes** | The current chat and individual notes selected for the question. |

### What we found

I validated the agent's tools, error recovery, workspace isolation, and run exports. Then I ran seven Study Assistant scenarios with the same model across all three memory modes. The scenarios test tutoring behavior, recall across chats, updated facts, relevance, and learner isolation.

| Result | Session only | Saved summary | Retrieved notes |
| --- | ---: | ---: | ---: |
| Correct recall across chats | 0/2 | 2/2 | 2/2 after retry |
| Scenarios passed | 7/7 | 6/7 | 7/7 after retry |

Session only passed its recall checks by asking for missing context. Both memory modes recalled the learner's study topic and updated exam date. Saved summary brought up an unrelated study group. Retrieved notes left it out, and its first recall attempt needed a retry after an incomplete model response.

[Agent validation](reports/MemoryBench-V0-validation.md) · [Study scenarios](scenarios/README.md) · [Session-only baseline](reports/Study-Assistant-baseline-v1.md) · [Saved-summary results](reports/Study-Assistant-saved-summary-v1.md) · [Retrieved-notes results](reports/Study-Assistant-retrieved-notes-v1.md)

## Part 2: Testing individual memory notes

### What we built

The release coordinator receives notes about approvals, dates, and rollback rules. The runner
keeps the task and model fixed, then removes or replaces one note and repeats the request.
It scores each requested field, tracks whether the agent followed a replacement, and saves
the notes, raw reply, latency, and token usage.

### What we found

| Decision | What happened in the pilot |
| --- | --- |
| **Release date** | The agent chose June 17 with the update, returned to June 14 when that note was removed, and chose June 18 when the update was replaced. Each result repeated. |
| **Rollback at a 2% error rate** | The 2% threshold produced two rollback recommendations. Removing it produced one rollback and one hold. A 3% threshold produced two holds. |
| **Staging approval** | After the temporary rule expired, the agent kept blocking staging in both repeats, even with that note removed. The cause is still open. |

The offline dashboard includes **44 recorded responses** from the original pilot, clarified
pilot, and staging expiry probe. Each condition has two repeats. These are exploratory results.

- [Download the interactive dashboard (ZIP)](https://raw.githubusercontent.com/gautambalgi/Memory_Bench/main/dashboards/memory-attribution/harbor-dashboard.zip). Extract it and open index.html in your browser. It works offline without Python or an API key.
- [Dashboard guide and rebuild instructions](dashboards/memory-attribution/README.md)
- [Chart-only summary](dashboards/memory-attribution/memorybench-linkedin-results.png)
- [Scenario and scoring rules](scenarios/software-release-memory-attribution.md)
- [Pilot comparison report](reports/Software-Release-Memory-Attribution-Pilot.md)

### Run the experiment

After [setting up the project locally](#try-it-locally), preview the pilot or staging probe without making API requests:

```bash
python -m memorybench.attribution
python -m memorybench.attribution --staging-boundary
```

To collect new results, configure `OPENAI_API_KEY` and add `--live` with a fresh `--output` path.
The scenario instructions give the settings used for the recorded runs.

## Try it locally

Use Python 3.11 or newer. Clone the repo, then create and activate a virtual environment.

```bash
git clone https://github.com/gautambalgi/Memory_Bench.git
cd Memory_Bench
python -m venv .venv
```

Activate it with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in Windows PowerShell. Then run:

```bash
python -m pip install -e .
python -m streamlit run app.py
```

Open [localhost:8501](http://localhost:8501). **Compare** and **Guided demo** work without a key. For a live experiment or the **Study Assistant**, expand **OpenAI API key** in the sidebar, enter your own key, and select **Use key for this session**. Live requests are billed to the account that owns the active key. See [.env.example](.env.example) for local configuration.

Runs and learner memory are stored locally in SQLite. Learner profiles are designed for local testing. Anyone with access to the same app instance can select a profile.

## Next

The Part 1 public demo entry point is `streamlit_demo.py`. It opens **Try a memory scenario**, where visitors can switch memory modes and inspect recorded replies without an API key. **Compare** shows the full results, and **Guided demo** runs the scripted agent example within each visitor's session.

Planned work includes a broader Part 2 experiment and repeatable runs across all three Part 1 memory setups.
