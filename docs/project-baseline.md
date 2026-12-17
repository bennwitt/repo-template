# Create, adopt and update a repository

Choose full adoption for a Python/uv baseline, packs only for shared project skills, or personal adoption for your own skills in a team checkout. Start with the [machine setup guide](../HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md) if the CLI is new to this machine.

## Create a repository

```bash
repo-template new my-service --parent ~/code --description "Processes customer jobs."
cd ~/code/my-service
uv run pytest
```

`new` normalizes the name (`My Service` becomes the project `my-service` with package
`my_service`), refuses to write into a non-empty directory, runs `git init -b main`, points
`core.hooksPath` at `.githooks/`, and creates `uv.lock`. `--python 3.13` changes the Python
version (default `3.12`). Use `--no-git` or `--no-lock` only when another system owns those
steps.

## Bring an existing repository up to standard

```bash
repo-template check  /path/to/repo   # dry run: lists what would change, writes nothing
repo-template update /path/to/repo   # apply, then decide each file that differs
repo-template check  ~/code/*/       # several repositories: one summary line each
```

`update` creates what's missing, merges `pyproject.toml`, `.gitignore` and the VS Code files,
configures the Git hook path (skip with `--no-hooks`), and creates or refreshes `uv.lock` when
`pyproject.toml` changed (skip with `--no-lock`). `check` plans the same steps and also reports
`.repo-template.json` when it is out of date (a new template version, a stale hash), so a clean
`check` means `update` has nothing to do. While other files are out of date too, it lists the
manifest whenever its hashes would change.

A manifest written by a newer `repo-template` than the one you're running stops both commands:
`git pull` the standards repository first, so an out-of-date machine can't downgrade a repository.

### Deciding files that differ

A file that exists and differs from the baseline is never changed silently. In a terminal,
`update` shows a diff of yours against the baseline and asks what to do:

| Choice | Effect |
| --- | --- |
| `o` use the baseline | Replace your file with the baseline's version. |
| `k` keep yours | Keep it, and record in `.repo-template.json` that you accepted this difference. You're asked again only when the baseline's version of the file changes. |
| `m` merge change by change | For each place the two differ: take the baseline's (`y`), keep yours (`n`), or keep both (`b`). A result that differs from the baseline is recorded like `k`. |
| `a` always keep yours | Add the file to `project_owned` in `.repo-template.json`; `update` leaves it alone for good, and doesn't recreate it if you delete it. |
| `s` skip for now | Leave it; `update` asks again next time. |

A merged file that `update` can't merge into (`pyproject.toml` or `.vscode/*.json` that doesn't
parse) offers only keep, always keep or skip: the baseline's version of it is a bare template that
would replace your project's metadata and dependencies, or your editor settings. Fix it by hand
and run `update` again.

A file under an old name (`CONTEXT.md` is now `GLOSSARY.md`, and a `CLAUDE.md` holding the agent
guide moves to `AGENTS.md`) can be moved for you: with `git mv` when the file is tracked, so its
history follows. `update` then lists the lines that still mention the old name. Commit the
staged moves on their own before anything else to keep that history.

Every decision is applied as you make it, so stopping halfway (Ctrl-C) loses nothing. Without a
terminal (scripts, CI, agents), or with `--no-input`, `update` lists the files under
**Preserved for manual review** and exits with `2`; the `repo-template` skill walks an agent
through the same decisions.

### Adopting a repository the baseline didn't generate

`update` infers the name, description and Python version from `pyproject.toml`, and adapts to
what is already there:

- code that lives in `src/` but not in `src/<package>/`, or wherever a `[tool.uv.build-backend]`
  `module-root` or `module-name` puts it other than `src/<package>/`, keeps its layout: no
  package scaffold, smoke test or `[tool.mypy]` table that would name a package the repository
  doesn't have;
- a tool the project already configures (any `[tool.ruff…]`, `[tool.pytest…]` or `[tool.mypy]`
  table) keeps its settings, since adding even a line length changes how it formats code;
