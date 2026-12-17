"""The commit-message hooks: `prepare-commit-msg` drafts a message from the staged changes
with a stand-in for `claude`, and `commit-msg` stops a subject that doesn't say what changed.
Commits run through Git itself, with a stand-in editor that keeps what it was shown."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest

from repo_template.scaffold import new_project

CLAUDE = r"""#!/bin/sh
state=__STATE__
printf '%s\n' "$@" >"$state/claude-args"
cat >"$state/prompt"
if [ -f "$state/claude-sleeps" ]; then sleep "$(cat "$state/claude-sleeps")"; fi
if [ -f "$state/claude-fails" ]; then echo "boom" >&2; exit 1; fi
cat "$state/reply"
"""

# What the user saw when the editor opened; saved unchanged unless `state/typed` replaces it
EDITOR = r"""#!/bin/sh
state=__STATE__
cp "$1" "$state/shown"
if [ -f "$state/typed" ]; then cp "$state/typed" "$1"; fi
"""

REPLY = "Greet the reader by name\n\nThe greeting was the same for everyone.\n"
GIT_COMMENT = "# Please enter the commit message for your changes."


@dataclass
class Repo:
    root: Path
    state: Path
    env: dict[str, str]

    def git(self, *args: str, **env: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", "-C", str(self.root), *args],
            capture_output=True, text=True, env={**self.env, **env}, timeout=60,
        )  # fmt: skip

    def set(self, **files: str) -> None:
        for name, text in files.items():
            (self.state / name.replace("_", "-")).write_text(text)

    def read(self, name: str) -> str | None:
        path = self.state / name
        return path.read_text() if path.is_file() else None

    def subject(self) -> str:
        return self.git("log", "-1", "--format=%s").stdout.strip()

    def message(self) -> str:
        return self.git("log", "-1", "--format=%B").stdout.strip()

    def check(self, message: str, **env: str) -> subprocess.CompletedProcess[str]:
        """The commit-msg hook alone, on a message as Git would hand it over."""
        path = self.state / "message"
        path.write_text(message)
        return subprocess.run(
            ["sh", ".githooks/commit-msg", str(path)],
            cwd=self.root, capture_output=True, text=True, env={**self.env, **env},
        )  # fmt: skip


@pytest.fixture
def repo(tmp_path: Path) -> Repo:
    """A generated repository with one commit, its hooks active, and a staged change. The
    pre-commit hook, which runs the project's checks, is not what these tests are about."""
    root = tmp_path / "repo"
    new_project(root, name="repo", description="R.", python_version="3.12")
    state = tmp_path / "state"
    stubs = tmp_path / "bin"
    state.mkdir()
    stubs.mkdir()
    for name, script in (("claude", CLAUDE), ("editor", EDITOR)):
        (stubs / name).write_text(script.replace("__STATE__", str(state)))
        (stubs / name).chmod(0o755)
    git_dir = Path(shutil.which("git") or "/usr/bin/git").parent
    env = {
        **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
        "HOME": str(tmp_path / "home"),
        "PATH": f"{stubs}:{git_dir}:/usr/bin:/bin",  # no real claude
        "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@e",
        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@e",
        "GIT_EDITOR": str(stubs / "editor"),
    }  # fmt: skip
    (tmp_path / "home").mkdir()
    made = Repo(root, state, env)
    (root / ".githooks/pre-commit").write_text("#!/bin/sh\nexit 0\n")
    for args in (
        ("init", "-q", "-b", "main"),
        ("add", "-A"),
        ("commit", "-qm", "Start the project"),
        ("config", "core.hooksPath", ".githooks"),
    ):
        done = made.git(*args)
        assert done.returncode == 0, (args, done.stderr)
    (root / "greeting.txt").write_text("Hello, reader.\n")
    assert made.git("add", "greeting.txt").returncode == 0
    made.set(reply=REPLY)
    return made


