# CyberClear Experimental Setup

> CyberClear evaluates how well an agent can reconstruct an attack chain from defender logs. For each case, the agent produces a Graphviz DOT graph that links entities and events, orders the attack steps, and connects each step to evidence in the logs.

## Table of Contents

1. [Benchmark](#benchmark)
2. [Models and inference](#models-and-inference)
   - [Reference graphs](#reference-graphs)
   - [Inference settings](#inference-settings)
3. [Agent frameworks](#agent-frameworks)
4. [Experimental protocol](#experimental-protocol)
   - [Main and additional backbone comparisons](#main-and-additional-backbone-comparisons)

## Benchmark

The benchmark contains 450 cases, 2,600 input logs, and 89 distinct sets of MITRE ATT&CK techniques. A single step can involve several techniques. Input lengths count characters across all logs in a case before tokenization or chunking.

| Difficulty | Cases | Steps per case | Log files per case | Mean input length |
| --- | ---: | ---: | ---: | ---: |
| Easy | 318 | 1 | 1–12 | 1.70 million characters |
| Medium | 122 | 2–8 | 1–24 | 1.56 million characters |
| Hard | 10 | 4–9 | 79–92 | 32.5 million characters |

## Models and inference

We evaluate each agent configuration with three primary backbones and two additional backbones. Separate models support reference construction and semantic scoring. The links identify the model releases described in the paper.

| Model | Provider | Role in CyberClear |
| --- | --- | --- |
| [DeepSeek-V4-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash) | DeepSeek | Main comparison |
| [Qwen3.8-Max](https://qwen.ai/blog?id=qwen3.8) | Qwen | Main comparison |
| [GPT-5.6-Terra](https://developers.openai.com/api/docs/models/gpt-5.6-terra) | OpenAI | Main comparison, ablations and predictions for human review |
| [GPT-4o-mini](https://developers.openai.com/api/docs/models/gpt-4o-mini) | OpenAI | Additional backbone comparison |
| [Gemini-3.5-Flash-Lite](https://deepmind.google/models/model-cards/gemini-3-5-flash-lite/) | Google DeepMind | Additional backbone comparison |
| [GLM-5.2](https://huggingface.co/zai-org/GLM-5.2) | Z.ai | Semantic evaluation of predicted graphs |
| [Claude Opus 4.8](https://www.anthropic.com/news/claude-opus-4-8) | Anthropic | Evidence extraction and reference graph construction |
| [GPT-4o](https://developers.openai.com/api/docs/models/gpt-4o) | OpenAI | Automatic verification of candidate reference graphs |

### Reference graphs

Before evaluation, Claude Opus 4.8 extracted evidence from the source campaigns and drafted reference graphs in DOT. GPT-4o checked each graph for readability, technique coverage, consistency with the source evidence, and adherence to the required format. Graphs that failed a check went through another revision. Security experts reviewed the candidates before inclusion in the benchmark.

### Inference settings

We held the test inputs, prompt templates, and evaluation criteria fixed across repeated runs of each configuration. We used a low sampling temperature for the baselines to limit generation variability. GLM-5.2 applied a common rubric at temperature zero to reduce scoring variation across equivalent graphs.

| Stage | Temperature | Top-p | Scope |
| --- | ---: | ---: | --- |
| Baseline generation | 0.2 | 1.0 | Baselines in Appendix B.1 |
| Semantic evaluation | 0 | 1.0 | GLM-5.2, Appendix C.2 |

We submitted inference requests through a third-party API gateway. The settings above describe the requested parameters. To identify the backend that served a particular request, retain the returned model identifier and the corresponding gateway record.

## Agent frameworks

We compared CyberProvenance with ten baseline configurations. The links below point to the upstream implementations.

| Configuration | How the graph is produced |
| --- | --- |
| [OpenClaw](https://github.com/openclaw/openclaw) (Single) | One agent analyzes logs, drafts DOT, and checks its own work for up to three rounds. Web search is available when needed. |
| [OpenClaw](https://github.com/openclaw/openclaw) (Multiple) | Three agents handle evidence extraction, graph generation, and review for up to three rounds. Search is restricted to checking ATT&CK identifiers and names. |
| [AgentVerse](https://github.com/OpenBMB/AgentVerse) | Four specialists follow a fixed discussion protocol to consolidate candidate graphs. |
| [LLM-Debate](https://github.com/composable-models/llm_multiagent_debate) | Three agents propose candidates and review one another's work over two debate rounds. |
| [MultiPersona](https://github.com/MikeWangWZHL/Solo-Performance-Prompting) | A single model adopts three task-specific roles to refine the reconstruction. |
| [LLM-Blender](https://github.com/yuchenlin/LLM-Blender) | Three generators produce 11 candidates in total. PairRanker scores the candidates and GenFuser combines the top three. |
| [DyLAN](https://github.com/SALT-NLP/DyLAN) | Dynamic agent selection and early stopping govern the discussion. |
| [MacNet](https://github.com/OpenBMB/ChatDev/tree/macnet) | Agents exchange findings in the topological order of a directed acyclic graph. |
| [CAMEL](https://github.com/camel-ai/camel) | Agents with predefined roles develop a reconstruction through dialogue. |
| [AgentScope-V2](https://github.com/agentscope-ai/agentscope) | Specialists pass evidence and draft reconstructions through structured messages. |

> CyberProvenance is developed by extending AgentScope with task-specific evidence accumulation, execution-grounded validation, and iterative refinement. Consequently, CyberProvenance and AgentScope-V2 share a common implementation foundation, which may expose both systems to similar sources of execution variability. We evaluated all configurations using the same benchmark instances and backbone models, while keeping the input data, prompt templates, and evaluation criteria fixed across repeated runs of each configuration. We adopted a low sampling temperature of 0.2 and a top-p of 1.0 for baseline generation and set the temperature of the semantic evaluator to zero to reduce evaluation variability. All inference requests were submitted through a third-party API gateway, introducing potential sources of variability associated with backend serving conditions and request processing. For each framework, backbone, and metric, we independently computed the arithmetic mean and sample standard deviation across four recorded run-level scores using their full recorded precision, with rounding applied only for presentation. Although 26 of the 27 standard deviations of AgentScope-V2 and CyberProvenance coincide when rounded to four decimal places, all corresponding values differ at six-decimal precision. The reported statistics characterize the observed variability across repeated executions, and the individual contributions of the shared implementation and external serving conditions remain unquantified.

## Experimental protocol

A run covers the 450 cases for one framework and one backbone. An individual case may require several model calls. The run counts below refer to complete passes over the benchmark.

| Experiment | Frameworks × backbones | Runs per combination | Conference submission |
| --- | ---: | ---: | --- |
| Main comparison | 11 × 3 | 3 | Table 3 |
| Additional backbones | 11 × 2 | 3 | Table 6 |

### Main and additional backbone comparisons

We completed Run 1 across the full benchmark first. We then evaluated each case twice in succession, recording the first repeat as Run 2 and the second as Run 3 before proceeding to the next case.

To isolate the difference between consecutive evaluations, we applied paired centering within each case and metric. We subtracted the mean of the two repeat scores from each repeat and added the original Run 1 score to each deviation. This preserves the difference between the repeats and removes any change they share relative to Run 1.

We aggregated the scores within each run by framework, backbone, and metric, then averaged the original Run 1 score and the two adjusted scores. Paired centering isolates the difference between consecutive evaluations by removing any shared increase or decrease relative to Run 1, regardless of whether it originates from the model, the API service, or the evaluation pipeline. We report the adjusted means to four decimal places.

