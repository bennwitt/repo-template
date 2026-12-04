---
name: taxonomy-classification
description: "Classify or tag content against an existing taxonomy with an LLM: a closed label schema, definitions and retrieved examples in the prompt, a verbatim evidence quote per label, an explicit no-fit answer, hierarchy and multi-label rules, retries, and scoring against a gold set. Use when auto-tagging documents, tickets or passages."
---

# Classifying against a taxonomy

The taxonomy is the contract; classification is one model call per item held to that contract by code. The model supplies judgment, and everything that can be checked (label membership, the evidence quote, the hierarchy) is checked outside it.

To design or change the taxonomy itself, use `taxonomy-design`. A label that keeps being confused with its sibling is usually a definition problem, fixed there.

## 1. Fix the contract

- **Closed label set.** Build the output schema from the published taxonomy so the label field is an enum of concept identifiers. Structured output then guarantees the shape. It does not guarantee the content: validate membership in code as well, and reject, never coerce, an unknown value.
- **Identifiers out, labels in.** Show the model labels and definitions; receive identifiers. A renamed label then breaks nothing.
- **A no-fit answer.** Include an explicit `none` option with its own definition ("no concept in this scheme applies"). Without it the model files everything somewhere and the gaps in the taxonomy stay invisible.
- **Evidence.** Every assigned label carries a quote from the item. Check in code that the quote occurs verbatim in the text; a label whose quote is not found is rejected. Better still, number the item's passages and have the model select a passage, so a fabricated quote cannot be expressed.
- **Version.** Store the taxonomy version, the prompt hash and the model with every assignment.

## 2. Build the prompt

In this order, so the stable part is a cacheable prefix:

1. The task and the rules below.
2. The label set: for each concept its preferred label, definition, scope note, and for a hierarchy its path.
3. Retrieved examples: the few labelled items most similar to this one.
4. The item, last.
5. A request to reason first, then answer.

Each layer was measured in Anthropic's classification cookbook on its support-ticket set: definitions alone about 70% accuracy, adding retrieved examples 94%, adding reasoning before the label 97%. Expect a different size of effect on your data and the same ordering. Retrieved examples do the most work between near-neighbour concepts, because they show how similar wording was filed before.

Rules to state in the prompt:

- assign the most specific concept the text supports, and its parent only when no child fits;
- judge what the item *is about*, not every term it mentions;
- answer `none` when no definition fits, and never stretch one;
- for multi-label facets, at most the stated number, each with its own evidence.

Prompt layout, examples and the hierarchy variants are in [references/prompting.md](references/prompting.md).

## 3. Run it so one failure costs one item

- **Retry transient failures.** On one measured run, 287 of 8,967 items failed validation on the first pass and all but 53 passed unchanged on retry: provider variance, not a vocabulary gap. Retry a validation failure up to twice before recording it.
- **Record failures as results.** An item that still fails is stored as `unclassified` with its reason. A missing row stalls every downstream step that expects one per item.
- **Idempotent by key.** Key each result on item hash, taxonomy version, prompt hash and model, so a rerun pays only for what changed.
- **Batch when latency does not matter.** Batch APIs halve the cost; results arrive in any order, so join on the key, never on position.

## 4. Score against a gold set

Have a person label 100 to 200 items, drawn to include every concept and the known hard pairs. Then:

```bash
python scripts/score_labels.py gold.jsonl predicted.jsonl
```

The script prints accuracy, precision, recall and F1 per label, the most confused pairs, Cohen's kappa, and the `none` rates. Read it as follows.

| Finding | Meaning | Fix |
| --- | --- | --- |
| One pair dominates the confusion list | Two concepts overlap | Sharpen both scope notes, or merge (in `taxonomy-design`) |
| A label has high precision and low recall | Its definition is narrower than its use | Widen the definition or add examples |
| High `none` on answerable items | Missing concepts or missing alternate labels | Review the `none` items for new concepts |
| Low `none` where gold says none | The model is stretching definitions | Strengthen the no-fit rule and its definition |
| Accuracy at the human agreement level | The remaining error is in the taxonomy or the items | Stop tuning the prompt |

Two annotators' agreement on the same items is the ceiling. A classifier cannot score meaningfully above the level at which people agree with each other.

## 5. Keep it honest in production

- Review a random sample each period, and every item where two runs or two models disagree. Disagreement is a better review signal than a self-reported confidence number.
- Watch the label distribution, the `none` rate and the rejected-evidence rate. A shift means the content, the model or the taxonomy changed.
- After a taxonomy change, re-classify exactly the items assigned under the affected concepts and versions.
- Human corrections become retrieved examples. Version them like code: a wrong example teaches the error to every similar item.

At very high volume, label a sample with the model, verify it, and train a small classifier on those labels (the TnT-LLM pattern); keep the model for the items the small classifier is unsure of.

## References

- [references/prompting.md](references/prompting.md): prompt skeleton, schema, hierarchical and multi-label variants, long documents. Read when writing the classifier.
