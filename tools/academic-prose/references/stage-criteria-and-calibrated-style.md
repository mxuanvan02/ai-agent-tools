# Stage-by-Stage Manuscript Criteria, Multi-Perspective Lenses & Calibrated Style

Use this overview **before drafting, implementing, revising, or auditing any part of a manuscript**. It provides domain-agnostic criteria and reviewer lenses across every stage of a paper, grounded in four universal principles: **proportional claim strength, backward-traceable theoretical rigor, methodological integrity, and minimal, clean prose**.

---

## 1. Four Universal Pillars (Across All Disciplines & Manuscript Stages)

1. **Proportional Claim Calibration ("Write 4/10 Evidence as 4/10")**
   - Every claim—from Title and Abstract to Contributions and Conclusion—must match the exact strength of its supporting evidence. Do not inflate partial or conditional gains into universal superiority, and do not undercut valid findings with stacked defensive disclaimers.
   - Present achieved value alongside its validity conditions and trade-offs. Keep **proved results**, **descriptive observations**, and **out-of-scope questions** cleanly separated.

2. **Foundational Rigor & Backward-Traceability to Original Theory**
   - Every definition, assumption, mathematical step, derivation, model, and claim must rest on explicit theoretical foundations and be **verified back against the original primary source**—never cited secondhand or transferred across settings whose preconditions fail.
   - Enforce **three-way consistency** across **Original Theory ↔ Implementation/Code/Data ↔ Reported Claims** (not metadata-only citation checks or CSV-to-table checks alone). Separate what follows strictly from stated premises from what is a simplifying assumption, approximation, or design choice, and verify algorithmic/metric branches by boundary invariants rather than trusting empirical convergence curves.

3. **Methodological & Evidence Integrity**
   - Keep comparisons fair and commensurable: share explicit denominators, align baseline conditions, isolate the factor actually being attributed, and match statistical or analytical uncertainty to the true structure of the data.
   - State the exact boundary of every metric, model, and measurement (what is counted and what is excluded), and report negative results, limitations, or unfavorable regimes directly rather than burying them.

4. **Minimal Sufficiency & Linguistic Cleanliness**
   - **As concise as possible while complete and rigorous:** cut obvious commentary, textbook derivations, filler transitions, and cross-section repetition. Keep the main body focused on the core argument; move supporting proofs, extended tables, and secondary diagnostics to the Supplement or Appendix.
   - **Immaculate sentence craft:** one clear semantic axis per sentence, direct subject–verb syntax, zero AI boilerplate, zero colon-label lists disguised as prose, minimal parenthetical clutter, zero calque syntax, and zero leaked workflow or revision-log narration.

---

## 2. Stage-by-Stage Overview: Mandatory Perspectives & Core Criteria

Before starting or editing any stage, adopt its required perspectives and satisfy its core criteria:

| Manuscript Stage | Mandatory Perspectives | Core Criteria (Must Pass) |
| --- | --- | --- |
| **1. Framing, Title, Abstract & Introduction** | Handling Editor; Broad-Audience Reader | Match title, scope, and claims 1-to-1 with actual evidence strength ("4/10 stays 4/10"); open concisely from problem to core contribution and boundary; avoid inflated headline claims. |
| **2. Theoretical Background & Related Work** | Domain Specialist; Theoretical Referee | Synthesize by mechanism or research line rather than paper-by-paper summaries; **verify every borrowed concept, assumption, and theorem directly against its original source**; never inherit guarantees whose preconditions do not hold. |
| **3. Formalization, Math & Methodology** | Mathematical / Methodological Referee; Reproducibility Auditor | Keep definitions, symbols, and assumptions closed and unambiguous; prove formal claims step by step with verified foundational citations; audit every algorithm/metric decision branch (`if/else`, ties, censoring, edge cases) by boundary invariants rather than empirical curves; separate strict deductions from approximations or design choices; declare measurement and model boundaries before first use. |
| **4. Results, Discussion & Conclusion** | Evidence / Statistical Auditor; Handling Editor | Compare on shared denominators and fair conditions; report trade-offs, weak regimes, and uncertainty honestly; ensure every closing claim traces backward to both theory and evidence; keep prose lean without narrating tables row by row. |
| **5. Peer Review & Revision (R&R)** | Independent Blind Referee; Handling Editor | Lock manuscript version/hash before cross-checking; verify every critique against the artifact and original theory before conceding; run the **three-way claim-ledger audit** (`Claim ↔ Code/Data ↔ Primary Source`) on every new or revised claim; retract or narrow unsupported claims cleanly instead of patching them; propagate every substantive change consistently across the whole manuscript while keeping revision history out of the clean text. |

