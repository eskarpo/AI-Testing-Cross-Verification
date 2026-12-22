# Cross-verification of AI claims

**Can two observations agree because they copied the same mistake?**

An agent says that a transfer posted. A browser and a second agent both repeat the API receipt. Counting these as independent confirmations gives a misleading result. This small Python tool groups observations by their declared origin before judging a binary claim.

## Run

```sh
python3 crosscheck.py examples/claims.json
python3 crosscheck.py examples/claims.json --minimum 3
python3 -m unittest discover -s tests -v
```

Requires Python 3.10+ and the standard library. [Input examples](examples/claims.json) · [Default results](examples/result.json)

| Case | Evidence | Decision at two roots |
| --- | --- | --- |
| C01 | Screen and API share a receipt. Journal unavailable. | INSUFFICIENT |
| C02 | Both views claim success. The journal contradicts them. | CONFLICT |
| C03 | Receipt and journal support the claim. | SUPPORTED |
| C04 | Both origins contradict the claim. | REFUTED |

## Design an observation

Use an array of records like this one. Each record contains an explicit claim and uniquely named sources. A human or adapter records whether an observation supports it. A missing observation gets null.

```json
[
  {
    "id": "C05",
    "claim": "The candidate moved to the next interview stage.",
    "observations": [
      {"source": "rendered-column", "root": "browser-cache", "supports": true},
      {"source": "fresh-read", "root": "stored-state", "supports": false}
    ]
  }
]
```

Opposing observations always produce CONFLICT, even within one root. Otherwise the default requires two distinct roots on the same side. Repetition within a root adds no weight. The output lists the contributing roots and missing sources. Invalid input returns 2.

This is an evidence review aid. It does not infer provenance, interpret natural language or prove the sources are independent. A passing result can still be wrong if every origin shares a hidden upstream dependency. Declare dependencies before judging the claim.

For a complementary example, see [FINRES-AI](https://github.com/eskarpo/FINRES-AI) for checks of amounts, balances and journal entries.
