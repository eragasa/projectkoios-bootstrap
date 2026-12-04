from __future__ import annotations

from pathlib import Path

from projectkoios.bootstrap.coordinators.herdr import HerdrCoordinator

from .herdr_support import coordinator_repository_root, herdr_environment


def _coordinator(tmp_path: Path) -> HerdrCoordinator:
    root = coordinator_repository_root(tmp_path)
    return HerdrCoordinator.from_environment(
        root,
        environ=herdr_environment(),
        find_executable=lambda _command: "/test/bin/pi",
    )


def test__required_coordination_boundaries__remain_explicit(
    tmp_path: Path,
) -> None:
    prompt = " ".join(_coordinator(tmp_path).startup_prompt().split())
    required_evidence = {
        "tracked policy": ("AGENTS.md", "maps/repositories.md"),
        "Herdr preflight": (
            "./scripts/inspect-herdr-session",
            "reviewed 0.9.5 Herdr baseline",
        ),
        "independent session evidence": (
            "pi-intercom connectivity independently",
            "`list-cwd`",
            "explicit authorized repository root",
        ),
        "task-context preflight": (
            "./scripts/task-context",
            "owner's linked worktrees",
            "exact task-context pointer",
        ),
        "safe Herdr detach": (
            "configured detach binding",
            "never close a pane, tab, workspace, or server",
            "exact attach command",
        ),
        "owner routing": (
            "Route product changes to their owner",
            "one writer per active repository",
        ),
        "exact intercom target": (
            "./scripts/open-repository-session",
            "Never use intercom automatic pane spawning",
            "`<repository>:<task>` target",
            "explicit repository cwd",
        ),
        "operator authority": (
            "Obtain operator authority",
            "opening panes",
            "delegating",
            "modifying files",
            "creating issues",
        ),
        "completion evidence": (
            "Verify repository state before reporting completion",
        ),
    }

    for label, evidence in required_evidence.items():
        missing = [phrase for phrase in evidence if phrase not in prompt]
        assert not missing, f"{label} missing from startup prompt: {missing}"


def test__word_count__stays_below_material_reduction_limit(
    tmp_path: Path,
) -> None:
    legacy_word_count = 444
    prompt = _coordinator(tmp_path).startup_prompt()

    assert len(prompt.split()) <= int(legacy_word_count * 0.6)