---

## 3. Mandatory Three-Way Verification Protocol (`Claim ↔ Code/Data ↔ Primary Source`)

Metadata-only citation checks (confirming a DOI exists) and table-to-CSV parity checks are **not sufficient** to catch policy-citation conflation, branch bugs masked by converging plots, or silent metric/denominator flaws. On every quantitative or theoretical manuscript (and after every revision pass), enforce three concrete checks:

1. **Primary-Source Policy & Assumption Match:** For every cited theorem, bound, or algorithm, verify directly against the **primary paper** (i) the exact policy/model class name and definition, (ii) every required assumption, and (iii) structural scope (e.g., single- vs. multi-constraint). Never attach an algorithm from one paper to a theorem proved for a different policy class in another.
2. **Code-Branch & Boundary-Invariant Audit:** Never treat a converging plot as proof that an implementation obeys a theorem (*empirical-convergence masking*). Inspect every `if/else`, tie-break, fallback, and event-termination branch with minimal boundary counterexamples (e.g., exact budget fit, $\Delta = 0$ or integer ratios, zero-delay events, undetected returns, horizon censoring, and excluded resource overheads).
3. **Version-Locked Claim-by-Claim Ledger:** Pin the exact manuscript version (path and hash) before auditing. Map every substantive claim across five columns—`Location` | `Manuscript Claim` | `Code/Data Evidence (file & line)` | `Primary-Source / Proof Check` | `Verdict (PASS / QUALIFY / FIX / RETRACT)`—and audit every claim added during revision from scratch.

---

## 4. Domain-Agnostic Calibration Patterns (Before → After)

| Defect Class | Uncalibrated Prose (Avoid) | Calibrated, Clean Prose (Target) |
| --- | --- | --- |
| **Overstated claim force** | "Our framework decisively solves X and establishes universal superiority across all settings." | "Under the tested conditions, the method improves Y relative to comparable baselines while trading off Z; performance outside this regime remains untested." |
| **Unverified theoretical borrowing** | "By [Cited Work], our procedure is guaranteed to achieve optimal performance." | "The cited guarantee holds under [original precondition A]; because our setting relaxes A, we derive a direct bound for [actual proved property B] under explicit assumptions (1)–(3)." |
| **Hidden approximation** | "The score measures the exact expected gain of each action." | "The score is a bounded design approximation of expected gain; its simplifying assumptions are stated in Section III and tested empirically in Section V." |
| **Unbounded measurement claim** | "The approach reduces total operational cost by 35%." | "Under the stated accounting model, component-level cost drops by 35%; excluded system overheads are listed in Section III." |
| **Bloated / noisy prose** | "It is important to carefully note that, in order to comprehensively address this crucial aspect, we conduct a thorough and rigorous evaluation which clearly demonstrates..." | "We evaluate [target property] under [condition]; Table II reports the resulting trade-off." |

---

## 5. Six-Question Pre-Draft & Pre-Delivery Check

Apply to **any** section before writing or finalizing:

1. **Proportionality:** Does every claim match the true strength of the evidence—neither overstated nor buried in defensive caveats?
2. **Three-way traceability:** Does every claim trace cleanly across **Manuscript ↔ Code/Data branches ↔ Original primary sources** (not just DOI existence or converging plots)?
3. **Strict separation:** Are proved results, approximations/heuristics, descriptive observations, and out-of-scope items clearly distinguished?
4. **Fairness & boundaries:** Are comparators commensurable (same denominator/conditions) and are measurement/model boundaries explicitly stated?
5. **Minimal sufficiency:** Can any sentence, derivation, or repetition be shortened or moved to the Appendix without losing rigor?
6. **Sentence cleanliness:** Is every sentence crisp, direct, free of AI clichés, calque phrasing, cluttered parentheses, and internal drafting artifacts?
