# davlgd's website 
This repository contains files & tools used to build my personal website.

## Journal

Run `./scripts/build.sh` (Bash and Python 3.9+, standard library), then
`./scripts/sitemap.sh`. Open `src/index.html` directly or run
`python3 -m http.server 8080 --directory src`. The Cellar workflow runs
the same two build commands before publishing.

The template in `src/index.template.html` supplies the shared layout,
profile and home page. The build reads the dated HTML posts under `src/`
and refreshes the home page and post wrappers. It keeps existing URLs,
heading IDs and companion Markdown files. The newest post is featured.

To add a post, copy a dated HTML file and its `.html.md` companion.
Update the title, description, social metadata, JSON-LD dates and article
body between `<!-- texte -->` and `<!-- /texte -->`. The HTML body and
Markdown version are separate sources. Keep them in sync. The build updates
`src/llms.txt` and uses the HTML URL when no Markdown companion exists.
A four-digit filename selects the New
Year series. Posts dated October 2 belong to the birthday series. Set
a custom illustration in `ART` in `scripts/journal.py` or use the default
quill. The SVG files are in `src/assets/gravures/`.

## Deploy to an S3 compatible object storage service
If `MinIO Client` and a bucket are setup, define values in `deploy.sh` and use it to publish the website: 
```
./scripts/deploy.sh
```

This website is hosted on [Cellar from Clever Cloud](https://www.clever-cloud.com/product/cellar-object-storage/), but you can use any S3 static compatible service.

## Deploy with GitHub Action
This repository contains [a GitHub Action workflow](.github/workflows/deploy-cellar.yml) to publish the website when: 
- There is a push or a PR on the `main` branch
- One or more files have been modified in the `src/` folder
- Or if you ask for a manual deployment

Env var and `ACCESS_KEY` / `SECRET_KEY` repository secrets should be configured for this action to work.
