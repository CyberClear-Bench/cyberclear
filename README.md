# CyberClear

**A Benchmark for LLM Agent Systems on APT Attack Chain Provenance**  
International Conference on Learning Representations (ICLR), 2027

Qi Chen\*, Fushuo Huo†, Hangli Shen\*, Jingcai Guo, Shuhao Li and Guang Cheng  
\* Equal contribution · † Corresponding author, [Fushuo Huo](mailto:fushuohuo@seu.edu.cn)

[Project page](https://cyberclear-bench.github.io/cyberclear/) · [Conference paper](static/pdfs/paper.pdf) · [arXiv](https://arxiv.org/abs/2609.32424) · [Hugging Face dataset](https://huggingface.co/datasets/CyberClear/CyberClear) · [Results CSV](static/data/results.csv) · [BibTeX](static/pdfs/cyberclear.bib)

CyberClear asks whether an agent can reconstruct an attack chain from defender logs without prior attack clues. Its 450 cases cover 89 attack behaviors. The paper also presents CyberProvenance, a system that combines evidence collection, execution-based validation and iterative correction.

This repository contains the static project website, paper, figures and reported results. The dataset is hosted separately on Hugging Face. The site's GitHub link points to the website source.

## Preview

Open `index.html` directly, or start a local server with Node.js 18 or later.

```sh
npm run dev
```

Open [localhost on port 8000](http://localhost:8000/). To use another port, run `npm run dev -- --port 8100`. No installation or build step is required. The page uses bundled fonts and figures. External resources such as arXiv and Hugging Face require internet access.

## Explore the results

- Select a backbone to compare the 11 frameworks. On narrow screens, choose a single metric or select **All metrics**.
- Select a column header to cycle between descending score, ascending score and paper order.
- The interactive table highlights the highest value in each column **for the selected backbone**. The original [Table 3 PDF](static/pdfs/figures/table-03-main-results.pdf) highlights the best value **across all backbones**.
- The CSV contains all 33 rows and all nine metrics at the paper's printed precision. These scores are transcribed from the paper. The website does not rerun experiments.
- Select a figure for a larger view. Use the zoom control or open the vector PDF. Escape closes the viewer.

## Files

| Path | Purpose |
| --- | --- |
| `index.html` | Article content, metadata, links, figure captions and copyable BibTeX |
| `static/css/index.css` | Page design, responsive layouts and print styles |
| `static/js/index.js` | Navigation, figures, table sorting and citation copying |
| `static/pdfs/paper.pdf` | Complete 43-page conference manuscript |
| `static/pdfs/figures/` | Original figures and main table, with page and crop metadata in `sources.json` |
| `static/images/figures/` | Local previews paired with the vector PDFs |
| `static/data/results.csv`, `static/js/results.js` | Download and browser versions of Table 3 |
| `static/pdfs/cyberclear.bib` | Downloadable conference citation |

## Maintain the page

Run `npm test` to check local assets, anchors, figure links, author metadata, the two BibTeX copies and the two copies of all 297 scores. The test requires no network access.

For a revised paper, replace the manuscript and inspect the position of Table 3. Adjust the page, crop, model order and framework list in `tools/sync_results.py` if the layout changes. To regenerate the table PDF, CSV and browser data, use Python 3 with PyMuPDF.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install PyMuPDF
.venv/bin/python tools/sync_results.py
npm test
```

For an updated figure, replace the standalone PDF and its corresponding PNG preview. Record any page or crop changes in `static/pdfs/figures/sources.json`. For example, with Poppler installed, the overview preview can be regenerated with the following command.

```sh
pdftocairo -png -singlefile -scale-to 2300 static/pdfs/figures/figure-01-overview.pdf static/images/figures/figure-01-overview
```

Update the paper cover with `pdftocairo -png -f 1 -l 1 -scale-to 850 -singlefile static/pdfs/paper.pdf static/images/cover`. If the citation changes, keep the BibTeX block in `index.html` and `static/pdfs/cyberclear.bib` in sync.

## GitHub Pages

The site uses relative asset paths and is ready to serve from the root of the `master` branch of [CyberClear-Bench/cyberclear](https://github.com/CyberClear-Bench/cyberclear). Keep `index.html`, `.nojekyll` and `static/` at the repository root. If using an existing clone, keep its `.git` directory. Review the changes with `git status` before committing. If you host the site elsewhere, update the canonical, citation, Open Graph and structured metadata URLs.

## Credits

Adapted from the [CyberClear project page](https://github.com/CyberClear-Bench/cyberclear), the [Academic Project Page Template](https://github.com/eliahuhorwitz/Academic-project-page-template) and [Nerfies](https://nerfies.github.io/). Website design is provided under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The redesign includes a new overview diagram, responsive figures and an interactive results table. Paper and figure rights remain with their respective authors. Inter and Space Grotesk are bundled with their SIL Open Font Licenses in `static/fonts/`. Product names and marks belong to their respective owners.