- a `CLAUDE.md` that holds the agent guide is offered a move into `AGENTS.md`, instead of
  `update` creating a generic `AGENTS.md` beside it;
- every managed file that differs comes up for a decision, because there's no generation hash
  to prove it unedited.

### Packs only: a repository that isn't Python/uv

A repository with other tooling (a TypeScript app, say) can take just the skill packs and their
MCP servers:

```bash
repo-template update /path/to/web-app --packs-only --pack react
```

That writes a `.repo-template.json` whose `profile` is `packs-only`, the pack links, and the
packs' MCP servers (`.mcp.json`, and an ignored `.codex/config.toml`): no baseline file, hook path
or lockfile. Later `update` and `check` follow the recorded profile, so the flag is needed only
the first time, and `--pack` adds more. `check <repo> --packs-only --pack react` shows what it
would do first. It is refused for a repository on the Python/uv baseline, and for a
`.repo-template.json` another tool wrote, which it never overwrites; every refusal comes before
anything is written. To move a packs-only repository onto the Python/uv baseline later, delete
its `.repo-template.json` and run `update`.
Links are made only where Git ignores them: on a machine where `globals` ran, its global excludes
ignore `.agents/`, `.claude/` and `.codex/` in every repository; elsewhere the repository's own
`.gitignore` needs them, and `update` reports each link it couldn't make.

### Personal: a repository you don't manage

In a team's repository, your skill packs and MCP servers are yours alone. `--personal` adopts it
without changing anything the team sees: nothing is committed, and `git status` stays as it was.

```bash
repo-template update /path/to/team-app --personal --pack react --pack playwright
```

- The manifest is `.git/repo-template.json`, inside the clone's own `.git` folder.
- The links it makes are listed in a repo-template block in `.git/info/exclude`, the clone's own
  ignore file, so they don't depend on the global excludes. Each line ignores only the link: a
  folder of the team's that replaces it after a pull shows as usual.
- The packs' servers go to Claude Code's local scope for this checkout (`~/.claude.json`, used
  only by you), never to `.mcp.json`, and to Codex in `.codex/config.toml`, which the block
  ignores. It goes only into a `.codex/config.toml` that holds nothing else, or one the
  repository's `.gitignore` ignores: never into one the repository tracks, or one with settings
  of your own that only your own rules might hide. If you add settings to the file later, the
  block comes out, and the file shows in `git status` like any file of yours.
- A path the repository tracks is never linked, listed or removed: a team skill with a pack
  skill's name is noted and left alone. A server the repository's `.mcp.json` defines is the
  team's, so the pack's isn't added.
- Every run checks again: a link or Codex block that Git would no longer ignore (the team
  changed its `.gitignore`) is taken out and reported.

Later runs follow the recorded profile, as with packs only. To drop packs or individual choices, use
`--remove-pack` or `--remove-skill` with `update`. To undo it entirely, set both `skill_packs`
and `individual_skills` to `[]`, run
`update` (it removes the links, the block, the Codex block and your local-scope servers), then
delete `.git/repo-template.json`; deleting it first leaves all of those behind.

It needs the top folder of a main checkout, and any run in a linked worktree of one is refused:
Git shares `info/exclude` with linked worktrees (so the Codex line applies there too), and
Claude Code keys local scope by the main checkout, so its servers show there as well, while the
skill links don't. It is refused too once the repository has a `.repo-template.json` of its own;
the error says how to undo the personal adoption first; in a sparse checkout, where a team
file outside the checkout can land on a link or the Codex file; and in a subfolder of a personal
checkout, unless that subfolder has a `.repo-template.json` of its own. `git clean -fdx` deletes
the links and the Codex file like any ignored file; `update` puts them back.

## Create or adopt an Azure Repos project

On a Copilot/Azure machine, `repo-template new my-project` selects the Azure Python/uv
baseline automatically. To adopt a populated project or migrate a repository created with
0.8, preview `repo-template check ./my-project --hosting azure-devops`, then apply the same
selection with `repo-template update ./my-project --hosting azure-devops`. The manifest
remembers the host on other machines. An existing GitHub project keeps its recorded host.

