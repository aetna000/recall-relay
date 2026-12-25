# Contributing

Thank you for helping. You don't need to share any private code to take part. Please follow the [code of conduct](CODE_OF_CONDUCT.md).

## Ways to help

| You want to | Start here |
|---|---|
| Put a memory system on the leaderboard | [Submission guide](results/leaderboard/JOIN.md) |
| Ask about a system that can't follow the standard | [Ask about a system](https://github.com/aetna000/recall-relay/issues/new?template=1-system.yml) |
| Challenge a mark | [Challenge a mark](https://github.com/aetna000/recall-relay/issues/new?template=2-challenge.yml) |
| Repeat a run that is already published | [Exact settings](systems/README.md), then open a pull request with your results |
| Compare two systems question by question | [Paired track](PARTNER.md) |
| Fix a bug or improve the tools | [Open issues](https://github.com/aetna000/recall-relay/issues) |

## Pull requests

1. Fork the repo and branch from `main`.
2. Make your change.
3. Run the checks. They need only Python 3.10 or newer:

   ```sh
   python3 -m unittest discover -s tests
   python3 leaderboard.py check
   python3 smoke.py
   ```

4. Open the pull request and fill in the template.

**Please leave out** API keys, private data, model weights, databases, paths from your own computer, and keys for blind files that are still being marked.

## Repeating a run

Add a new folder under `results/` with your results and the details in [the template](RESULTS_TEMPLATE.md). Please don't replace another team's results.

## Changing the rules

Open an issue first. A change that affects scores needs a new version of the standard, and the old results stay available.

## Fair play

The AtMem team maintains this repo and has a system on the board, so:

- AtMem follows the same rules as everyone else.
- Entries are published whatever the score.
- Marks for new entries are public, and anyone can challenge them.
- If you'd like to be an independent marker, open an issue. We'd welcome the help.

## Licence

Contributions are under [Apache-2.0](LICENSE), except third-party material, which keeps its own terms.
