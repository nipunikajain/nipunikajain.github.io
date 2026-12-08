# Publishing a technical investigation

The site is built by GitHub Pages with Jekyll. There is no build step to run:
commit a Markdown file, push to `main`, and the article is live about a minute later.

## Publish an article

1. **Copy the template.**
   ```bash
   cp _templates/article-template.md _posts/2027-01-15-kv-caching.md
   ```
   The file name is `YYYY-MM-DD-slug.md`. The slug becomes the URL: `/research/kv-caching/`.
   A post dated in the future is not published until that date.

2. **Fill in the front matter.** The block between the `---` lines controls everything
   around the article:

   | Field | Required | What it does |
   | --- | --- | --- |
   | `title`, `subtitle` | title | Page heading |
   | `description` | yes | Search results, LinkedIn preview, article lists |
   | `date` | yes | Publication date. Use the real one |
   | `experiment_date` | no | Shown as "Experiment run …" |
   | `kind` | yes | `reproduction`, `experiment`, `review` or `explainer`. Sets the label |
   | `track` | no | Adds the article to an Engineering Intelligence track: `architecture`, `training`, `inference`, `agents`, `evaluation` |
   | `tags`, `repo`, `spend` | no | Shown in the article header and footer |
   | `question`, `finding`, `scope` | recommended | The summary box at the top. Omit `finding` if there is no result yet |
   | `math` | no | `true` loads KaTeX |
   | `image` | recommended | Social preview image, see step 4 |

3. **Write the body in Markdown.** The template has the standard sections. Delete the ones
   that do not apply. Supported out of the box:
   - **Code** with syntax highlighting: fenced blocks with a language, e.g. ` ```python `.
   - **Math**: `$$ ... $$` inline or on its own lines, with `math: true`.
   - **Tables**: standard Markdown tables. Wide tables scroll on phones.
   - **Charts**: add data to `_data/charts.yml`, then
     `{% include bars.html chart=site.data.charts.NAME %}` for one series or
     `{% include paired-bars.html chart=site.data.charts.NAME %}` for two.
   - **Figures**: put the image in `assets/img/` and use
     `{% include figure.html src="/assets/img/x.png" alt="..." caption="..." %}`.
   - **Diagrams**: inline SVG in the Markdown, or an SVG file through the figure include.
   - **Footnote references**: `[^key]` in the text and `[^key]: ...` at the end.
   - **Callouts**: `<div class="callout" markdown="1"> ... </div>`.
   The table of contents, heading anchors, reading time, previous and next links, RSS entry
   and sitemap entry are generated for you.

4. **Make the social preview image.**
   ```bash
   tools/make-og.sh kv-caching "Explainer" "What KV caching actually saves"
   ```
   This writes `assets/og/kv-caching.png`. Set `image: /assets/og/kv-caching.png`.

5. **Push.** On a branch, the Build check workflow builds the site with the same builder
   GitHub Pages uses and checks links and metadata. Merge to `main` to publish.

## Preview locally (optional)

```bash
bundle install
bundle exec jekyll serve      # http://localhost:4000
```

Needs Ruby 3 or newer. If local Ruby is troublesome, push a branch and download the
`site` artifact from the Build check run instead.

## Integrity checklist before publishing

- Every number traces to a file in a public repository, or the article says it does not.
- Baseline, sample size and model version are stated next to each result.
- Negative and null results are reported as they are.
- Conclusions are limited to the conditions tested.
- Papers and learning resources are cited. Other people's work is labelled as theirs.
- Planned work is labelled as planned.
- Complete coursework solutions stay private.
- Nothing confidential from an employer: no internal metrics, defects, architecture,
  customer names or unreleased features.

## Where things live

| Path | Purpose |
| --- | --- |
| `index.html` | Homepage |
| `research/index.html` | Research index and experiment log |
| `engineering-intelligence/index.html` | Series page |
| `work/agent-quality/index.html` | Professional case study |
| `_posts/` | Articles |
| `_data/series.yml` | The five series tracks and their topic roadmap |
| `_data/kinds.yml` | Article kinds and labels |
| `_data/charts.yml` | Chart data |
| `_layouts/`, `_includes/` | Page templates and components |
| `assets/css/site.css`, `assets/js/site.js` | Styles and the small script |
| `tools/` | Preview-image generator and the site checker |
