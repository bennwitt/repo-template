For a Copilot-only machine using Azure Repos, follow the [Copilot setup steps](HOW_TO_UPDATE_MACHINE_AND_ITS_REPOS.md#copilot-only-machines-with-azure-devops). The checklist below covers Claude/Codex with GitHub.

# 0. Is this machine's standards checkout current with GitHub? (read-only)
  bash ~/aiDevStandards/setup-machine.sh --check
  repo-template --version          # should show (/home/benn/aiDevStandards)

# 1. Go to the repo
  cd /ai/Moore/<repo>

# 2. Is the repo in sync with the standards?
  repo-template check .            # "Standards are current." means nothing to do
  repo-template update .           # otherwise, apply it (it asks about each file that differs)

# 3. Packs: [x] marks the ones this repo has selected
  repo-template globals --list packs --repo .
  repo-template check  . --pack NAME           # preview adding one (repeatable: --pack a --pack b)
  repo-template update . --pack NAME           # add it
  repo-template update . --remove-pack NAME    # remove it

# 4. Skills: [x] marks selected ones; "via selected pack: X" means a pack supplies it
  repo-template globals --list skills --repo .
  repo-template check  . --skill NAME          # preview
  repo-template update . --skill NAME          # add one skill without its whole pack
  repo-template update . --remove-skill NAME   # remove an individually selected skill

  - Names: use them without the prefix the list shows. For pack:cli, type --pack cli.
  - Removing a pack's skill: --remove-skill can't drop a skill that a selected pack supplies. You
    have to remove the pack, and you can then add back the skills you still want with --skill.
  - Shortcut: repo-template update . --select covers steps 3 and 4 in one interactive run. You tick
    packs and skills, it shows what would change, and nothing is written until you confirm.
  - Repo setup is remembered: if the repo was set up with --personal or --packs-only, check and
    update remember that, so you don't pass the flag again.

