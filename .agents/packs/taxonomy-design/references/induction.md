# Proposing a taxonomy from a corpus with a model

A model is fast at reading a thousand items and naming what recurs, and unreliable at deciding what an organisation should commit to. Split the work that way: the model proposes with evidence, people approve.

## What the research measured

- **TnT-LLM** ([arXiv 2403.12173](https://arxiv.org/abs/2403.12173), Microsoft, 2024). Summarise each item, have the model generate a taxonomy from batches of summaries and refine it batch by batch, then label a sample with the model and train a lightweight classifier on those labels for scale. The pattern to copy is the separation: generation, review, then cheap classification.
- **TaxoAdapt** ([arXiv 2506.10737](https://arxiv.org/abs/2506.10737), ACL 2025). Classify the corpus into the current hierarchy, then widen or deepen only where items concentrate. Growth follows the content instead of the model's prior. Reported gains are LLM-judged.
- **LLMs4OL 2025** (ISWC challenge): the best systems combined a commercial model with domain-tuned embeddings and fine-tuning. No single prompt wins ontology learning.

## Procedure

1. **Sample across the corpus**: sources, dates, lengths. A model that sees one folder proposes that folder's vocabulary.
2. **Summarise each item** to a sentence or two stating what it is about and what it is for. Induce from summaries: they fit more items per call and strip boilerplate.
3. **Propose in batches.** Give the model the purpose statement, the structure chosen in the design step, any existing scheme, and a batch of summaries. Ask for concepts, each with a definition and the identifiers of three items that warrant it.
4. **Merge across batches.** Feed the running scheme into the next batch and ask for changes only: additions, merges, splits, each with its evidence. Stop when a batch proposes nothing new.
5. **Check the evidence in code.** Every cited item identifier must exist, and a concept supported by fewer than three items goes to a watch list.
6. **Review as a person.** Apply the hierarchy tests and the definition rules. Rename to the users' words, not the model's.
7. **Trial on held-out items** the model never saw: the coverage and agreement trial from the design step. A scheme that covers its own sample and not the held-out set was fitted, not designed.

## Guardrails

- **Existing identifiers are immutable.** The model may propose a new concept or a change to a definition; it never renames or reuses an identifier.
- **Stability check.** Induce twice from two disjoint samples. Concepts that appear in both are real; concepts in one are sample artefacts until warranted.
- **Granularity is a human decision.** Models default to an even, tidy tree. Real content is lopsided: let the dense areas go deeper and leave the sparse ones flat.
- **Record the provenance** of each accepted concept: proposed by which run, on which sample, approved by whom.

## Expanding a published scheme

Run classification first (`taxonomy-classification`) and look at three signals: the unclassified rate, any concept holding a disproportionate share, and recurring words in the unclassified items. Propose new concepts only for those areas, with the unclassified items as their warrant, and route each through the change process in [governance.md](governance.md).
