<img src="https://raw.githubusercontent.com/latincy/latincy/main/assets/latincy-logo.jpg" alt="LatinCy" width="400">

[![PyPI version](https://img.shields.io/pypi/v/latincy.svg)](https://pypi.org/project/latincy/)
[![Python versions](https://img.shields.io/pypi/pyversions/latincy.svg)](https://pypi.org/project/latincy/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/latincy/latincy/blob/main/LICENSE)

**Package installer for the LatinCy pipelines.**

Installs and loads the [LatinCy](https://huggingface.co/latincy) spaCy pipelines for Latin.

<<PJB: review>> <<CC: note: new cover for 0.4.1 from tools/make_cover.py (same design as 0.3.0: Gesner's shell four times, light to dark, between two blue rules), retitled like the LatinCy Pipelines cover: "LatinCy Installer v0.4.1 cancellus", nickname lowercase and slanted. A new file per release, so the 0.3.0 PyPI page keeps its own cover. Its URL resolves only once the latincy repo is pushed to GitHub.>>
<p align="center"><img src="https://raw.githubusercontent.com/latincy/latincy/main/assets/latincy-v0_4_1-cover.png" alt="LatinCy Installer v0.4.1 (cancellus): Gesner's shell, four times, light to dark" width="400"></p>
<p align="center"><sub>« Cancelli in buccino effigies » — from Conrad Gesner's <i>Historiae animalium liber IV, qui est de piscium &amp; aquatilium animantium natura</i> (Frankfurt, 1604), p. 164; <a href="https://archive.org/details/ConradiGesnerimIVGess/page/164/mode/1up">Internet Archive</a></sub></p>

## Install

```bash
pip install latincy            # la_core_web_sm
pip install "latincy[md]"
pip install "latincy[lg]"
pip install "latincy[trf]"
```

Each model can also be installed on its own, e.g. `pip install la-core-web-lg`.

## Models

| size | PyPI package | model on Hugging Face | model version | download |
|---|---|---|---|---|
| sm | `la-core-web-sm` 0.4.1 | [latincy/la_core_web_sm](https://huggingface.co/latincy/la_core_web_sm) | 0.4.1 | 27 MB |
| md | `la-core-web-md` 0.4.1 | [latincy/la_core_web_md](https://huggingface.co/latincy/la_core_web_md) | 0.4.1 | 80 MB |
| lg | `la-core-web-lg` 0.4.1 | [latincy/la_core_web_lg](https://huggingface.co/latincy/la_core_web_lg) | 0.4.1 | 333 MB |
| trf | `la-core-web-trf` 0.4.1 | [latincy/la_core_web_trf](https://huggingface.co/latincy/la_core_web_trf) | 0.4.1 | 850 MB |

The PyPI version is the LatinCy release (0.4.1), and from 0.4.1 the model's own version (`nlp.meta["version"]`) is the same number.

## Choosing a size

- **sm**, **md**, **lg** run on CPU without PyTorch; md and lg add floret word vectors.
- **trf** uses a Latin BERT encoder, needs PyTorch, and ran about 3× slower than lg in a CPU benchmark (203 vs 620 words/s); a GPU is recommended. <<CC: note: benchmark was on 3.9.x models; 0.4.1 trf makes two encoder passes per document instead of four, not re-measured>>
- Accuracy for each model is reported on its model card (links above).

## Use

```python
import latincy

nlp = latincy.load("lg")
doc = nlp("Gallia est omnis divisa in partes tres.")
```

`spacy.load("la_core_web_lg")` works as well. `python -m latincy` lists the four sizes and which are installed.

`latincy.load()` without a size loads sm and emits a `SmallModelWarning` with the command to install lg or trf (or, if a larger size is already installed, how to load it). Pass `size="sm"` to load sm without the warning.

## How the models are installed

The models are hosted on Hugging Face, not PyPI. Each `la-core-web-*` package on PyPI contains no model: when pip or uv installs it, it downloads the model wheel from Hugging Face at a pinned commit, checks its sha256, and installs it. A wheel whose checksum does not match is refused. The pins (commit, sha256, size) are in [`src/latincy/models.json`](https://github.com/latincy/latincy/blob/main/src/latincy/models.json).

The `la-core-web-*` packages are published as source distributions only, so installs restricted to prebuilt wheels (`--only-binary :all:`) cannot install them.

To install without network access to Hugging Face, download the wheels named in `models.json` from their Hugging Face repos (keep the file names) and point `LATINCY_WHEELHOUSE` at their folder; the checksum is still checked:

```bash
LATINCY_WHEELHOUSE=/path/to/wheels pip install "latincy[lg]"
```

## Credits

The models' training data and other sources are credited on each model card (links above).

## Citation

See [CITATION.cff](https://github.com/latincy/latincy/blob/main/CITATION.cff).

## License

MIT
