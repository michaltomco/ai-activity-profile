# AI engineering activity

Self-reported usage dashboard for my Antigravity, Command Code, Codex and Hermes Agent sessions, sourced from retained logs on my desktop and VPS. Only aggregated day/model counters are published.

[Open the dashboard](https://michaltomco.github.io/ai-activity-profile/)

[Official ChatGPT / Codex activity profile](https://chatgpt.com/u/macthegreatest)

Run `python collect.py --remote contabo > usage.json` to refresh locally using Herdr. The internal `--records` mode is for deduplication between machines; publish only the aggregate. Token fields retain the providers' reported semantics and are not added into a combined total. Codex records are derived from changes to cumulative token counters, ignoring repeated checkpoints. Hermes session/model totals are assigned to the last recorded activity date, so daily placement is approximate. Coverage depends on available logs.
