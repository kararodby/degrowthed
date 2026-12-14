# DegrowthEd

Website and handbook for DegrowthEd. Both are built from this one repo:

- **The website** is plain HTML/CSS in `site/` and is published with GitHub Pages.
- **The handbook PDF** is built from `handbook/handbook.md`. Every push to `main` rebuilds it, and the site's download link always serves the newest version.

```
handbook/
  handbook.md        <- the handbook text (edit this)
  alliance-building-resources.md  <- stand-alone resource (edit this)
  discussion-content-list.md      <- stand-alone resource (edit this)
  handbook.css       <- the PDF layout (cover, contents, page numbers, styles)
scripts/
  build_handbook.py  <- turns handbook.md into the PDF
  make_template.js   <- builds the Word discussion guide template
  fetch_fonts.sh     <- downloads the fonts
site/                <- everything published to the web
  index.html, start-a-chapter.html, resources.html, contact.html
  css/tokens.css     <- colors + fonts, shared by the site AND the PDF
  css/site.css       <- website layout
  assets/            <- logo mark, fonts
  downloads/         <- handbook PDF, stand-alone PDFs, Word template (built automatically)
.github/workflows/build-and-deploy.yml
```

---

## Editing the handbook

Open `handbook/handbook.md` (on GitHub, click the pencil icon), edit the text and commit. About a minute later the new PDF is live on the site. You never need to touch the layout to change the words: the contents page, page numbers, running headers and page flow all update on their own.

**Version and date** are at the top of the file and appear on the cover:

```
---
title: DegrowthEd Handbook
subtitle: A guide for starting and running student chapters
version: 1.2
date: January 2027
---
```

**Formatting cheat sheet**

| You type | You get |
|---|---|
| `## Section title` | A main section (big heading, listed in Contents) |
| `### Subsection` | A subheading (not listed in Contents) |
| `#### Item` | A smaller heading with a red square, used for numbered points like "1. Learning by doing" |
| `### Subsection {.in-toc}` | A subheading that *is* listed in Contents |
| `## Title {.new-page}` | Starts the section on a new page |
| `**bold**` / `*italic*` | **bold** / *italic* |
| `- item` (indent 4 spaces for a sub-item) | Bullet lists |
| `- *Example joint angle:* text` | The call-out style used in the alliance-building resources |
| `[link text](https://...)` | A link |
| A table with `\|` columns | A styled table |

The two stand-alone resources work the same way: edit their `.md` files and GitHub rebuilds their PDFs, which are linked from the Resources page.

**Pasting in from Word.** If you draft in Word, convert it with pandoc (`brew install pandoc`):

```
pandoc MyDraft.docx -t gfm --wrap=none -o draft.md
```

Then paste the result into `handbook.md` under the `---` header block, and re-add the `{.in-toc}` / `{.new-page}` tags.

## Changing the look

- **Colors and fonts**: `site/css/tokens.css`. These are shared, so the site and PDF change together.
- **PDF layout** (cover, margins, heading sizes, appendix style): `handbook/handbook.css`
- **Website layout**: `site/css/site.css`

## Building on your own computer (optional)

You don't need to do this: every push to `main` makes GitHub download the fonts, build the handbook PDF and the discussion guide template, and publish the site. To preview locally:

```
pip install -r requirements.txt     # on a Mac, first run: brew install pango
bash scripts/fetch_fonts.sh         # downloads the fonts into site/assets/fonts
python scripts/build_handbook.py    # builds site/downloads/DegrowthEd-Handbook.pdf
npm install --no-save docx@9.8.1 && node scripts/make_template.js   # builds the Word template
open site/index.html
```

The fonts, PDF and Word template are generated files, so they aren't stored in the repo.

## Putting it on GitHub (one time)

1. Create a new repository on GitHub (e.g. `degrowthed`).
2. Upload the contents of this folder (drag and drop on the repo page works). Include the hidden `.github` folder. On a Mac, press Cmd+Shift+. in Finder to show hidden files.
3. In the repo, go to **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
4. Go to the **Actions** tab and watch the first run finish. Your site will be at `https://<username>.github.io/degrowthed/`.
5. *Custom domain (optional):* in **Settings → Pages**, enter the domain and add the DNS records GitHub shows you, the same way as for lost-the-plot.com.

## Still to fill in on the website

Search the `site/` files for `TODO`:

- New Chapter Interest Form link (`start-a-chapter.html` ×2, `contact.html`)
- Contact email (`contact.html`)
- Team cards (`contact.html`)

Fonts (Anton, Work Sans) are downloaded at build time and used under the SIL Open Font License. See `site/assets/fonts/OFL.txt`.
