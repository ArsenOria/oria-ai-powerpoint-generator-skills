# Comparison input

Run with Python 3.9 or newer.

```sh
python3 -B scripts/compare_exports.py /path/to/review.json
```

Keep the comparison input and its generated editability audits in one directory. The input has three top-level fields.

- `brief` contains an `id` for the precise revision, a `title`, and the same `requirements` array for all candidates.
- `criteria` lists objects with a unique `id`, a short `label`, an integer `weight`, and a `criterion` describing the review requirement. Weights total 100.
- `candidates` lists at least two exports with unique `id` and `label` values. Each supplies the common `brief_id`, a sibling audit JSON filename under `inventory`, and a `scores` object.

Key each reviewed score by criterion ID. Record the integer `score` from zero to five, a one-line `evidence` note, and the relevant one-based `slides` array. Use zero for an assessed requirement that fails. An omitted score remains pending, so a partially reviewed candidate has no weighted total. For a complete review, multiply each score divided by five by its criterion weight and sum the results out of 100.

The inventory establishes package observations such as chart parts or images. Use a rendered export and the approved source brief to verify fidelity, layout, and any behavior that matters on reopen. Confirm the reported brief revision matches the input actually supplied to each generator.
