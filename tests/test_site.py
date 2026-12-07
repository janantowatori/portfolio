import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CASE_STUDIES = ["it-ops-automation", "content-calendar", "billing-pipeline", "commercial-platform"]
TEMPLATE_SECTIONS = [
    "## TL;DR",
    "## Context",
    "## My role",
    "## What I built",
    "## Impact",
    "## Tech stack",
    "## How it works",
    "## What I'd do next",
]


@pytest.fixture(scope="module")
def built_site(tmp_path_factory):
    site = tmp_path_factory.mktemp("site")
    env = {**os.environ, "SITE_URL": "https://example.github.io/portfolio/"}
    result = subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "--strict", "--site-dir", str(site)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return site


def test_strict_build_succeeds(built_site):
    assert (built_site / "index.html").exists()


def test_no_root_absolute_links(built_site):
    for html in built_site.rglob("*.html"):
        text = html.read_text()
        # Material's 404.html intentionally uses absolute URLs prefixed with the
        # site_url path; those are correct under /portfolio/. Anything else is a bug.
        text = text.replace('href="/portfolio/', "")
        assert 'href="/' not in text, html


@pytest.mark.parametrize(
    "page",
    [
        "index",
        "case-studies/index",
        *[f"case-studies/{c}" for c in CASE_STUDIES],
        "infrastructure",
        "side-projects",
        "about",
    ],
)
def test_page_exists(page):
    assert (DOCS / f"{page}.md").exists()


@pytest.mark.parametrize("slug", CASE_STUDIES)
def test_case_study_has_template_sections(slug):
    text = (DOCS / "case-studies" / f"{slug}.md").read_text()
    positions = [text.find(s) for s in TEMPLATE_SECTIONS]
    assert all(p >= 0 for p in positions) and positions == sorted(positions)


@pytest.mark.parametrize("slug", CASE_STUDIES)
def test_case_study_renders_mermaid(built_site, slug):
    assert (
        'class="mermaid"'
        in (built_site / "case-studies" / slug / "index.html").read_text()
    )


TITLE = "Senior Support Engineer → Technical Project Manager (2026)"


def test_home_title_and_numbers():
    t = (DOCS / "index.md").read_text()
    assert TITLE in t and "Infrastructure & IT Operations" in t
    for s in ["~10 min → 1–2 min", "~1 working day → ~2 hours", "since 2021", "~30"]:
        assert s in t


def test_home_links_every_case_study():
    t = (DOCS / "index.md").read_text()
    assert all(f"case-studies/{c}.md" in t for c in CASE_STUDIES)


def test_home_says_extended_for_billing():
    t = (DOCS / "index.md").read_text().lower()
    assert "extended" in t and "built a multi-cloud billing" not in t


def test_about_has_title():
    assert TITLE in (DOCS / "about.md").read_text()


def test_home_card_mentions_since_2021():
    assert "since 2021" in (DOCS / "index.md").read_text().lower()


def test_about_contact_has_github_and_no_owner_comment():
    t = (DOCS / "about.md").read_text()
    assert "github.com/janantowatori" in t
    assert "mailto:jananto.watori01@gmail.com" in t
    assert "<!-- OWNER" not in t and "coming soon" not in t.lower()


def test_home_no_sole_developer_overclaim():
    assert "sole developer on most" not in (DOCS / "index.md").read_text()


def test_automation_facts():
    t = (DOCS / "case-studies" / "it-ops-automation.md").read_text()
    for s in ["~30 onboardings per month", "up to ~100 interns", "~10 min → 1–2 min", "~1 working day → ~2 hours", "2021", "2019", "SPF", "DKIM", "DMARC", "Snipe-IT", "Jenkins", "since 2021", "since 2019", "13 platforms", "15-second"]:
        assert s in t


def test_calendar_facts():
    t = (DOCS / "case-studies" / "content-calendar.md").read_text()
    for s in ["Google Sheet", "DuckDB", "GKE", "Identity-Aware Proxy", "k6", "FluxCD", "production-readiness"]:
        assert s in t


CREDIT = "Built on a pipeline a colleague started; I designed and built the extensions below."


def test_billing_credit_and_vendors():
    t = (DOCS / "case-studies" / "billing-pipeline.md").read_text()
    assert CREDIT in t
    for v in ["Aiven", "Akamai", "AWS", "Azure", "Datadog", "GCP", "OTP", "Tencent"]:
        assert v in t


def test_billing_has_no_money_figures():
    t = (DOCS / "case-studies" / "billing-pipeline.md").read_text()
    assert not re.search(r"(\$|USD|IDR|Rp)\s?\d", t)


def test_supporting_pages_have_content():
    for p in ["infrastructure.md", "side-projects.md", "case-studies/index.md"]:
        assert len((DOCS / p).read_text().split()) >= 80, p
    side = (DOCS / "side-projects.md").read_text().lower()
    assert "not public yet" in side and "coming soon" not in side


def test_side_projects_link_public_repos():
    t = (DOCS / "side-projects.md").read_text()
    for repo in [
        "docker-cicd-template",
        "ansible-linux-hardening",
        "terraform-google-web-server",
        "monitoring-stack-compose",
    ]:
        assert f"https://github.com/janantowatori/{repo})" in t
    assert "not been run against a live production environment" in t


def test_case_studies_index_count_matches_cards():
    t = (DOCS / "case-studies" / "index.md").read_text()
    assert "Four projects" in t and t.count("](") == len(CASE_STUDIES)


def test_commercial_platform_honest_status():
    t = (DOCS / "case-studies" / "commercial-platform.md").read_text()
    for s in ["five commercial teams", "AI coding assistants", "still in progress", "still runs on AppSheet"]:
        assert s in t