def test_a_commit_without_a_message_opens_the_editor_on_a_draft_of_the_staged_changes(
    repo: Repo,
) -> None:
    done = repo.git("commit")

    assert done.returncode == 0, done.stderr
    assert "Drafting the commit message" in done.stderr
    shown = repo.read("shown") or ""
    assert shown.startswith(REPLY)
    assert GIT_COMMENT in shown  # Git's own notes stay below the draft
    assert repo.message() == REPLY.strip()
    prompt = repo.read("prompt") or ""
    assert "+Hello, reader." in prompt
    assert "greeting.txt" in prompt
    assert "- Start the project" in prompt
    args = (repo.read("claude-args") or "").splitlines()
    assert args[args.index("--tools") + 1] == ""  # it can read and run nothing
    assert "--model" not in args


def test_the_draft_is_yours_to_rewrite_and_deleting_it_stops_the_commit(repo: Repo) -> None:
    repo.set(typed="Welcome the reader\n")
    assert repo.git("commit").returncode == 0
    assert repo.message() == "Welcome the reader"

    (repo.root / "greeting.txt").write_text("Hello again.\n")
    repo.set(typed="\n")
    done = repo.git("commit", "-a")

    assert done.returncode != 0
    assert "empty commit message" in done.stderr.lower()
    assert repo.subject() == "Welcome the reader"


def test_a_code_fence_and_blank_lines_around_the_reply_are_dropped(repo: Repo) -> None:
    repo.set(reply="\n```\nGreet the reader by name   \n```\n\n")

    assert repo.git("commit").returncode == 0

    assert (repo.read("shown") or "").startswith("Greet the reader by name\n")
    assert repo.message() == "Greet the reader by name"


def test_commit_dash_a_drafts_from_what_that_commit_will_hold(repo: Repo) -> None:
    assert repo.git("commit", "-qm", "Add the greeting").returncode == 0
    (repo.root / "greeting.txt").write_text("Hello, Ada.\n")

    assert repo.git("commit", "-a").returncode == 0

    assert "+Hello, Ada." in (repo.read("prompt") or "")


def test_a_long_diff_is_cut_off_and_a_model_can_be_named(repo: Repo) -> None:
    (repo.root / "long.txt").write_text("line of text\n" * 500)
    assert repo.git("add", "long.txt").returncode == 0

    done = repo.git("commit", COMMIT_MESSAGE_DIFF_BYTES="400", COMMIT_MESSAGE_MODEL="small")

    assert done.returncode == 0, done.stderr
    prompt = repo.read("prompt") or ""
    assert "cut off after 400 bytes" in prompt
    assert "long.txt" in prompt  # the list of files is whole
    assert prompt.count("+line of text") < 40
    args = (repo.read("claude-args") or "").splitlines()
    assert args[args.index("--model") + 1] == "small"


@pytest.mark.parametrize(
    "args",
    [
        ("commit", "-m", "Add the greeting"),
        ("commit", "--amend"),
        ("commit", "--amend", "--no-edit"),
    ],
    ids=["a message given with -m", "an amend", "an amend without an editor"],
)
def test_a_commit_that_already_has_its_message_is_not_drafted(
    repo: Repo, args: tuple[str, ...]
) -> None:
    done = repo.git(*args)

    assert done.returncode == 0, done.stderr
    assert repo.read("prompt") is None
    assert "Drafting" not in done.stderr


def test_a_merge_keeps_its_own_message(repo: Repo) -> None:
    assert repo.git("commit", "-qm", "Add the greeting").returncode == 0
    assert repo.git("switch", "-q", "-c", "side", "HEAD~1").returncode == 0
    (repo.root / "side.txt").write_text("side\n")
    assert repo.git("add", "side.txt").returncode == 0
    assert repo.git("commit", "-qm", "Add the side note").returncode == 0

    done = repo.git("merge", "main")

    assert done.returncode == 0, done.stderr
    assert repo.read("prompt") is None
    assert repo.subject().startswith("Merge branch 'main'")


