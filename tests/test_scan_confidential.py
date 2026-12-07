import subprocess
import sys
from pathlib import Path

from scan_confidential import find_hits

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "scan_confidential.py"


def test_case_insensitive_whole_word(tmp_path):
    f = tmp_path / "a.md"; f.write_text("We used Acmeproj here.\nacmeprojectile is fine\n")
    assert find_hits([f], ["acmeproj"]) == [(f, 1, "acmeproj")]


def test_multiword_name_matches_full_name_only(tmp_path):
    f = tmp_path / "a.md"; f.write_text("Jane helped.\nThanks Jane Placeholder.\n")
    assert [h[1] for h in find_hits([f], ["Jane Placeholder"])] == [2]


def test_hyphenated_term(tmp_path):
    f = tmp_path / "a.md"; f.write_text("repo acme-access and acme access\n")
    assert len(find_hits([f], ["acme-access"])) == 1


def test_clean_file_has_no_hits(tmp_path):
    f = tmp_path / "a.md"; f.write_text("Automated onboarding with Google Workspace.\n")
    assert find_hits([f], ["acmeproj", "acme-portal"]) == []


def test_missing_denylist_exits_2(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPT), "--denylist", str(tmp_path / "nope.txt")],
                       capture_output=True, text=True)
    assert r.returncode == 2
    assert "denylist" in r.stderr.lower()


def test_cli_exit_1_on_hit(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "a.md").write_text("uses Acmeproj\n")
    dl = tmp_path / "dl.txt"; dl.write_text("acmeproj\n")
    r = subprocess.run([sys.executable, str(SCRIPT), "--denylist", str(dl), "--root", str(tmp_path)],
                       capture_output=True, text=True)
    assert r.returncode == 1
    assert "a.md:1: acmeproj" in r.stdout


def test_multiword_matches_any_whitespace(tmp_path):
    f = tmp_path / "a.md"; f.write_text("Thanks Jane  \tPlaceholder.\n")
    assert len(find_hits([f], ["Jane Placeholder"])) == 1


def _run(root, dl):
    return subprocess.run([sys.executable, str(SCRIPT), "--denylist", str(dl), "--root", str(root)],
                          capture_output=True, text=True)


def test_cli_hits_in_mkdocs_yml_and_github(tmp_path):
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / ".github" / "workflows" / "d.yml").write_text("name: acmeproj\n")
    (tmp_path / "mkdocs.yml").write_text("site_name: acme-portal\n")
    dl = tmp_path / "dl.txt"; dl.write_text("acmeproj\nacme-portal\n")
    r = _run(tmp_path, dl)
    assert r.returncode == 1
    assert "mkdocs.yml:1: acme-portal" in r.stdout
    assert "d.yml:1: acmeproj" in r.stdout


def test_cli_clean_tree_exits_0(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "a.md").write_text("clean\n")
    dl = tmp_path / "dl.txt"; dl.write_text("acmeproj\n")
    assert _run(tmp_path, dl).returncode == 0


def test_cli_empty_denylist_exits_2(tmp_path):
    dl = tmp_path / "dl.txt"; dl.write_text("\n")
    assert _run(tmp_path, dl).returncode == 2


def test_cli_scans_scripts_and_tests_and_requirements(tmp_path):
    for d in ("scripts", "tests"):
        (tmp_path / d).mkdir()
        (tmp_path / d / "x.py").write_text("NAME = 'acmeproj'\n")
    (tmp_path / "requirements.txt").write_text("acmeproj\n")
    dl = tmp_path / "dl.txt"; dl.write_text("acmeproj\n")
    r = _run(tmp_path, dl)
    assert r.returncode == 1
    assert "scripts/x.py:1: acmeproj" in r.stdout
    assert "tests/x.py:1: acmeproj" in r.stdout
    assert "requirements.txt:1: acmeproj" in r.stdout


def test_split_names():
    from build_denylist import split_names
    assert split_names("Ann Lee and Bob Ray") == {"Ann Lee", "Bob Ray"}
    assert split_names("Ann Lee, Jane Placeholder", ["jane placeholder"]) == {"Ann Lee"}
    assert split_names("devops") == set()
    assert split_names("Solo and Cara Dee") == {"Cara Dee"}
    assert split_names("CORP\\bob smith") == set()


def test_build_denylist_from_temp_seeds(tmp_path):
    from build_denylist import main
    ids = tmp_path / "ids.txt"; ids.write_text("# c\nacme-proj-123\n")
    seeds = tmp_path / "seeds.txt"
    seeds.write_text(f"[workspace]\n{tmp_path}\n[repos]\nacmeproj\n[domains]\ncorp.example\n"
                     f"[exclude_authors]\njane placeholder\n[project_id_files]\n{ids}\n")
    out = tmp_path / "out.txt"
    assert main(["--seeds", str(seeds), "--out", str(out)]) == 0
    assert set(out.read_text().split()) == {"acmeproj", "corp.example", "acme-proj-123"}


def test_build_denylist_missing_seeds_exits_2(tmp_path):
    script = Path(__file__).resolve().parent.parent / "scripts" / "build_denylist.py"
    r = subprocess.run([sys.executable, str(script), "--seeds", str(tmp_path / "nope.txt"),
                        "--out", str(tmp_path / "o.txt")], capture_output=True, text=True)
    assert r.returncode == 2
    assert "seeds" in r.stderr.lower()
