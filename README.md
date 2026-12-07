# Portfolio

Source for my personal portfolio site, built with MkDocs Material and deployed to GitHub Pages. It covers my background, selected case studies, and the infrastructure and operations work I do, so readers can quickly judge fit for technical program management, IT operations, FinOps, and technical account roles.

## Build locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/mkdocs serve
```

## Test

```bash
.venv/bin/pytest -q
```

The workflow in `.github/workflows/deploy.yml` runs the tests, a strict build, and a secret scan, then publishes the site on pushes to `main`.
