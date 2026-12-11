# 0001. Compose professional roles within repository adoption

## Status

Read-only listing and preview implemented in the development checkout, 2026-12-11. The
maintainer’s instruction to continue after the preview proposal was taken as approval for
that checkpoint. The persistence and reconciliation decisions below remain proposals.

## Context

A person can use the architect recipe on a Copilot/Azure DevOps machine and a researcher can
use the same skills on a Claude/Codex/GitHub machine. Saving those roles should answer “what
work am I doing here?” The machine profile already answers how clients are configured. The
repository manifest already records the hosting and adoption choices.

The existing selection model stores explicit packs and individual skills. On the GitHub path,
a selected pack can also contribute servers to project configuration. In packs-only and
personal adoption, the writer rebuilds a manifest from recognized fields. Flattening roles
into those pack fields would lose their origins, and an older writer could drop a new field.
[Selection](../../src/repo_template/selection.py) · [Repository dispatch](../../src/repo_template/repository.py) · [Manifest writer and version check](../../src/repo_template/scaffold.py).

## Decision proposed

**Scope and storage.** Start with optional roles per checkout. Team choices follow the shared
manifest for full and packs-only adoption. One person’s choice follows the existing private
manifest for personal adoption. Preserve the existing check for simultaneous private and
shared adoption. A machine-wide preference or a personal overlay on a team manifest would
need its own design and privacy tests.

**Definitions.** Introduce a flat role catalog in the maintained standards tree. A role has a
stable ID, a short description, canonical pack IDs and individual project-selectable skill IDs.
Use the eight IDs in the role guide as the vocabulary. A recipe needing only supplied notes
can have empty membership. Global skills and client-specific helpers may appear as usage
guidance. They are outside the resolver’s dependency set. Reject duplicate role IDs, unknown
members, nested roles and global-only skills used as project members during catalog validation.
[Role and client mappings](../professional-roles.md#starting-points-by-role-and-client).

**Persist intent.** Keep explicit packs and skills in their current fields. A new optional
`roles` list holds only role IDs. Resolve against the selected standards catalog on each
preview, showing the skills added or removed when a definition changes. Offer a newer
role-aware writer version before writing any role-bearing manifest. An older supported CLI
must refuse that manifest before writes. Read missing `roles` as empty. Existing no-role
checkouts keep their current behavior and require no role migration.

**Resolve skills and permissions independently.** Expand each role’s pack members and individual
skills. Union those skills with those supplied by explicit selections. Deduplicate by skill ID
and sort deterministically. Retain all origins in the preview, including the role and pack path.
Run the existing compatibility checks on the logical pack and skill union before applying.
For MCP planning pass only the explicitly selected packs through the existing server and grant
logic. A role contributes zero server selections, grants, native plugins or client settings,
even if a referenced pack has a server or the machine already has its optional grant.
[Existing pack exclusions](../../src/repo_template/standards.py) · [Server planning](../../src/repo_template/repository.py).

**Removal and failure.** Removing one role removes only its contribution. If an explicit
skill is also supplied by a role, removing the explicit selection leaves the role contribution
visible. For example, an explicitly selected `architecture-designer` survives removal of an
architect role that also supplies it. Existing mutually exclusive packs or skills produce a
preview error naming both origins before writes. If a retained role or required skill is
missing from the local catalog, stop reconciliation and preserve existing links. Let the user
explicitly remove an obsolete role and preview the surviving selections. Missing optional
clients or tools receive an availability note and the document-only recipe. Reuse existing
tracked-file and symlink ownership checks for cleanup.

## Consequences and alternatives

Keeping the current recipes alone has the lowest maintenance cost. It leaves each user to
track which selections still serve a second role when the first is removed. Saving the
expanded union would simplify listing, but a shared skill’s origin could no longer be
recovered reliably. Storing role IDs retains that information at the cost of resolving the
catalog for preview and update. Pinning each role’s contents in every checkout would freeze
membership across standards updates and add a second maintenance mechanism. The proposed
preview makes revisions visible using the existing standards lifecycle.

## Acceptance and review

1. Preview role membership and explain its origins on both supported machine profiles. Test
   a clean no-role checkout, two overlapping roles, an explicit selection, an empty role,
   changed definitions, conflicts and missing references. Listing and preview leave the
   checkout, machine state and installed standards untouched.
2. For a subsequent write-capable slice, exercise new and existing full, packs-only and
   personal adoption with temporary homes. Cover a first adoption with only a role selected,
   including an empty-membership role, in the existing adoption preflight. Check and update
   must agree, repeated update must
   be idempotent, and private adoption must preserve visible Git status. Test older-writer
   refusal, interrupted reconciliation and preservation of edited or project-owned files.
3. Compare role-only selection of a server-bearing pack to explicit pack selection, including
   optional grants present, absent and revoked. Verify Claude and Codex config and Copilot
   skills on the respective host fixtures. Require the same integration state as an equivalent
   no-role update with the same explicit choices. Identify fixture coverage separately from
   any actual host-client exercise.

The local preview reads `.agents/professional-roles.json` from the selected standards checkout.
Recorded pack and individual selections may participate in a preview. The next maintainer
decision concerns persisted role IDs and their migration, removal and recovery behavior.
Global preferences and external integrations have separate scopes.
