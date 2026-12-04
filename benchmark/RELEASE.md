# Publishing NotStated v1.0.0

Order matters: reserve the DOI first, so the DOI can go into the card, `CITATION.cff` and the paper before anything is uploaded. About 20 minutes.

## 1. Zenodo (DOI)

1. Sign in at https://zenodo.org (GitHub or ORCID login). Do **not** turn on the GitHub integration for this repository: it would archive the whole repo, not the benchmark.
2. **New upload** → **Reserve DOI**. Copy it (form `10.5281/zenodo.NNNNNNN`). Leave the draft open.
3. Put the DOI in place and rebuild (from the repo root):
   ```bash
   DOI=10.5281/zenodo.NNNNNNN
   sed -i.bak "s#10.5281/zenodo.TBD#$DOI#" benchmark/DATASET_CARD.md && rm benchmark/DATASET_CARD.md.bak
   printf 'doi: %s\n' "$DOI" >> CITATION.cff
   sed -i.bak "s#^\\\\def\\\\benchdoi{}#\\\\def\\\\benchdoi{$DOI}#" paper/main.tex && rm paper/main.tex.bak
   python3 -I benchmark/test_benchmark.py && python3 -I benchmark/build_release.py
   ```
   Then rebuild the paper PDFs (the review copy never shows the DOI) and commit.
4. Back in the Zenodo draft, upload `dist/notstated-v1.0.0.zip` and fill in:
   - Resource type: Dataset
   - Title: NotStated: A Benchmark for Unsupported Country Inference in ISO 20022 Address Structuring
   - Creators: Gopalsamy, Ashwin (add ORCID if you have one)
   - Description: the first two paragraphs of `benchmark/DATASET_CARD.md`
   - Version: 1.0.0; Publication date: the day you publish
   - Licence: Creative Commons Attribution 4.0 International (code inside is MIT; say so in Additional notes)
   - Keywords: large language models, information extraction, hallucination, abstention, ISO 20022, payments, benchmark
   - Related works: "Is supplemented by" → `https://github.com/ashwingopalsamy/address-fidelity` (URL); add "Is supplement to" → the arXiv DOI once the preprint is out (Zenodo lets you edit metadata after publishing without a new version)
5. **Publish.** A published file cannot be replaced, only versioned: check the zip first.

## 2. Hugging Face Datasets

```bash
pip install -U huggingface_hub
hf auth login                                   # write token from https://huggingface.co/settings/tokens
hf repo create notstated --repo-type dataset
hf upload ashwingopalsamy/notstated dist/hf . --repo-type dataset --commit-message "NotStated v1.0.0"
```

Then on the dataset page: check that the viewer shows the 8 configs, add the DOI badge to the card if you like, and create tag `v1.0.0` (Settings → or `hf repo tag create ashwingopalsamy/notstated v1.0.0 --repo-type dataset`).

## 3. GitHub

After the benchmark PR merges: tag `notstated-v1.0.0` on the merge commit and make a GitHub release with `dist/notstated-v1.0.0.zip` attached and links to the DOI and the Hugging Face page. `CITATION.cff` gives the repository a "Cite this repository" button.

## Later versions

Change the version in `build_release.py` (`VERSION`), `DATASET_CARD.md` (title, table, changelog), `CITATION.cff`; rebuild; on Zenodo use **New version** on the existing record (keeps a concept DOI that always points to the latest), and upload to the same Hugging Face repo with a new tag.
