"""Copy-drift tracker (snapshot.copies, 29 Nov 2026)."""
import datetime as dt

import yaml

from snapshot import copies


def _repo(tmp_path, name):
    d = tmp_path / name
    d.mkdir()
    return d


def test_fingerprint_matches_git(tmp_path):
    f = tmp_path / "x.md"
    f.write_text("hello\n")
    # `git hash-object` of "hello\n"
    assert copies.blob_hash(f) == "ce013625030ba8dba906f756967f9e9ca394464a"


def test_check_and_mark(tmp_path, capsys):
    pub, priv = _repo(tmp_path, "pub"), _repo(tmp_path, "priv")
    (pub / "docs").mkdir()
    (pub / "docs" / "A.md").write_text("one\n")
    (priv / "START.md").write_text("private\n")
    man = tmp_path / "copies.yaml"
    man.write_text(yaml.safe_dump({"copies": [
        {"source": "docs/A.md", "copy": "project claude/a.md", "keeper": "primary chat"},
        {"source": "private:START.md", "copy": "project claude/start.md", "keeper": "primary chat"},
        {"source": "docs/GONE.md", "copy": "artifact X", "keeper": "primary chat"},
    ]}))
    assert copies.check(man, pub, priv) == 1
    out = capsys.readouterr().out
    assert "NEVER MARKED" in out and "SOURCE MISSING" in out

    assert copies.mark(man, pub, priv, "docs/A.md", None, dt.date(2026, 11, 29)) == 0
    assert copies.mark(man, pub, priv, "private:START.md", None) == 0
    data = yaml.safe_load(man.read_text())
    data["copies"] = data["copies"][:2]
    man.write_text(yaml.safe_dump(data))
    assert copies.check(man, pub, priv) == 0

    (pub / "docs" / "A.md").write_text("two\n")
    assert copies.check(man, pub, priv) == 1
    assert "STALE" in capsys.readouterr().out


def test_mark_unknown_source(tmp_path):
    pub, priv = _repo(tmp_path, "pub"), _repo(tmp_path, "priv")
    man = tmp_path / "copies.yaml"
    man.write_text(yaml.safe_dump({"copies": []}))
    assert copies.mark(man, pub, priv, "docs/NOPE.md", None) == 2


def test_table_written_and_checked(tmp_path):
    import importlib
    c = importlib.import_module("snapshot.copies")
    pub, priv = tmp_path / "pub", tmp_path / "priv"
    (pub / "docs").mkdir(parents=True)
    (pub / "docs" / "A.md").write_text("a\n")
    d = priv / "exploratory/docs/artifacts"
    d.mkdir(parents=True)
    m = d / "copies.yaml"
    m.write_text("copies:\n- source: docs/A.md\n  copy: artifact A\n  url: https://example.org/a\n  keeper: primary chat\n")
    (d / "README.md").write_text(f"# T\n\n{c.START}\n{c.END}\n\nrest\n")
    assert c.check(m, pub, priv) == 1  # never marked, and the list is out of date
    assert c.table(m) == 0
    assert "[artifact A](https://example.org/a)" in (d / "README.md").read_text()
    assert c.mark(m, pub, priv, "docs/A.md", None) == 0
    assert c.check(m, pub, priv) == 0  # mark refreshed the list too
    assert "rest" in (d / "README.md").read_text()
