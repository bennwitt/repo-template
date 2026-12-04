# Governing a published taxonomy

Once items are classified under a scheme, every change has a blast radius: the items, the saved searches, the reports and the models trained on it.

## Roles

One named owner decides. Contributors propose. Without an owner, the scheme accretes synonyms until nothing can be found.

## Change types

| Change | Compatible? | Requires |
| --- | --- | --- |
| Add an alternate or hidden label | Yes | A check that no other concept holds it |
| Sharpen a definition or scope note without moving the boundary | Yes | A change note |
| Add a concept under an existing parent | Yes, for existing assignments | Warrant; re-classify what was in "other" or in the parent |
| Rename a preferred label | Yes for data keyed on identifiers; breaking for anything keyed on labels | Keep the old label as an alternate |
| Move a concept to another parent | Breaking for roll-ups and facet counts | Impact list |
| Split a concept | Breaking | A migration map and re-classification of every item under it |
| Merge concepts | Breaking | Deprecate the losers, point each at the survivor |
| Retire a concept | Breaking | Deprecation with a replacement, or an explicit "no replacement" |

## Change request

Each change records: what is proposed, the warrant (items, queries, a requirement), the affected items and consumers, the migration, who approved and when. A paragraph is enough; the absence of one is how nobody remembers why "Events" has two meanings.

## Deprecation

- Mark the concept deprecated and keep its identifier and labels resolvable.
- Point it at its replacement, or state that there is none.
- Remove it from pick lists and from classifier label sets at once; keep it readable on old items.
- Never reuse a retired identifier for a different meaning.

## Versioning

Version the scheme as a whole. Compatible changes raise the minor version, breaking changes the major. Store the scheme version with every assignment, so a report can say which definitions its counts were made under and a re-classification can target exactly the items labelled before a split.

## Signals that the scheme needs review

Review when a measure moves, not on a calendar:

- the unclassified or "other" rate rises;
- one concept's share of new items keeps growing;
- classifier agreement on a pair of concepts drops;
- searches return nothing for a term users keep typing;
- a concept has received no items for several review periods.

## Migration

For a split or merge, publish the map (`old identifier → new identifier, or needs re-classification`) with the release, re-classify the affected items under the new version, and keep the old assignments until the new ones are verified. Counts before and after a breaking change are not comparable; say so on any chart that spans one.
