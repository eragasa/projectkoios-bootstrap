from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from projectkoios.bootstrap.integrations.git.client import (
    GitClient,
    GitCommandError,
)


class TestGitClient(unittest.TestCase):
    def test__init__nonpositive_timeout__rejects(self) -> None:
        with self.assertRaisesRegex(
            GitCommandError,
            "Git command timeout must be positive",
        ):
            GitClient(
                disable_optional_locks=True,
                preserve_global_config=False,
                timeout_seconds=0,
            )

    def test__environment__inspection__removes_redirects_and_locks(
        self,
    ) -> None:
        client = GitClient(
            disable_optional_locks=True,
            preserve_global_config=False,
        )

        environment = client.environment(
            {
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": "core.fsmonitor",
                "GIT_CONFIG_VALUE_0": "true",
                "GIT_DIR": "/redirected",
                "GIT_EDITOR": "/untrusted/editor",
                "GIT_EXTERNAL_DIFF": "/untrusted/diff",
                "GIT_GLOB_PATHSPECS": "1",
                "GIT_OPTIONAL_LOCKS": "1",
                "GIT_PAGER": "/untrusted/pager",
                "GIT_TEMPLATE_DIR": "/untrusted/template",
                "GIT_TRACE": "1",
                "GIT_TRACE2_EVENT": "/tmp/trace.json",
                "PAGER": "/untrusted/pager",
                "PATH": "/test/bin",
            }
        )

        self.assertNotIn("GIT_CONFIG_COUNT", environment)
        self.assertNotIn("GIT_CONFIG_KEY_0", environment)
        self.assertNotIn("GIT_CONFIG_VALUE_0", environment)
        self.assertNotIn("GIT_DIR", environment)
        self.assertNotIn("GIT_EDITOR", environment)
        self.assertNotIn("GIT_EXTERNAL_DIFF", environment)
        self.assertNotIn("GIT_TEMPLATE_DIR", environment)
        self.assertNotIn("GIT_TRACE", environment)
        self.assertNotIn("GIT_TRACE2_EVENT", environment)
        self.assertEqual(environment["GIT_CONFIG_GLOBAL"], os.devnull)
        self.assertEqual(environment["GIT_CONFIG_NOSYSTEM"], "1")
        self.assertEqual(environment["GIT_LITERAL_PATHSPECS"], "1")
        self.assertEqual(environment["GIT_NO_LAZY_FETCH"], "1")
        self.assertEqual(environment["GIT_OPTIONAL_LOCKS"], "0")
        self.assertEqual(environment["GIT_PAGER"], "cat")
        self.assertEqual(environment["PAGER"], "cat")
        self.assertEqual(environment["PATH"], "/test/bin")

    def test__run__input_bytes__uses_noninteractive_stdin(self) -> None:
        client = GitClient(
            disable_optional_locks=True,
            preserve_global_config=False,
        )

        result = client.run(
            None,
            "hash-object",
            "--stdin",
            input_bytes=b"preservation evidence\n",
        )

        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(result.stdout.strip()), 40)

    def test__run__bounded_capture__terminates_oversized_stdout(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            binary_directory = Path(temporary_directory)
            executable = binary_directory / "git"
            executable.write_text(
                "\n".join(
                    [
                        f"#!{sys.executable}",
                        "import sys, time",
                        "sys.stdout.buffer.write(b'x' * (128 * 1024))",
                        "sys.stdout.buffer.flush()",
                        "time.sleep(10)",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            executable.chmod(0o755)
            client = GitClient(
                disable_optional_locks=True,
                preserve_global_config=False,
                timeout_seconds=5,
            )

            with self.assertRaises(GitCommandError) as captured:
                client.run(
                    None,
                    "status",
                    environment={"PATH": str(binary_directory)},
                    max_stdout_bytes=1_024,
                    max_stderr_bytes=1_024,
                )

            self.assertIsNotNone(captured.exception.__cause__)
            self.assertIn("stdout exceeded", str(captured.exception.__cause__))

    def test__run__bounded_capture__terminates_descendant_process_group(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            binary_directory = root / "bin"
            binary_directory.mkdir()
            ready = root / "child-ready"
            stopped = root / "child-stopped"
            executable = binary_directory / "git"
            child = "\n".join(
                [
                    "import os, signal, sys, time",
                    "from pathlib import Path",
                    "stopped = Path(os.environ['TEST_CHILD_STOPPED'])",
                    "def stop(*_):",
                    "    stopped.write_text('stopped')",
                    "    sys.exit(0)",
                    "signal.signal(signal.SIGTERM, stop)",
                    "Path(os.environ['TEST_CHILD_READY']).write_text(str(os.getpid()))",
                    "while True: time.sleep(1)",
                ]
            )
            executable.write_text(
                "\n".join(
                    [
                        f"#!{sys.executable}",
                        "import os, subprocess, sys, time",
                        "from pathlib import Path",
                        f"child = {child!r}",
                        (
                            "subprocess.Popen([sys.executable, '-c', child], "
                            "stdout=sys.stdout, stderr=sys.stderr, "
                            "env=os.environ)"
                        ),
                        "ready = Path(os.environ['TEST_CHILD_READY'])",
                        "deadline = time.monotonic() + 2",
                        (
                            "while not ready.exists() and "
                            "time.monotonic() < deadline:"
                        ),
                        "    time.sleep(0.01)",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            executable.chmod(0o755)
            client = GitClient(
                disable_optional_locks=True,
                preserve_global_config=False,
                timeout_seconds=5,
            )

            with self.assertRaises(GitCommandError) as captured:
                client.run(
                    None,
                    "status",
                    environment={
                        "PATH": str(binary_directory),
                        "TEST_CHILD_READY": str(ready),
                        "TEST_CHILD_STOPPED": str(stopped),
                    },
                    max_stdout_bytes=1_024,
                    max_stderr_bytes=1_024,
                )

            self.assertIsNotNone(captured.exception.__cause__)
            self.assertIn(
                "descendants outlived", str(captured.exception.__cause__)
            )
            self.assertTrue(ready.is_file())
            self.assertTrue(stopped.is_file())

    def test__run__promisor_repository__disables_lazy_fetch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            repository = root / "repository"
            binary_directory = root / "bin"
            marker = root / "remote-helper-ran"
            repository.mkdir()
            binary_directory.mkdir()
            subprocess.run(
                ("git", "-C", str(repository), "init", "--quiet"),
                check=True,
                timeout=10,
            )
            for key, value in (
                ("extensions.partialClone", "origin"),
                ("remote.origin.promisor", "true"),
                ("remote.origin.url", "attempt::target"),
            ):
                subprocess.run(
                    (
                        "git",
                        "-C",
                        str(repository),
                        "config",
                        key,
                        value,
                    ),
                    check=True,
                    timeout=10,
                )
            helper = binary_directory / "git-remote-attempt"
            helper.write_text(
                f"#!/bin/sh\nprintf attempted > {str(marker)!r}\nexit 1\n",
                encoding="utf-8",
            )
            helper.chmod(0o755)
            environment = os.environ.copy()
            environment["PATH"] = (
                f"{binary_directory}{os.pathsep}{environment['PATH']}"
            )
            missing_oid = "f" * 40

            subprocess.run(
                (
                    "git",
                    "-C",
                    str(repository),
                    "cat-file",
                    "-e",
                    missing_oid,
                ),
                env={**environment, "GIT_NO_LAZY_FETCH": "0"},
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertTrue(marker.is_file())
            marker.unlink()

            client = GitClient(
                disable_optional_locks=True,
                preserve_global_config=False,
            )
            result = client.run(
                repository,
                "cat-file",
                "-e",
                missing_oid,
                allowed=(1, 128),
                environment=environment,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(marker.exists())

    def test__environment__mutation__preserves_credentials_and_unlocks(
        self,
    ) -> None:
        client = GitClient(
            disable_optional_locks=False,
            preserve_global_config=True,
        )

        environment = client.environment(
            {
                "GIT_CONFIG_GLOBAL": "/credentials/config",
                "GIT_OPTIONAL_LOCKS": "0",
                "PATH": "/test/bin",
            }
        )

        self.assertEqual(
            environment["GIT_CONFIG_GLOBAL"],
            "/credentials/config",
        )
        self.assertNotIn("GIT_CONFIG_NOSYSTEM", environment)
        self.assertEqual(environment["GIT_NO_LAZY_FETCH"], "1")
        self.assertNotIn("GIT_OPTIONAL_LOCKS", environment)


if __name__ == "__main__":
    unittest.main()