@pytest.mark.parametrize(
    "setup",
    [
        {"env": {"COMMIT_MESSAGE": "0"}},
        {"no_claude": True},
        {"state": {"claude_fails": ""}},
        {"state": {"reply": "\n\n"}},
        {"state": {"claude_sleeps": "20"}, "env": {"COMMIT_MESSAGE_WAIT": "1"}},
    ],
    ids=["turned off", "no claude", "claude fails", "claude writes nothing", "claude is slow"],
)
def test_without_a_draft_the_commit_goes_on_as_git_alone_would_have_it(
    repo: Repo, setup: dict[str, dict[str, str] | bool]
) -> None:
    if setup.get("no_claude"):
        (Path(repo.env["PATH"].split(":")[0]) / "claude").unlink()
    state = setup.get("state", {})
    assert isinstance(state, dict)
    repo.set(typed="Welcome the reader\n", **state)
    env = setup.get("env", {})
    assert isinstance(env, dict)

    done = repo.git("commit", **env)

    assert done.returncode == 0, done.stderr
    assert (repo.read("shown") or "").lstrip("\n").startswith(GIT_COMMENT)
    assert repo.message() == "Welcome the reader"


def test_an_empty_commit_has_nothing_to_draft_from(repo: Repo) -> None:
    assert repo.git("commit", "-qm", "Add the greeting").returncode == 0
    repo.set(typed="Mark the release\n")

    done = repo.git("commit", "--allow-empty")

    assert done.returncode == 0, done.stderr
    assert repo.read("prompt") is None


@pytest.mark.parametrize(
    "subject",
    [
        "update",
        "big changes",
        "WIP",
        "Minor fixes.",
        "more updates and fixes",
        "Fix the bug",
        "refactor",
        "...",
    ],
)
def test_a_subject_that_does_not_say_what_changed_stops_the_commit(
    repo: Repo, subject: str
) -> None:
    done = repo.git("commit", "-m", subject)

    assert done.returncode == 1
    assert f'"{subject}"' in done.stderr
    assert "COMMIT_MESSAGE_CHECK=0" in done.stderr
    assert repo.subject() == "Start the project"


@pytest.mark.parametrize(
    "subject",
    [
        "Greet the reader by name",
        "Fix typo in the greeting",
        "Add CI",
        "Bump uv",
        "fix: retry uploads that time out",
        "Update the lockfile",
        "挨拶を名前で呼ぶようにする",
        "Merge branch 'main' into feature",
        'Revert "Greet the reader by name"',
        "fixup! Greet the reader by name",
    ],
)
def test_a_subject_that_says_what_changed_passes(repo: Repo, subject: str) -> None:
    done = repo.check(subject + "\n")

    assert done.returncode == 0, done.stderr
    assert done.stderr == ""


def test_the_subject_is_the_first_line_git_keeps(repo: Repo) -> None:
    comments = "\n# update\n#\n# Changes to be committed:\n"
    assert repo.check(f"{comments}Greet the reader by name\n\nfix\n").returncode == 0
    assert repo.check(f"{comments}update\n\nGreet the reader by name\n").returncode == 1
    # `git commit -v` puts the diff below a scissors line; a message of comments alone is
    # empty, which Git stops itself
    scissors = "# ------------------------ >8 ------------------------\n"
    assert repo.check(f"# only comments\n{scissors}update\n").returncode == 0


def test_the_check_can_be_skipped_for_one_commit(repo: Repo) -> None:
    assert repo.check("wip\n", COMMIT_MESSAGE_CHECK="0").returncode == 0
    assert repo.git("commit", "-m", "wip", COMMIT_MESSAGE_CHECK="0").returncode == 0
    (repo.root / "greeting.txt").write_text("Hello again.\n")
    assert repo.git("commit", "-anm", "wip").returncode == 0  # --no-verify


def test_a_vague_draft_is_stopped_like_any_other_message(repo: Repo) -> None:
    repo.set(reply="Update files\n")

    done = repo.git("commit")

    assert done.returncode == 1
    assert "only says that something changed" in done.stderr


@pytest.mark.parametrize("name", ["prepare-commit-msg", "commit-msg"])
def test_the_hooks_are_executable_and_shellcheck_finds_nothing(repo: Repo, name: str) -> None:
    hook = repo.root / ".githooks" / name
    assert hook.stat().st_mode & 0o111
    shellcheck = shutil.which("shellcheck")  # the shellcheck-py dev dependency
    assert shellcheck, "uv sync --dev installs shellcheck"
    done = subprocess.run([shellcheck, "-s", "sh", str(hook)], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout
