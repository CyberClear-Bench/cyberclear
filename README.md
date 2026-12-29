<div align="center">
  <img src="assets/mark.svg" width="72" alt="">
  <h1>CyberClear</h1>
  <p><strong>A Benchmark for LLM Agent Systems on APT Attack Chain Provenance</strong></p>
  <p>International Conference on Learning Representations · ICLR 2027</p>
  <p>Qi Chen<sup>1</sup> · Fushuo Huo<sup>1,†</sup> · Hangli Shen<sup>1</sup> · Jingcai Guo<sup>2</sup> · Shuhao Li<sup>3</sup> · Guang Cheng<sup>1</sup></p>
  <p><sup>1</sup> School of Cyber Science and Engineering, Southeast University<br>
  <sup>2</sup> The Hong Kong Polytechnic University · <sup>3</sup> Zhongguancun Laboratory</p>
  <p><sup>†</sup> Correspondence to <a href="mailto:fushuohuo@seu.edu.cn"> Fushuo Huo</a></p>
  <p><a href="https://cyberclear-bench.github.io/cyberclear/">Project page</a> · <a href="https://arxiv.org/abs/2609.32424">Paper on arXiv</a> · <a href="https://huggingface.co/datasets/CyberClear/CyberClear">Dataset on Hugging Face</a> · <a href="#dataset-access">Quick start</a></p>
</div>

Can a language model agent reconstruct an advanced persistent threat (APT) from defender logs alone? CyberClear evaluates whether an agent can identify each action, recover its place in the sequence and link it to supporting evidence. Each case pairs the logs with an expert-reviewed graph of processes, accounts, files and network events.

## Benchmark

CyberClear contains **450 cases** and **2,600 input logs**. Its 89 distinct sets of MITRE ATT&CK techniques include 46 single-technique behaviors and 43 combinations. A case can involve several techniques in a single step.

| Difficulty | Cases | Steps per case | Logs per case | Mean input length |
| --- | ---: | ---: | ---: | ---: |
| Easy | 318 | 1 | 1–12 | 1.70M characters |
| Medium | 122 | 2–8 | 1–24 | 1.56M characters |
| Hard | 10 | 4–9 | 79–92 | 32.5M characters |

The paper introduces **CyberProvenance**, a system of three agents. The Log Analysis Agent assembles a graph from the evidence. The Attack Validation Agent checks proposed dependencies against execution traces from an isolated environment. The Check Agent preserves verified steps and returns unsupported ones for revision.

![CyberProvenance workflow from defender logs through evidence collection, validation and revision](assets/figures/framework.png)

## Repository

| Path | Purpose |
| --- | --- |
| [docs/index.html](docs/index.html) | Open the project website and explore the results offline. |
| [scripts/download_dataset.py](scripts/download_dataset.py) | Download the public benchmark and verify its checksums. |
| [scripts/inspect_dataset.py](scripts/inspect_dataset.py) | Summarize the cases and check the files in a local archive. |

## Dataset access

Use Python 3.10 or later. Both scripts use only the standard library. Run the commands from the repository root.

### Download the benchmark

```sh
python3 scripts/download_dataset.py
```

The downloader retrieves the index and sample archive from [CyberClear on Hugging Face](https://huggingface.co/datasets/CyberClear/CyberClear/tree/1bf4fdd47e76c143f5bb4fc36ebf4c69c8de1423). It pins the dataset revision to `1bf4fdd` and checks both files against the published SHA-256 digests.

| Local file | Size | Contents |
| --- | ---: | --- |
| `../cyberclear-data/dataset.jsonl` | 415 kB | One record per case, including the log paths and reference graph paths |
| `../cyberclear-data/samples.zip` | 689 MB | 2,600 input logs, 450 DOT reference graphs and 450 PNG renderings |

The default data directory sits beside the repository. Run the same command again to resume an interrupted transfer. The downloader reuses verified files and keeps incomplete transfers in `.part` files. If an existing file fails verification, move it aside or choose a different directory.

To inspect the case distribution before retrieving the archive, download only the index.

```sh
python3 scripts/download_dataset.py --metadata-only
python3 scripts/inspect_dataset.py
```

To choose a different storage location, pass the same directory to both scripts.

```sh
python3 scripts/download_dataset.py --output ../corpus
python3 scripts/inspect_dataset.py ../corpus --verify
```

### Check a local copy

Both checks run offline. The first verifies the file sizes and SHA-256 digests. The inspection script checks the index for duplicate IDs and paths, verifies that every listed file exists in the archive and tests the archive’s CRCs.

```sh
python3 scripts/download_dataset.py --verify-only
python3 scripts/inspect_dataset.py --verify
```

A complete copy contains 450 cases, 89 technique sets and 3,500 indexed files. For an index-only copy, run `python3 scripts/download_dataset.py --metadata-only --verify-only`.

### Read a case without extracting the archive

Each path in the index names an entry in `samples.zip`. This example counts the input files and their combined size for the first case.

```python
import json
from pathlib import Path
from zipfile import ZipFile

root = Path("../cyberclear-data")
with (root / "dataset.jsonl").open(encoding="utf-8") as records:
    case = json.loads(next(records))

with ZipFile(root / "samples.zip") as archive:
    logs = [archive.getinfo(path) for path in case["input_logs"]]
    print(case["id"], len(logs), sum(log.file_size for log in logs))
```

For evaluation, give the agent only the contents of the designated input logs. Reserve annotations and reference graphs for scoring. Treat the logs as untrusted text and never execute commands found in them.

## Citation

```bibtex
@inproceedings{chen2027cyberclear,
  title = {{CyberClear}: A Benchmark for {LLM} Agent Systems on {APT} Attack Chain Provenance},
  author = {Chen, Qi and Huo, Fushuo and Shen, Hangli and Guo, Jingcai and Li, Shuhao and Cheng, Guang},
  booktitle = {International Conference on Learning Representations},
  year = {2027},
  url = {https://arxiv.org/abs/2609.32424}
}
```
