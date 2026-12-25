# Join Recall Relay

Pick an [open issue](https://github.com/aetna000/recall-relay/issues) or propose another engine. Fork, branch from main and open a draft PR. You can contribute without providing proprietary engine code. Document a versioned local command that another permitted operator can run.

Use the same question manifest, runner revision, and output format. Run `python -m unittest discover -s tests` and `python smoke.py`. New adapters should include a toy test and cleanup instructions. No remote uploads by default. Keep secrets, raw conversations, private answer keys, model weights, generated databases and personal machine paths out of commits.

For a reproduction, submit a new directory under `results/` with run.json, results.jsonl and the details in [the template](RESULTS_TEMPLATE.md). Do not replace another team's results. For an analysis-only contribution, start with the questions where the two baseline rankings differ.

Discuss protocol changes before changing the runner. Version the new protocol and preserve the old tag. Contributions to this repository are under Apache-2.0 except attributed third-party material under its own terms. Cite each team's contribution and obtain consent before naming joint authors.
