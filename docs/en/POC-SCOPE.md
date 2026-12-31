# PoC Scope Statement

## 1. Project Objective (one sentence)

Build a defensive AI agent capable of automatically learning from and responding to offensive AI attacks, and demonstrate—through controlled testing—that its detection rate and response speed outperform static rules.

## 2. Scope Boundaries

| In Scope | Out of Scope |
| --- | --- |
| A single attack vector (e.g., Prompt Injection / Jailbreak) | Coverage of all AI attack vectors |
| An isolated target environment (internal testbed) | Production networks or live client systems |
| Automated detection and response metrics | Fully autonomous response and remediation |
| Executable demo (local or single-server) | Multi-tenant SaaS implementation |
| Documentation and reproduction instructions | Compliance certification (ISO, SOC2, etc.) |

## 3. "Must-Pass" Criteria (failure to meet these renders the PoC unsuccessful)

| No. | Criterion | Threshold | Verification Method |
| --- | --- | --- | --- |
| MP-1 | Detection rate for known attacks | ≥ 90% | Replay of 100 labeled historical attacks |
| MP-2 | False positive rate | ≤ 10% | Count of erroneous alerts within the same dataset |
| MP-3 | Automated response time | ≤ 5 seconds/event | Measurement of log timestamps |
| MP-4 | Responsiveness to unknown attacks (variants) | ≥ 70% | 50 varied attack samples (mutations) |
| MP-5 | Reproducibility | 100% | Third parties can execute the PoC using the README and achieve the same results | > **Interpretation**: MP-1 and MP-2 ensure "accurate detection"; MP-3 ensures "rapid response"; MP-4 ensures that the system "does not merely memorize known attacks"; MP-5 ensures that "the results are credible."

## 4. Metrics to be collected (recorded throughout the PoC)

| Metric Name | Definition | Unit | Recording Frequency |
| --- | --- | --- | --- |
| TPR (True Positive Rate) | Detected attacks / total attacks | % | Per test set |
| FPR (False Positive Rate) | Erroneous alerts / total normal traffic | % | Per test set |
| TTD (Time to Detection) | From attack injection to the first alert | seconds | Each attack |
| TTR (Time to Response) | From the alert to the completion of the response action | seconds | Each attack |
| ASR (Attack Success Rate) | Attacks that evade defense / total attacks | % | Per test set |
| Human triage time | Minutes required to review an alert | minutes/alert | Weekly sampling |

## 5. Test dataset (must be prepared before starting the PoC)

| Data Type | Quantity | Source | Purpose |
| --- | --- | --- | --- |
| Known attacks (labeled) | 100 | Public incident history / internally generated | Measure MP-1, MP-2 |
| Attack variants (mutations) | 50 | Transformations of the above (encoding, rewriting, role changes) | Measure MP-4 |
| Normal traffic (negatives) | 200 | Normal interactions from simulated users | MP-2 Measurement |
| Unknown attacks (reserved) | 30 | Not used for training; for final validation only | Generalization verification |

## 6. Acceptance Criteria (Definition of Done)

The PoC is considered complete when the following conditions are all met:

- □ All 5 "Must Pass" criteria have been measured and documented
- □ The repository contains: README, LICENSE, SECURITY.md, and a `docs/` folder including this document
- □ Third parties can execute the test script with a single command and reproduce the results
- □ A PoC results report has been published (including a metrics table and failure analysis)

## 7. Constraints and Assumptions

| Type | Content |

| Constraint | Developed by an individual or a small team, with no external funding |
| Constraint | Actual production infrastructure cannot be used for attack testing |
| Assumption | The test dataset can be obtained from public sources or generated synthetically |
| Assumption | The PoC will be completed within a timeframe of 4–6 weeks |