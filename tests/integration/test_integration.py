"""Integration harness: every playbook applies once, then a check-mode run changes nothing.

Playbooks live directly under ``targets/``. Each runs against the inventory in
``hosts`` (or the path in ``PROXMOX_INVENTORY`` when a runner provides its own),
first for real, then with ``--check``; the check-mode run must report zero
changed tasks. An empty suite fails: the integration gate never passes on
nothing.
"""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
INVENTORY = Path(os.environ.get("PROXMOX_INVENTORY", HERE / "hosts"))
PLAYBOOKS = sorted((HERE / "targets").glob("*.y*ml"))


def run_playbook(playbook: Path, *options: str) -> str:
    """Run a playbook against the inventory and return its standard output."""
    # The recap is parsed below, so the default callback wins over any
    # stdout_callback set in the runner's ansible.cfg or environment.
    env = {**os.environ, "ANSIBLE_STDOUT_CALLBACK": "default"}
    command = ["ansible-playbook", "-i", str(INVENTORY), str(playbook), *options]
    result = subprocess.run(command, check=False, capture_output=True, text=True, env=env)
    if result.returncode != 0:
        pytest.fail(
            f"`{' '.join(command)}` exited {result.returncode}:\n{result.stdout}{result.stderr}"
        )
    return result.stdout


def changed_tasks(output: str) -> int:
    """Count the changed tasks summed over hosts in the PLAY RECAP block."""
    assert "PLAY RECAP" in output, f"ansible-playbook printed no PLAY RECAP:\n{output}"
    # Only the recap writes ``changed=N``; task lines print ``changed: [host]``.
    return sum(int(count) for count in re.findall(r"changed=(\d+)", output))


def test_suite_has_playbooks() -> None:
    assert PLAYBOOKS, f"no integration playbooks under {HERE / 'targets'}"


@pytest.mark.parametrize("playbook", PLAYBOOKS, ids=lambda playbook: playbook.name)
def test_playbook_is_idempotent(playbook: Path) -> None:
    run_playbook(playbook)
    checked = run_playbook(playbook, "--check")
    assert changed_tasks(checked) == 0, f"the check-mode run changed tasks:\n{checked}"
