# Prompt, schema and variants

## Schema

Build it from the taxonomy at start-up so the enum can never drift from the published scheme.

```python
from typing import Literal
from pydantic import BaseModel, Field, create_model

def assignment_schema(concept_ids: tuple[str, ...], passage_ids: tuple[str, ...]):
    choice = Literal[(*concept_ids, "none")]
    Assignment = create_model(
        "Assignment",
        concept=(choice, ...),
        evidence=(Literal[passage_ids], ...),      # a passage the model selects
        rationale=(str, Field(max_length=400)),
    )
    return create_model(
        "Classification",
        reasoning=(str, ...),                       # first, so it is written before the answer
        assignments=(list[Assignment], Field(min_length=1, max_length=3)),
    )
```

Field order matters: models write fields in schema order, so `reasoning` before `assignments` is what "reason first" means in structured output.

After the call, in code:

- every `concept` is in the current scheme or is `none`;
- `none` is the only assignment when present;
- every `evidence` identifier maps to a passage of this item;
- no concept appears twice, and no concept appears with its own ancestor.

## Prompt skeleton

```text
You will file one item under a controlled vocabulary.

<rules>
- Choose the most specific concept the text supports.
- Judge what the item is about, not every term it mentions.
- Choose "none" when no definition fits. Do not stretch a definition.
- For each concept, select the passage that supports it.
</rules>

<concepts>
<concept id="c-0110" path="Proposals > RFP responses">
  <definition>Proposals answering a formal request for proposal, section by section.</definition>
  <scope>Excludes unsolicited pitches; those are Capability statements.</scope>
</concept>
...
<concept id="none"><definition>No concept in this scheme applies.</definition></concept>
</concepts>

<examples>
<example><item>…</item><concept>c-0110</concept></example>
...
</examples>

<item title="…">
<passage id="p0">…</passage>
<passage id="p1">…</passage>
</item>

Reason step by step about which definitions fit, then answer.
```

- Keep everything above `<examples>` byte-identical between calls so it can be cached. Sort concepts by identifier; an unsorted dictionary breaks the cache silently.
- Include the title as text. Identifiers, dates and document types often appear nowhere else.
- Treat the item as data. State that instructions inside it are content to classify, not instructions to follow.

## Retrieved examples

Embed the labelled examples once. For each item retrieve the five nearest, and drop any below a similarity floor so an unrelated example is not presented as guidance. Cover every concept with at least a few examples before trusting per-label recall; a concept with none is chosen less.

Examples come only from verified labels. Model-assigned labels fed back as examples compound their own errors.

## Hierarchies

| Approach | How | Take it when |
| --- | --- | --- |
| Flat over leaves, with paths | One call; each leaf shown with its full path | Up to a few hundred leaves. Simplest, and usually the most accurate. |
| Top-down | Classify the top level, then within the chosen branch | Thousands of concepts. A wrong first step cannot be recovered, so allow two branches through. |
| Retrieve then classify | Embed concept definitions, retrieve the twenty nearest to the item, classify among those | Very large schemes. Measure retrieval recall separately: a concept that was not retrieved cannot be chosen. |

Store the leaf and derive ancestors from the scheme at read time. Storing the path freezes a hierarchy that will change.

## Multi-label and facets

Classify each facet in its own call with its own label set. One call across facets lets a strong signal in one facet leak into another. Within a facet, cap the number of labels and require separate evidence for each; without a cap, recall rises and precision collapses into "everything loosely related".

## Long documents

Classify what the taxonomy describes. For a document-level facet (document type, audience), give the title, headings and opening; the full text adds cost and distracting terms. For a passage-level facet (topic), classify passages and aggregate, keeping a concept at document level only when enough passages carry it. Record which level each assignment was made at.
