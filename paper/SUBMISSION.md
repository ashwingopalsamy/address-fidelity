# Submission: arXiv preprint and venue

Checked 2 December 2026 against the official pages linked below. Dates marked TBA were not yet published.

## Venue: FinNLP 2027, direct submission, long paper

**Recommendation.** Submit to the [12th FinNLP workshop](https://sigfintech.github.io/finnlp2027/call-for-papers.html) as a **direct submission** (not via ARR), long paper. The workshop is co-located with ACL 2027 in Kyoto. ACL 2027 runs 17–22 August 2027, and the workshop is on 18 or 19 August.

**Why this venue:**
- **Fit.** The call names financial information extraction, regulation and compliance, and real-world systems from financial institutions. ISO 20022 address structuring sits squarely in that scope. The reviewers will know what a `Ctry` field is.
- **No ARR lottery.** Since October 2026, ARR guarantees review only to submissions that bring a "qualified service contributor" ([ARR CfP](https://aclrollingreview.org/cfp)). That person must have at least 3 papers at major \*CL venues or Findings, or 2 if they hold a PhD ([qualifications](https://aclrollingreview.org/qualifications)). Workshop, industry and demo papers do not count. A submission without one goes into a lottery, and if it is not drawn it is desk rejected. A single-author paper without that record risks the lottery on the ACL 2027 main/Findings route (ARR deadline 4 January 2027). FinNLP's direct track avoids this.
- **Archival.** Accepted papers go in the ACL Anthology by default.
- **arXiv is allowed during review.** The call says "arXiv pre-prints are permitted, provided the submission remains anonymous in content".

**Tradeoff.** A workshop paper carries less weight than ACL main or Findings, and FinNLP's 2027 dates are not out yet. If you already meet the ARR qualification yourself, the stronger play is ARR on 4 January 2027 with a commitment to ACL 2027. FinNLP also accepts ARR commitments, so the same reviews can fall back to it.

**Format (FinNLP 2027 call):**
- ACL template is mandatory.
- Long papers have up to 8 pages excluding references. Appendices are unlimited.
- Review is double-blind with no rebuttal. Remove names and affiliations, use an anonymised repository link, and strip PDF metadata.
- Deadlines are 11:59 pm AoE.
- The submission site, direct deadline, ARR commitment deadline, notification and camera-ready dates are all TBA. Recent FinNLP deadlines have fallen in spring, but that is not confirmed for 2027.
- Add a `Limitations` section in ACL style. ACL venues desk-reject without one. The current paper already has one.

**Conversion status: done.**
- `main.tex` uses the official ACL style (`acl.sty` from acl-org/acl-style-files, June 2026 commit, unmodified).
- Main content ends on page 5, well inside the 8-page limit, so no cuts are needed.
- `./scripts/paper_review.sh` builds the anonymised review PDF (line numbers, anonymous repository link, empty PDF author field) and fails if your name or GitHub appears in it.
- Before submitting, create the anonymous mirror at anonymous.4open.science/r/address-fidelity so the review link resolves.

**Considered and rejected:**
- NAACL 2027 Industry (deadline 13 Nov 2026) and EACL 2027 Industry (deadline 11 Sep 2026): both deadlines have passed.
- [COLING 2027 Industry](https://2027.coling-iccl.org/calls/industry_track/): due 7 Dec 2026, 6 pages, and it names finance. Five days is not enough to reformat and cut by half. The industry track also favours deployed systems over an evaluation study.

## arXiv

### Metadata

| Field | Value |
|---|---|
| Title | Confidence Fields Induce Unsupported Country Inference for Unplaceable Towns in LLM Address Structuring for ISO 20022 Payments |
| Authors | Ashwin Gopalsamy |
| Primary category | cs.CL |
| Cross-list | cs.AI |
| Comments | 8 pages, 2 figures, 7 tables. Data, analysis plan, code and all model outputs: https://github.com/ashwingopalsamy/address-fidelity |
| ACM class | I.2.7 |
| License | CC BY 4.0 (see below) |
| Report-no / Journal-ref | leave empty until accepted |

Abstract (plain text, macros expanded, 1,465 characters; arXiv's limit is 1,920):

```
Banks migrating to ISO 20022 must split legacy free-text party addresses into structured fields, and large language models (LLMs) are increasingly used for the task. We measure how four LLMs fill the country field when the address does not state it, separating wrong answers from answers that nothing in the input supports. On 336 real legal-entity addresses from the GLEIF register (drawn from 4,195 distinct addresses in 28 countries) with the country removed, three Claude models named a wrong country for at most 6.2% of a deliberately hard sample; reweighted to the full sample, the estimates are at most 1.4%, with conservative upper limits of up to 7.9%. Error rates are highest on town names that a gazetteer lists only under another country. On 108 invented towns, however, adding a per-field confidence score to the requested output raised the share given a country from 15-59% to 90-98% for the Claude models, and from 27% to 68% for Llama 3.1 8B. A free-text reason field did not reproduce this for the Claude models, and permitting a null confidence did not prevent it. On real addresses the same field mostly filled blanks with right answers; wrong answers rose by at most 2.7 percentage points, consistently across runs only for Haiku. The Claude models' stated confidence flagged most of these guesses; Llama's did not. We compare confidence cutoffs with an instruction not to guess, and release the data, analysis plan, code and every model answer.
```

If the numbers change, regenerate `paper/generated/macros.tex` and expand the abstract again.

### License: CC BY 4.0

- **Compatible with the venue.** The ACL Anthology publishes under CC BY 4.0, so the preprint and the final paper can share a license.
- **Consistent with the data.** It matches the GeoNames terms used in the paper and is compatible with the CC0 GLEIF data.
- **Irrevocable.** arXiv's license choice is permanent for each version. Of the options offered, only CC0 is more permissive.

### Build and upload

```bash
./scripts/arxiv_pack.sh     # writes paper/arxiv-source.tar.gz and test-compiles it like arXiv
```

**What the script does:**
- Builds with BibTeX.
- Ships `main.tex`, `main.bbl`, `refs.bib`, `acl.sty`, `acl_natbib.bst` and `generated/`.
- Recompiles the bundle in a clean directory with pdflatex only, then fails on any unresolved reference.

**Build result:**
- Verified on TeX Live 2023: 8 pages, with no undefined references. Every package used (newtx, inconsolata, fontawesome5, tcolorbox, pgfplots) ships with arXiv's TeX Live.
- arXiv offers TeX Live 2023 and 2025, with 2025 as the default. Either should work: the paper uses no `cleveref`, which is the package arXiv flags as broken on 2025.
- `main.tex` now starts with `\pdfoutput=1`, so arXiv uses pdflatex.
- When submitting, check the PDF that arXiv generates, especially the pgfplots figures.

**Timing.** Post the preprint before or alongside the FinNLP submission. Make sure the venue copy itself stays anonymous, and do not cite the preprint as your own in it.

## Endorsement

As a first-time cs.CL submitter you need one endorsement. arXiv [changed the rule on 21 January 2026](https://blog.arxiv.org/2026/01/21/attention-authors-updated-endorsement-policy): an institutional email alone no longer qualifies a new author. Automatic endorsement now needs both an institutional email and authorship of an earlier paper in the same domain. Otherwise an established arXiv author in the domain must endorse you ([endorsement help](https://info.arxiv.org/help/endorsement.html)).

Steps:
1. Create an arXiv account, start a new submission and choose cs.CL. arXiv then emails you a six-character **endorsement code** and a link.
2. Pick an endorser who has recent arXiv papers in cs (papers from 3 months to 5 years old count). On any arXiv abstract page, the link "Which authors of this paper are endorsers?" shows who qualifies.
   - Start with authors of the arXiv papers this paper cites, because the topic link is real: Tarannum et al. (arXiv:2601.18014, LLM name and address parsing), Ferguson et al. (arXiv:2602.12247, structured extraction), Wang et al. (arXiv:2601.07767, verbal confidence and abstention) and Zong et al. (arXiv:2604.03904).
   - Endorser status is not checked here. Confirm it on the abstract page.
   - A colleague or former co-author who publishes on arXiv is a better first ask than a stranger.
3. Email one person at a time. arXiv asks people not to mass-mail endorsers or email the same person repeatedly.
4. The endorser enters the code at https://arxiv.org/auth/endorse. Endorsement is not peer review, but arXiv expects the endorser to have seen the paper.

Also check two things:
- arXiv now limits each submitter to two submissions per calendar month.
- Its [holiday schedule](https://blog.arxiv.org/2026/11/25/holiday-announcement-schedule/) delays announcements in late December.

### Endorsement request email (template)

```
Subject: arXiv cs.CL endorsement request: LLM confidence fields and unsupported country inference in ISO 20022 addresses

Dear Dr <Surname>,

I read your paper <title> (arXiv:<id>). I'm writing because my work builds on the same question: <one line linking it, e.g. "when structured extraction fills a field the input does not support">.

I'm a payments engineer and an independent researcher, and this is my first arXiv submission. I'd be grateful if you would consider endorsing me for cs.CL.

The paper measures how LLMs fill the country field when structuring legacy payment addresses into ISO 20022. It uses 336 real GLEIF addresses with the country removed and 108 invented towns. The main finding is that asking for a per-field confidence score raises the share of invented towns given a country from 15-59% to 90-98% for three Claude models, and from 27% to 68% for Llama 3.1 8B. The analysis plan was committed before the runs. The data, code and every model answer are public.

Paper (PDF): https://github.com/ashwingopalsamy/address-fidelity/blob/main/paper/main.pdf
Repository: https://github.com/ashwingopalsamy/address-fidelity

If you are willing, my endorsement code is <CODE>, entered at https://arxiv.org/auth/endorse. If you'd rather not, no reply is needed, and thank you for reading this far.

Best regards,
Ashwin Gopalsamy
<affiliation or "Independent researcher"> · <link to site or LinkedIn>
```

Edit the "payments engineer" line to describe yourself accurately before sending.