Preview the Copilot catalog from either machine with
`repo-template globals --list --machine-profile copilot-azure-devops`.

The Azure baseline includes pytest, Ruff, mypy, a local pre-commit hook, Azure Pipelines
with published test results and scheduled dependency review, an Azure Repos PR template,
and Copilot project instructions and skills. After the first push, register the pipeline
and enable required build validation on the target branch. See the
[Mac and existing-folder walkthrough](../HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#adopt-a-populated-azure-repos-folder)
and the [Azure first-PR guide](../src/repo_template/azure_assets/workflow.md).

## GitHub Copilot in VS Code

Maintainers can opt a full Python/uv repository into Copilot with a flag. Choose the
creation command for a new repository, or preview and apply the update in an existing one.

```bash
repo-template new my-project --add-copilot
repo-template check . --add-copilot
repo-template update . --add-copilot
```

The manifest remembers the choice. The change adds a VS Code extension recommendation,
a guide in `docs/agents/copilot.md`, and tracked `code-review`, `diagnosing-bugs`, and
`tdd` skills with their supporting files and licenses in `.github/skills/`. Commit the
changes to share them. Teammates can open a clean clone and use their organization's
Copilot account and permitted model. Copilot reads the existing `AGENTS.md`. In VS Code,
open **Chat: Open Customizations**, check Instructions and Skills, then ask the agent to
use `code-review` on your staged changes.

MCP is a separate choice. Use your organization's approved tools directly, or preview a
repository selection with `repo-template check . --copilot-mcp microsoft-learn` and apply
it with `update`. Select `azure-devops` for Azure DevOps Services with Entra sign-in.
Select `github` for its read-only endpoint and
the machine's `GITHUB_PERSONAL_ACCESS_TOKEN`. Use `--remove-copilot-mcp NAME` to withdraw a
selection. Both Claude Code and Copilot can discover the shared root `.mcp.json`.
See the [Copilot guide](../src/repo_template/copilot_assets/copilot.md) for verification.

## What a generated repository contains

This example shows the GitHub baseline. Azure Repos uses Azure Pipelines and Copilot project files.

```text
my-service/
├── AGENTS.md              # purpose, boundaries, commands and working agreements for any agent
├── CLAUDE.md              # "@AGENTS.md": Claude reads the same guide as Codex
├── GLOSSARY.md            # domain terms only, kept by the domain-modeling skill
├── docs/adr/              # architecture decision records
├── README.md, CHANGELOG.md
├── pyproject.toml         # uv_build, pytest, Ruff, mypy --strict
├── src/my_service/        # __init__.py, py.typed
├── tests/test_smoke.py
├── .githooks/pre-commit   # secret scan, uv lock --check, ruff, mypy, pytest
├── .githooks/pre-push     # fills in the pull request's description after each push
├── .githooks/prepare-commit-msg # drafts the commit message from the staged changes
├── .githooks/commit-msg   # stops a subject that doesn't say what changed
├── scripts/pr             # opens the pull request and fills in its description at once
├── .github/               # CI, Dependabot (uv and Actions), PR and issue templates
├── .vscode/               # interpreter, pytest, Ruff on save, tasks
├── .env.example           # .env, *.pem and *.key are ignored
├── .ai/receipt-policy.json # records which skills ran
└── .repo-template.json    # ownership manifest: commit it
```

## Who owns each generated file

Every file in the project baseline has a policy that decides what `update` may do to it.

| Policy | Files | What `update` does |
| --- | --- | --- |
| **Managed** | CI workflow, Dependabot, PR template, the four Git hooks, `scripts/pr`, `.editorconfig`, `.gitattributes`, `.python-version`, `CLAUDE.md` | Upgrades the file to the current standard **only if** it is unchanged since it was generated. Edited files are left alone and reported. |
| **Seed** | `README.md`, `AGENTS.md`, `GLOSSARY.md`, `CHANGELOG.md`, `.env.example`, issue templates, `docs/adr/README.md`, package `__init__.py`, smoke test | Created whenever it is missing (also after you delete it), then the file is yours: `update` never changes one that exists. To delete one for good, add it to `project_owned`. |
| **Merged** | `pyproject.toml`, `.gitignore`, `.vscode/*.json` | Adds what is missing and never removes anything: dev dependencies and tool tables in `pyproject.toml`, a marked block in `.gitignore`, missing keys, extension recommendations and tasks in VS Code files. Project metadata and dependencies are not touched. |

Each generated repository commits a `.repo-template.json` manifest that records the template
version, the project variables, and a SHA-256 of every managed file as generated. That hash is
how `update` tells "unchanged since generation, safe to upgrade" from "you edited this, leave it".

```mermaid
flowchart TD
  A["File in the baseline"] --> B{"Exists in the repository?"}
  B -- no --> C["Create it"]
  B -- yes --> D{"Policy"}
  D -- seed --> E["Leave it: project-owned"]
  D -- merged --> F["Add missing entries only"]
  D -- managed --> G{"Matches the hash recorded<br/>when it was generated?"}
  G -- yes --> H["Upgrade to the current standard"]
  G -- no --> I["Preserve it and report it<br/>for manual review"]
```

Running `update` a second time changes nothing.

## Exit codes

| Command | `0` | `1` | `2` |
| --- | --- | --- | --- |
| `new` | created | created, but a Git or uv step failed | n/a |
| `update` | applied cleanly | an error was reported: a Git or uv step failed, or a listed skill pack isn't defined or lists a skill that isn't installed | files preserved for manual review |
| `check` | current (every path, when given several) | something would change, or an error was reported | n/a |
| `globals` | applied cleanly | an error was reported (for example an override for a missing skill, or settings that aren't valid JSON) | something was preserved: a portable setting or an MCP server entry changed or removed on this machine (reported once), a link at `~/.claude/settings.json` that repo-template didn't create, or a real folder in this repository's `.claude/skills/` mirror where a skill link belongs |
| `globals --check` | current | a link or setting would change, or something is reported for review (once: a setting changed on this machine, a link repo-template didn't create) | n/a |
| `globals --upstream` | every vendored skill and MCP pin is current | a skill changed upstream, or an MCP pin has a newer release past its cooldown | something needs review: a skill removed or moved upstream, a license text changed, a recorded commit that doesn't hold the vendored folder, or an MCP pin that was yanked, is recorded with the wrong time, or is younger than the cooldown without a `pinException` (or no longer needs one) |
| `globals --upgrade` (`130` if interrupted, after listing what it applied) | applied, or nothing to do | a skill was refused (it failed verification or the scan, or runs commands when it loads), or an error was reported | a skill was left as it is (skipped, kept though gone upstream, or with `--no-input` not named or not ready to apply unattended), or something was preserved while linking |

Every command also exits `1` with a `repo-template: error: …` line when it can't run at all: an
unknown pack, an unreadable manifest, a non-empty target for `new`, or a manifest from a newer
version. `globals --upstream` and `--upgrade` exit `3` when GitHub (or, for `--upstream`, npm or
PyPI) can't be reached or refuses a request; a repository, ref or folder that is gone (404) is
reported for that skill instead. Exit `2` otherwise means only "preserved for manual review" (and
command-line usage errors, which print the usage). When a run has both errors and preserved files, errors win and
the exit is `1`: fix what failed, rerun, then decide the preserved files.

With several paths, `check` prints one line per repository on stdout, such as
`../svc: current (0.4.1)` or `../api: 1 to create, 2 to update, 1 for review (0.3.0)` (the
version recorded in its manifest), and each error as a `repo-template: error: <path>: …` line on
stderr.

This makes the CLI easy to script, for example `repo-template check . || echo "standards drifted"`.

## Safety guarantees

- An edited file is never overwritten. It is reported for review and `update` exits with `2`.
- `update` is idempotent: a second run changes nothing.
- `check` and `globals --check` never write.
- Files are written atomically (temporary file, then rename), keeping their line endings.
- Global files are backed up before being replaced with links.
- `~/.claude` is never linked wholesale: individual skills are linked, and the portable settings
  are merged into `~/.claude/settings.json`, entry by entry, keeping changes made on the machine.
- Generated repositories ignore `.env`, `.env.*`, `*.pem`, `*.key`, `.agents/`, `.claude/`,
  `.codex/`, Playwright's session, login, trace and report folders, `.azure/` and `.foundry/`; a
  repository's `.codex/config.toml` is written only where Git ignores it. The pre-commit hook
  blocks added lines holding a private-key header, or an AWS, OpenAI, Anthropic, Hugging Face or
  Meta API key in its usual form; it doesn't look inside files Git treats as binary, or at a
  key split across lines. Its checks run without Git's repository variables, so a commit from a
  worktree can't have tests write into the repository.
- The pre-push hook never stops or slows a push. In the background, once the pushed commit
  shows in an open pull request, it has `claude -p` (read-only: the pull request's diff, checks
  and the repository's files) fill in the PR template, and saves it with `gh pr edit`. It
  writes only over a description that is empty, the untouched template, nothing but the
  branch's commit messages (`gh pr create --fill`), or its own that nobody has edited since;
  anything else is left alone. It skips the default branch, tags, deletions and machines
  without `claude` and `gh`; `PR_DESCRIPTION=0` turns it off, and `.git/pr-description.log`
  says what it did. To keep a repository without it, delete it and add `.githooks/pre-push` to
  `project_owned` (deleted alone, `update` puts it back). Do that, too, where a workflow of the
  repository's own already fills in descriptions (a `pull_request_target` job that writes one
  into a blank pull request, say): each writes only over a description nobody wrote, so
  whichever finishes first wins and the other's work is lost.
- The prepare-commit-msg hook never stops a commit. When `git commit` is about to open an
  editor on an empty message, it has `claude -p` (no tools: it is given the staged diff, the
  list of files and the last ten subjects) draft a subject and body above Git's comment
  lines; you edit it, or delete it to stop the commit. A message given with `-m` or `-F`, a
  merge, a squash, an amend, a commit template and a commit made without an editor are left
  alone. Without `claude`, on a failure or after `COMMIT_MESSAGE_WAIT` seconds (default 60)
  the editor opens as it always did. `COMMIT_MESSAGE=0` turns it off, `COMMIT_MESSAGE_MODEL`
  names the model, and the diff is cut off after `COMMIT_MESSAGE_DIFF_BYTES` (default
  200000). It sends the staged diff to Claude: turn it off where that isn't wanted.
- The commit-msg hook stops a commit whose subject is a single word, or made only of words
  such as "update", "changes", "fix" and "wip"; the message stays in `.git/COMMIT_EDITMSG`.
  Merges, reverts and `fixup!`, `squash!` and `amend!` commits pass, and so does a subject
  in a script other than Latin. `COMMIT_MESSAGE_CHECK=0` or `git commit --no-verify` skips it.
- `scripts/pr` is the one script that pushes, and only when you run it: it pushes the
  current branch, opens its pull request with `gh pr create --fill` unless one is open
  (its arguments go to that command, to open a draft, say), then runs the pre-push hook's fill in
  the foreground and prints the pull request's address. Use it when the pull request is
  opened more than `PR_DESCRIPTION_WAIT` seconds after the push, which the hook gives up on.
- The CLI never creates GitHub repositories, pushes commits, or copies secrets.

## Current limitations

- New full-baseline repositories include the workflow guide, but tracker, triage and domain
  configuration still depends on project choices. Run `setup-matt-pocock-skills` when those
  conventions are needed and missing; ordinary local work is available immediately.
- Python/uv is the only full project profile; any other repository can take packs only
  (`update --packs-only`).

[Back to the documentation overview](../README.md)
