**English** | [简体中文](README.zh-CN.md)

# Measurement and Institutions of Reference Frames in Artificial Intelligence

**Yugui Yu** (YYG Strategy Lab)

Thirteenth paper of the [human-referential fitting theory](https://github.com/yuyuguilab/practice-fitting-theory) program. Earlier papers showed that a claim about an AI system holds relative to a reference and that the reference must be declared. This paper asks how far a reference declaration must go to count as one, who verifies it, and who bears the burden of explanation when it is missing or false. It distinguishes two kinds of reference and prescribes one kind of declaration for each:

- **Two kinds of reference** — a reference drawn from a population is sampled and must carry a sampling declaration: population, recruitment channel or sampling frame, number of people, weighting and quotas, limitations. A reference that draws on no one, such as a laboratory constitution, a model specification, or a constructed reference person in law, is not set by sampling; to be set it must be authorized, and it must carry an authorization declaration: who wrote it, which party outside the author authorized this author and through what procedure, the scope of the authorization, and who determines it in a dispute.
- **Measurement** — methods for obtaining *relative to whom* are classified, as a preliminary classification, by four population sources; the forms of representation are five on the sampled side and one on the authorized side. Borrowing results from rate standardization in epidemiology, readings after the reference is changed move at three layers: levels move, ranks are largely kept, and classifications that cross a line change.
- **Coding** — of 36 developer documents, 32 contain a human reference group, and in the best-described group of each the population is stated in 29, the channel in 20, and all five items in 1; the counts are to be read as upper bounds. Of 12 benchmark documents, 5 report no human and model results that could be compared; of the other seven, 2 report both on the same items, 4 on only part of the item set, and 1 on different sets of items.
- **Institutions** — twelve kinds of institutional arrangement, one of them still a proposal, are put through four questions (decision, record, verification, and contest together with burden) and show three gaps. Among the arrangements examined, a reference becomes an object of verification through a verifier that is independent of the declarant and is authorized to determine it by a party outside the declarant; it becomes an object of contest as well when an objection to it is determined by a party independent of the verifier. The United Kingdom's Automated Vehicles Act 2024 sets this out most completely.
- **Proposal** — the contents of the two declarations, verification that starts from limited assurance, a light burden of proof together with standing to object for those affected, and two escalation clauses. Part of the proposal already has parties that carry it within existing institutions: the disclosure standards of the American Association for Public Opinion Research state what is to be disclosed, and its Transparency Initiative states who verifies the disclosure and how appeals are handled.
- **Falsification clauses** — eight clauses and two tests (an intervention and an experiment) state the conditions under which the paper's claims, or their premises, fail.

## Build

```bash
tectonic paper_zh.tex   # Chinese edition (Fandol fonts fetched on first run)
tectonic paper.tex      # English edition
```

Requires [tectonic](https://tectonic-typesetting.dev/). The first run downloads the CTAN bundle over the network; later builds work offline with `tectonic --only-cached`.

## Contents

- `paper_zh.tex` / `paper_zh.pdf` — Chinese edition
- `paper.tex` / `paper.pdf` — English edition
- `references.bib` — bibliography of the Chinese edition (155 entries, numbered by first citation)
- `references_en.bib` — bibliography of the English edition (the same 155 entries; Chinese-language entries romanized, with English titles)
- `analysis/` — coding materials:
  - `codebook.md` — the coding manual (five items)
  - `coding_results.tsv`, `coding_quotes.tsv` — final codes of the 36 developer documents, with a verbatim quotation and a locator for every item marked as stated
  - `coding_comparison.tsv`, `kappa.json` — cell-by-cell comparison of the first coding with the recodings, and the agreement statistics
  - `adjudication.json` — the written adjudication rules, every change, the two first-round changes withdrawn, and the borderline cells kept
  - `coding/input/` — the first coding, the blind recoding of the nine sampled documents, and the end-to-end recodings of the four longest documents, as delivered
  - `teacher_results.tsv`, `teacher_quotes.tsv`, `teacher_adjudication.json` — the same for the 12 benchmark documents, with the record of how the candidate list of 15 was settled
  - `quotations.tsv` — every English quotation in the paper with the source it was matched in
  - `build_coding.py`, `build_teacher.py` — rebuild the tables and the macros from the input files

## Cite

Yugui Yu. *Measurement and Institutions of Reference Frames in Artificial Intelligence*. Zenodo, v1.0.0. doi:[10.5281/zenodo.25743647](https://doi.org/10.5281/zenodo.25743647) (concept DOI; resolves to the latest version)

```bibtex
@article{yu2026referenceframes,
  author  = {Yugui Yu},
  title   = {Measurement and Institutions of Reference Frames in Artificial Intelligence},
  journal = {Zenodo},
  year    = {2026},
  version = {v1.0.0},
  doi     = {10.5281/zenodo.25743647},
  url     = {https://doi.org/10.5281/zenodo.25743647}
}
```

## License

CC BY 4.0. Author: Yugui Yu (YYG Strategy Lab).
