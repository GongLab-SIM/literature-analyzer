# literature-analyzer

This repository accompanies the paper [*Automating literature screening and knowledge synthesis with large language models*](https://arxiv.org/abs/2611.18588).

It provides code, prompts, and examples for using large language models (LLMs) to screen scientific publications, extract structured information, and synthesize knowledge across studies.

![Literature screening and knowledge synthesis workflow](assets/workflow.png)

## Framework

The framework comprises three stages:

1. **Identification.** Define the scope of the review and search bibliographic databases for potentially relevant studies. Export titles, abstracts, and DOIs where available. Remove duplicates and invalid records before screening.

2. **Screening.** Using the title and abstract, the LLM assesses each study against predefined eligibility criteria and explains its decision. Use full-text screening when eligibility depends on more detailed evidence.

3. **Synthesis.** The LLM extracts structured information from the full text of each included study. This information can be analyzed at various levels of granularity, from quantifying publication trends to examining experimental conditions and reported results across studies. These analyses can help identify knowledge gaps, inform hypothesis development, and guide research design.

## Getting started

Install the [dependencies](requirements.txt) from the repository root using Python 3.12.10.

```sh
python -m pip install -r requirements.txt
```

## Preparing input files

### Finding titles, abstracts, and full texts

**Titles and abstracts.** Use broad keyword searches in multidisciplinary databases such as [Web of Science](https://webofscience.zendesk.com/hc/en-us/articles/26916258216209-Web-of-Science-Core-Collection-Search-Fields) and [Scopus](https://www.elsevier.support/scopus/answer/how-do-i-search-in-scopus) or in subject-specific databases such as [PubMed](https://pubmed.ncbi.nlm.nih.gov/help/).

For example, adapt the following query on machine learning in concrete materials to the search syntax of your chosen database:

```text
("machine learning" OR "deep learning") AND (concrete OR mortar OR cement)
```

Collect titles, abstracts, and DOIs where available.

**Full-text retrieval.** For tasks that require full-text analysis, obtain articles through publisher APIs or open-access repositories, subject to applicable access and licensing terms. For example, this study retrieved articles in XML format through Elsevier’s ScienceDirect API.

### Input formats

**JSON.** Provide one UTF-8 JSON file per paper containing `title` and `abstract`. For full-text tasks, also include `keywords`, `sections`, `tables`, and `figures` (captions). Use `[]` for unavailable items.

**XML.** The [input reader](code/inference.py) also accepts Elsevier XML files following the structure of the [provided examples](examples/papers/). No prior conversion to JSON is required.

## Running the workflow

### Choose a task

Select a task based on your research question and available input.

<table>
  <thead>
    <tr>
      <th align="left">Task (<code>--task</code>)</th>
      <th align="left">Input</th>
      <th align="left">Example prompts (<code>--prompt</code>)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td valign="top"><code>screening</code></td>
      <td valign="top">Title and abstract</td>
      <td valign="top">
        <a href="prompts/screening/screen_ml_in_concrete.py">Machine learning in concrete materials</a><br>
        <a href="prompts/screening/screen_nanopore_transport.py">Nanopore transport</a><br>
        <a href="prompts/screening/screen_lithium_extraction.py">Lithium extraction</a><br>
        <a href="prompts/data_discovery/coarse_screening_silicate_glass_density.py">Silicate glass coarse screening</a>
      </td>
    </tr>
    <tr>
      <td valign="top"><code>fine_screening</code></td>
      <td valign="top">Full text</td>
      <td valign="top"><a href="prompts/data_discovery/fine_screening_silicate_glass_density.py">Silicate glass fine screening</a></td>
    </tr>
    <tr>
      <td valign="top"><code>synthesis</code></td>
      <td valign="top">Full text</td>
      <td valign="top"><a href="prompts/synthesis/extract_ml_in_concrete.py">Machine learning in concrete materials</a></td>
    </tr>
  </tbody>
</table>

### Adapt a prompt

Copy an existing [prompt template](prompts/) and adapt it to your research question. Define the model’s role in `SYSTEM_PROMPT` and the task-specific instructions and response format in `USER_PROMPT`. Retain `{paper}` as the placeholder for the publication record.

| Task | Prompt instructions | Expected response |
| --- | --- | --- |
| `screening` | Define the inclusion and exclusion criteria. | Begin with `True` or `False`, followed by an explanation. |
| `fine_screening` | Define the full-text eligibility criteria and, if required, evidence labels in `EVIDENCE`. | Begin with `True` or `False`. For positive decisions, report required evidence locations in the order defined in `EVIDENCE`. |
| `synthesis` | Define the fields to extract in `FIELDS` and their allowed values where applicable. | Return a JSON object with a string value for each field. |

### Preview a request

From the repository root, use `preview` to inspect the destination and request without sending the paper.

The following example uses the [screening prompt for machine learning in concrete materials](prompts/screening/screen_ml_in_concrete.py) and the [title and abstract from Lee et al. (2012)](examples/papers/lee_2012.json).

```sh
python code/inference.py preview --task screening --prompt prompts/screening/screen_ml_in_concrete.py --input examples/papers/lee_2012.json
```

For your own review, set `--task` to the [appropriate task](#choose-a-task) and use `--prompt` and `--input` to specify the paths to your prompt and paper.

### Run a model

`run` sends one paper to the selected server and returns the model response and [parsed result](code/parsing.py). Hosted providers may charge for the request.

Both commands below use the same screening example as the preview.

**OpenAI models.** Set `OPENAI_API_KEY` in your environment. The default model is `gpt-5.6-sol` with temperature `0` and reasoning effort `none`.

```sh
python code/inference.py run --task screening --prompt prompts/screening/screen_ml_in_concrete.py --input examples/papers/lee_2012.json
```

**Local or other hosted models.** Use a running server that supports OpenAI Chat Completions. Replace `my-model` and the base URL with your server’s settings. The script appends `/chat/completions`. Set `MODEL_API_KEY` if required.

```sh
python code/inference.py run --task screening --prompt prompts/screening/screen_ml_in_concrete.py --input examples/papers/lee_2012.json --base-url http://localhost:8000/v1 --model my-model
```

For larger collections of publications, the command can be run in a loop, specifying a different `--input` file for each paper. Multiple papers can also be processed in parallel, subject to the model server’s capacity and rate limits.

## Examples

The following examples are provided in two Jupyter notebooks covering literature screening and knowledge synthesis. Both notebooks use saved GPT-5.6 Sol responses and require no API key.

| Notebook | Example | Dataset |
| --- | --- | --- |
| [Literature screening, part 1](examples/literature_screening.ipynb) | Screen titles and abstracts for studies of machine learning in concrete materials | [440 papers](data/screening_ml_in_concrete.csv) |
| [Literature screening, part 2](examples/literature_screening.ipynb) | Use coarse screening (titles and abstracts) and fine screening (full texts) to identify studies containing silicate glasses density data | [200 papers](data/data_discovery_glass_density.csv) |
| [Knowledge synthesis](examples/knowledge_synthesis.ipynb) | Extract information on machine learning algorithms, prediction targets, and input features and quantify their frequencies across studies of concrete materials | [1,742 papers](data/synthesis_ml_in_concrete.csv) |

Human annotations cover all papers in both screening datasets and 50 of the 1,742 papers in the synthesis dataset. In the silicate glass dataset, a blank fine screening response indicates exclusion during coarse screening. Additional human-labeled screening benchmarks for lithium extraction and nanopore transport are available on [Zenodo](https://doi.org/10.5281/zenodo.21853689).

### Example papers

| Article | Input | Article license |
| --- | --- | --- |
| [Lee et al. (2012)](https://doi.org/10.1007/s40069-012-0016-x) | [Title and abstract](examples/papers/lee_2012.json) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| [Cai et al. (2019)](https://doi.org/10.1186/s40069-019-0358-8) | [Title and abstract](examples/papers/cai_2019.json) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| [Khater et al. (2019)](https://doi.org/10.1016/j.heliyon.2019.e01248) | [Full-text XML](examples/papers/khater_2019.xml) | [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) |
| [Huang et al. (2025)](https://doi.org/10.1016/j.cscm.2025.e04838) | [Full-text XML](examples/papers/huang_2025.xml) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |

## Potential extensions

Beyond the applications evaluated in this study, users could extend the framework in the following ways:

- **Literature screening.** Adapt the prompts and response parser to support three-way classification (relevant, uncertain, or irrelevant) or continuous relevance scores for ranking publications.
- **Knowledge synthesis.** Extend structured information extraction to numerical measurements, experimental conditions, and scientific claims to support quantitative comparisons across studies.
- **Document processing.** Extend the input reader to support additional publishers and document formats, such as HTML and PDF.
- **Multimodal analysis.** Incorporate visual information from figures, plots, and diagrams alongside textual content.

Performance may vary across research domains, models, and prompt formulations. When adapting the framework to new applications, users are encouraged to inspect a sample of model outputs and, where available, assess model performance against human annotations.

## Citation

If you use the code, please cite the paper. If you use the benchmark datasets, please cite both the paper and the dataset.

**Paper**

Li, Z., He, Q., Chen, W., Yang, K., & Gong, K. (2026). Automating literature screening and knowledge synthesis with large language models. *arXiv*. [arXiv:2611.18588](https://arxiv.org/abs/2611.18588)

**Dataset**

Li, Z., He, Q., Chen, W., Yang, K., & Gong, K. (2026). Human-labeled benchmarks for automated literature screening and knowledge synthesis [Dataset]. *Zenodo*. [doi:10.5281/zenodo.21853689](https://doi.org/10.5281/zenodo.21853689)

## License

The project uses separate licenses for software, data, and third-party material.
See the [repository licensing notice](LICENSE) for the scope and required notice.

- **Software and documentation.** The [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0) covers the original project code, prompt templates and field definitions, notebook code and explanatory text, and documentation. It permits noncommercial research, including reproducing the study, and other uses specified in the license.
- **Data.** Human annotations and saved model outputs included in this release are provided under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) to the extent the rights holders can license them. This also applies to copies of these materials in notebook outputs.
- **Third-party material.** The [example papers](#example-papers) retain their individual licenses. Publication titles, abstracts, full texts and other third-party content remain subject to their own terms. Users are responsible for obtaining any permissions required for text and data mining, submission of publication content to language models, redistribution, and commercial use.

For commercial uses outside these licenses, obtain separate permission from the relevant rights holders. Direct licensing inquiries to the corresponding author of the [paper](https://arxiv.org/abs/2611.18588).
