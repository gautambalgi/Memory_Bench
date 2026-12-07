# Harbor memory attribution dashboard

[Download the interactive dashboard (ZIP)](https://raw.githubusercontent.com/gautambalgi/Memory_Bench/main/dashboards/memory-attribution/harbor-dashboard.zip). Extract it and open index.html in your browser. It works offline without Python or an API key.

[View the charts on GitHub](memorybench-linkedin-results.png).

Use the experiment selector for the staging expiry probe, clarified pilot, or original pilot.
Choose a decision to focus the plots, and select a repeat to compare the actual answers and notes.
Original-rule accuracy uses the fixed operational answer key. Replacement agreement measures
whether the reply followed the substituted note. The difference chart always uses the original
key and pairs each treatment with the full-memory run from the same task and repeat.

Each condition has two repeats. The dashboard uses the three completed runs and reports latency
and token usage within each selection. The staging probe used a 6,000-token cap and the pilots
used a 4,000-token cap. Treat the observations as exploratory.

From the repository root, rebuild the dashboard from the saved local run files:

    python dashboards/memory-attribution/build.py

The default input directory is the bundled evidence folder. Run python dashboards/memory-attribution/share_graphic.py to regenerate the chart-only PNG on Windows with Pillow and Segoe UI. The generated HTML includes the exact
prompts and model replies from these synthetic experiments.
