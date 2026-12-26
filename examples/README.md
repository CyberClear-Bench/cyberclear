Assessment records
==================

The [example file](assessments.jsonl) contains two synthetic assessments for testing the arithmetic. Each line holds one JSON object with a distinct case ID.

| Field | Meaning |
| --- | --- |
| `id` | Unique nonempty case identifier |
| `steps` | One normalized score per reference step, each in [0, 1] |
| `prefix` | Number of consecutive correct reference steps from the start of a multi-step chain |
| `extra` | Number of unsupported actions following a complete multi-step chain, default 0 |
| `detail` | Separate match counts for entities, directed relations and attributes |
| `scenario` | Overall scenario agreement supplied by the assessor, in [0, 1] |
| `compiled` | Boolean outcome of the first DOT compilation attempt |

For a single step the toolkit reports Single. For several steps it reports Loose as the mean step score. Strict uses the independently assessed prefix. The prefix ends at the first partial or incorrect event, a break in causal order, or an unsupported action. Omit prefix and extra for a single-step case.

For N steps and a prefix of K steps, Strict is K/N if K is less than N. When the entire chain matches, the score is 2N/(2N + U), where U is the number of extra actions. In the second example, the step scores are 1, 0.5 and 1. Loose is 5/6 and Strict is 1/3.

Detail combines three groups named `entities`, `relations` and `attributes`. Each group records its `reference` and `predicted` counts plus a `matches` array. Each one-to-one pair contributes one weight drawn from 0, 0.25, 0.5, 0.75 or 1. Unmatched items remain in the counts. The group score is twice the sum of the weights divided by the sum of the two counts. The group weights are 0.35, 0.45 and 0.20. A group with no items on either side is excluded and the remaining weights are normalized. Two entirely empty inventories raise an error.

The summary reports a count and a mean for each applicable metric. A dimension without observations has a null mean. Pass@1 is the share of records with a successful first compilation. Scores for Single and Scenario are supplied directly by the assessor.

Case diagrams
-------------

[reference.dot](reference.dot) and [agentverse.dot](agentverse.dot) reproduce the relationships described in Section 5.7. The dashed links identify the three unsupported dependencies. Both examples omit low-level graph styling and timeline metadata from the original case.
