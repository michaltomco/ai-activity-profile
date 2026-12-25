# AI engineering activity

Self-reported usage dashboard for my Antigravity, Command Code, Codex and Hermes Agent sessions, sourced from retained logs on my desktop and VPS. Only aggregated day/model counters are published.

[Open the dashboard](https://michaltomco.github.io/ai-activity-profile/)

[Official ChatGPT / Codex activity profile](https://chatgpt.com/u/macthegreatest)

Run `python collect.py --remote contabo > usage.json` to refresh locally using Herdr. The internal `--records` mode is for deduplication between machines; publish only the aggregate. Token fields retain the providers' reported semantics and are not added into a combined total. Codex records are derived from changes to cumulative token counters, ignoring repeated checkpoints. Hermes session/model totals are assigned to the last recorded activity date, so daily placement is approximate. Coverage depends on available logs.

## Automatic refresh

The desktop user systemd timer collects desktop and Contabo activity four times daily at 00:00, 06:00, 12:00 and 18:00 Prague time, catches up after offline periods, and retries failed refreshes after 15 minutes. Contabo collection has a five-minute timeout. Git pulls and pushes retry after 10 and 30 seconds to allow connectivity to recover after wake. It publishes only the aggregate JSON to the main branch. Install the supplied units from this checkout:

```sh
mkdir -p ~/.config/systemd/user
cp systemd/ai-activity-profile.{service,timer} ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now ai-activity-profile.timer
systemctl --user start ai-activity-profile.service
```

The desktop must be running with access to Contabo through Herdr and authenticated Git access to the repository. View refresh status with `journalctl --user -u ai-activity-profile.service`.
