import subprocess

import pytest

from confess import analyze, main, read_history


def git(path, *args, env=None):
    subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True, env=env)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "t@t.io")
    git(tmp_path, "config", "user.name", "Tester")
    import os
    dates = [
        ("fix", "2024-03-02T03:15:00"),      # Saturday, 3am
        ("fix", "2024-03-08T17:30:00"),      # Friday 5:30pm
        ("fix", "2024-03-09T10:00:00"),
        ("Add login page", "2024-03-11T11:00:00"),
        ("Revert \"Add login page\"", "2024-03-11T12:00:00"),
        ("ugh why is this broken", "2024-03-12T13:00:00"),
    ]
    for i, (msg, date) in enumerate(dates):
        (tmp_path / "f.txt").write_text(str(i))
        git(tmp_path, "add", ".")
        env = {**os.environ, "GIT_AUTHOR_DATE": date + "+00:00", "GIT_COMMITTER_DATE": date + "+00:00"}
        git(tmp_path, "commit", "-q", "-m", msg, env=env)
    return tmp_path


def test_reads_history(repo):
    assert len(read_history(str(repo))) == 6


def test_analysis(repo):
    s = analyze(read_history(str(repo)))
    assert s["total"] == 6
    assert s["lazy"] == 3
    assert s["top_message"] == ("fix", 3)
    assert s["late"] == 1
    assert s["friday_pm"] == 1
    assert s["reverts"] == 1
    assert len(s["desperate"]) == 1


def test_cli_output(repo, capsys):
    assert main([str(repo)]) == 0
    out = capsys.readouterr().out
    assert "COMMIT CONFESSIONAL" in out and "Future-you" in out


def test_nice_mode(repo, capsys):
    main([str(repo), "--nice"])
    assert "Touch grass" not in capsys.readouterr().out


def test_empty_history():
    assert analyze([])["total"] == 0
