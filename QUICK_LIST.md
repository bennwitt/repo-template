# Everyday repo-template checklist

With the CLI installed, open a terminal at the root of the project you want to work on.
These role and project commands work on both supported machine profiles.
For first-time setup, follow the [machine guide](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md).

## 1. Preview a professional role

```bash
repo-template globals --list roles
repo-template globals --list roles --role ai-solutions-architect --role researcher --repo .
```

The first command lists eight roles. In the second command’s output, find the line beginning
`skill:source-driven-development <-`. The names on the right show that both roles supply it.
The preview is read-only. You can stop here or explore the [other roles and their exercises](docs/professional-roles.md#starting-points-by-role-and-client).

## 2. Add the skills you want

The `enterprise-architecture` pack supplies both skills in this example and has no MCP servers.
Choose **one** preview based on how you want this project managed:

| Project setup | Preview |
| --- | --- |
| Already managed by repo-template, or first adoption with the full Python/uv baseline | `repo-template check . --pack enterprise-architecture` |
| First adoption, skills for me alone in a team checkout | `repo-template check . --personal --pack enterprise-architecture` |
| First adoption, a shared skills setup for the team | `repo-template check . --packs-only --pack enterprise-architecture` |

Read the proposed changes. If you want them, repeat your chosen command with `update` in
place of `check`, keeping its flags. Then run `repo-template check .`. A clean result prints
`Standards are current.` Later runs remember the adoption profile. On a full Python/uv project,
the preview also includes any baseline file updates. [Adoption details](CHEAT_SHEET.md#adopt-an-existing-repository).

## 3. Adjust a project’s selections

| I want to… | Command |
| --- | --- |
| See the selected packs | `repo-template globals --list packs --repo .` |
| See individual skills and which packs supply them | `repo-template globals --list skills --repo .` |
| Preview adding just the search skill | `repo-template check . --skill hybrid-search` |
| Preview removing that individual selection | `repo-template check . --remove-skill hybrid-search` |
| Preview removing the architecture pack | `repo-template check . --remove-pack enterprise-architecture` |
| Choose interactively, preview, then confirm | `repo-template update . --select` |

In a pack or skill listing, `[x]` marks an explicit selection. A skill marked `[ ]` can still
be available through a pack. Look for `via selected pack` below its name.
Use the name after `pack:` or `skill:` in a listing. To apply a previewed selection change,
repeat its flags with `update`, then run `repo-template check .`. A skill stays available
while another selected pack or individual selection supplies it.

## Refresh a project with its current selections

From an already adopted project, run `repo-template check .`. If it proposes changes you
want, run `repo-template update .`, then `repo-template check .` again to verify.

## Check the machine installation

`repo-template --version` shows the CLI version and the standards checkout for an editable
install. On a Claude/Codex machine, check that checkout with
`bash "${AI_DEV_STANDARDS:-$HOME/aiDevStandards}/setup-machine.sh" --check`.
For an organization-managed Copilot installation, follow the
[Copilot setup guide](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#copilot-only-machines-with-azure-devops).
The [cheat sheet](CHEAT_SHEET.md) covers machine updates, project checks and troubleshooting.
