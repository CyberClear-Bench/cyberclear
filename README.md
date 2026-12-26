<div align="center">
  <img src="assets/mark.svg" width="72" alt="">
  <h1>CyberClear</h1>
  <p><strong>A Benchmark for LLM Agent Systems on APT Attack Chain Provenance</strong></p>
  <p>International Conference on Learning Representations · ICLR 2027</p>
  <p>Qi Chen<sup>1,*</sup> · Fushuo Huo<sup>1,†</sup> · Hangli Shen<sup>1,*</sup> · Jingcai Guo<sup>2</sup> · Shuhao Li<sup>3</sup> · Guang Cheng<sup>1</sup></p>
  <p><sup>1</sup> School of Cyber Science and Engineering, Southeast University<br>
  <sup>2</sup> The Hong Kong Polytechnic University · <sup>3</sup> Zhongguancun Laboratory</p>
  <p><sup>*</sup> Equal contribution · <sup>†</sup> Correspondence to <a href="mailto:fushuohuo@seu.edu.cn">Fushuo Huo</a></p>
  <p><a href="https://cyberclear-bench.github.io/cyberclear/">Project page</a> · <a href="paper/CyberClear.pdf">Main paper</a> · <a href="https://arxiv.org/abs/2609.32424">arXiv</a> · <a href="https://huggingface.co/datasets/CyberClear/CyberClear">Dataset</a> · <a href="data/results.csv">Results</a> · <a href="paper/CyberClear.bib">BibTeX</a></p>
</div>

CyberClear measures how well language model agents can reconstruct an attack from defender logs. A successful reconstruction connects events to their evidence, preserves the order of actions and identifies causal links among processes, accounts, files and network resources.

| Difficulty | Cases | Steps | Log files per case | Mean characters |
| --- | ---: | --- | ---: | ---: |
| Easy | 318 | Single | 1–12 | 1.70M |
| Medium | 122 | Multiple | 1–24 | 1.56M |
| Hard | 10 | Multiple | 79–92 | 32.5M |

The benchmark covers 89 distinct technique sets across 450 cases. The paper introduces CyberProvenance, which combines evidence collection, validation in an isolated environment and targeted revision.

![CyberProvenance workflow](assets/figures/framework.png)

Repository
----------

This repository contains the static website, published tables, case diagrams, and a standalone Python toolkit for dataset access and score aggregation. The toolkit works with existing assessments. It does not run the agents, execute attack steps, or assign semantic judgments. The full log archive is hosted separately on [Hugging Face](https://huggingface.co/datasets/CyberClear/CyberClear).

The [local reading edition](paper/CyberClear.pdf) contains pages 1–10, with a redrawn version of the process graphs in Figure 7. The [arXiv record](https://arxiv.org/abs/2609.32424) links to the full paper.

Website
-------

Open [index.html](index.html) directly in a browser. The site includes all styles, fonts, figures, result tables and citation data. Only external resources require a network connection.

For local HTTP access, run the following command from the repository root and visit [localhost](http://127.0.0.1:8000/).

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

For GitHub Pages, publish the repository root from your chosen branch. Relative paths support project subdirectories. A static host needs only `index.html`, `assets/`, `data/` and `paper/`. Keep local dataset files outside the public directory.

The behavior catalog accepts an ID, name or ATT&CK technique. In the results table, select a backbone and a metric group. Select a column repeatedly to cycle through both sort directions and the printed order. Highlighted values include ties within the current view. On narrow screens, the metric selector displays one score at a time.

Reported results
----------------

The tables preserve the values printed in the paper. Every row of [results.csv](data/results.csv) identifies an agent framework and its backbone. The three main backbones account for 33 rows and the two additional backbones account for 22.

| File | Content | Paper |
| --- | --- | --- |
| [splits.csv](data/splits.csv) | Difficulty and log volume | Table 2 |
| [results.csv](data/results.csv) | 55 framework and backbone pairs, nine scores each | Tables 3 and 6 |
| [variability.csv](data/variability.csv) | Four-run means and standard deviations | Table 4 |
| [ablation.csv](data/ablation.csv) | Component ablations on GPT-5.6-Terra | Table 5 |
| [tools.csv](data/tools.csv) | Methods with shared validation tools | Table 7 |
| [agreement.csv](data/agreement.csv) | Human and automated score correlations, inter-rater agreement | Figure 8 and Table 8 |
| [usage.csv](data/usage.csv) | Token counts in millions and reported inference costs | Table 9 |
| [behaviors.csv](data/behaviors.csv) | 46 single-technique and 43 composite behaviors | Table 10 |
| [coverage.csv](data/coverage.csv) | Coverage by behavior and framework on GPT-5.6-Terra | Table 11 |

A coverage value of 1 indicates that at least 80% of the corresponding graphs compiled. A value of 0 indicates a lower compilation rate. The [reference](examples/reference.dot) and [AgentVerse](examples/agentverse.dot) examples isolate the process and file relations in the case study.

Python toolkit
--------------

Use Python 3.10 or later. All commands use the standard library and run from the repository root.

```sh
python3 -m cyberclear rank --model GPT-5.6-Terra --metric Strict
python3 -m cyberclear score examples/assessments.jsonl
python3 -m unittest discover -s tests -v
```

The example assessments are synthetic unit examples. The ranking command reads the paper’s reported scores. The score command reads one independent assessment per case. See [the input specification](examples/README.md) for field definitions and a worked calculation.

<h3>Dataset access</h3>

Place [dataset.jsonl](https://huggingface.co/datasets/CyberClear/CyberClear/resolve/main/dataset.jsonl) and [samples.zip](https://huggingface.co/datasets/CyberClear/CyberClear/resolve/main/samples.zip) in a local directory such as `../corpus`. An extracted `samples/` directory also works. The reader gives the ZIP priority when both are present. A metadata-only inspection needs just the JSONL index.

```sh
python3 -m cyberclear inspect ../corpus
python3 -m cyberclear inspect ../corpus --verify
```

Verification reads every designated log and checks that each reference graph decodes to nonempty text. It leaves all files in place. The log iterator yields a zero-based file index and a text chunk. It handles UTF-8 and byte-order-marked UTF-16. Each chunk belongs to one file and may end partway through a line. Reference graphs are available separately for evaluation.

```python
from cyberclear import Dataset

dataset = Dataset("../corpus")
case = next(iter(dataset))
characters = sum(len(text) for index, text in dataset.chunks(case, size=65536))
print(case, characters)
```

<h3>Updating the website</h3>

After editing the source CSV files, rebuild the offline browser data and run the checks.

```sh
python3 -m cyberclear.build
python3 -m unittest discover -s tests
```

[Inter](assets/fonts/inter-OFL.txt) and [Manrope](assets/fonts/manrope-OFL.txt) are distributed under the SIL Open Font License. The figures and tables come from the CyberClear paper.

Citation
--------

```bibtex
@inproceedings{chen2027cyberclear,
  title = {{CyberClear}: A Benchmark for {LLM} Agent Systems on {APT} Attack Chain Provenance},
  author = {Chen, Qi and Huo, Fushuo and Shen, Hangli and Guo, Jingcai and Li, Shuhao and Cheng, Guang},
  booktitle = {International Conference on Learning Representations},
  year = {2027},
  url = {https://cyberclear-bench.github.io/cyberclear/}
}
```
