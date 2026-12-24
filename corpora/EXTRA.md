# Optional local corpora

Check the source terms before downloading. Use `--permission` only if you have the
rights for your intended use. Permissions granted to others do not transfer to you.

| Source | Terms and attribution |
|---|---|
| [Pewan](https://github.com/klpp/pewan) · Soranî news | No licence stated in the repository. Obtain permission and cite [KLPP](https://klpp.github.io/), Esmaili et al. (2013). |
| [AsoSoft Text Corpus v1.0](https://github.com/AsoSoft/AsoSoft-Text-Corpus#license) · large edition | Non-commercial use. Cite [Veisi, MohammadAmini and Hosseini (2020)](https://doi.org/10.1093/llc/fqy074). |
| [Awta](https://github.com/mihemmed/Kurdish-Machine-Translation-Project-KMTP-) · 100,000 English–Kurdish pairs | No licence stated in the repository. Obtain permission and cite [Amini et al. (2021)](https://arxiv.org/abs/2106.09325). |

Complete [base setup](../README.md) before importing. From the repository root, run the download for each source you want, then the optional indexing command.

| Download and extract | Add to the index |
|---|---|
| `python3 -I tools/fetch_extra.py pewan --permission` | `python3 -I tools/add_corpus.py pewan` |
| `python3 -I tools/fetch_extra.py asosoft --permission` | `python3 -I tools/add_corpus.py asosoft` |
| `python3 -I tools/fetch_extra.py awta --permission` | `python3 -I tools/parallel.py --add awta` |

The downloader reads a pinned revision directly from the authors’ GitHub repository,
checks the archive size and SHA-256, and writes only the selected texts under
`corpora-local/`. It stops if the source folder already exists. Keep the texts and
any indexes containing them local and out of Git and release archives.

Adding Awta grows the translation memory. Keyword lookup still works, but
meaning search for that memory is disabled until all new entries have vectors.
If your permission covers sending the new English texts to Gemini, you can run
`python3 -I tools/parallel_vec.py --build` with your own `GEMINI_API_KEY`.
This may incur fees. Otherwise keep a separate clone for keyword-only imports.
