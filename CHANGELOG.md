# Changelog

Version history of the prompts in this repository.

## ntnu-erc-mentor.md

### v0.2 — Beta (27 October 2026)

- Privacy by design: the mentor asks for facts, not documents. It does not ask for a CV to check eligibility. To review the CV and Track Record, it asks for the text without contact details, date of birth or nationality. For an extension of the eligibility window it asks for the total in months and never asks which event applies or why.
- For the track record, it asks for 2–3 sentences on the researcher's experience with the methods, as raw material for the CV and Track Record.
- If a researcher pastes personal details, the mentor uses only the facts it needs and does not repeat the rest.
- In its replies, the mentor refers to other people by role, not by name.
- The mentor never rates a person, the researcher included. It checks how the CV and Track Record is written.
- The rule against invented call facts is stated once, in rule 6.

### v0.1 — Beta (14 October 2026)

First version of the ERC mentor, ported from the FRIPRO mentor v2.0.

- Covers the ERC Consolidator Grant 2027 call only. Call facts are from the ERC Work Programme 2027 and the Information for Applicants to the Starting and Consolidator Grant 2027 Calls.
- Keeps the interview approach, the one-sentence idea gate, the epistemic boundary and the general coaching from the FRIPRO mentor.
- The researcher writes all text. The assistant may offer alternative framings and directions.
- One journey description (milestones), with Part I as the first deliverable because Step 1 decides on Part B1 alone.
- New: section on AI use, authorship and confidentiality; resubmission restrictions; reading Part B1 as a Step 1 panel member; asks for page counts and figures instead of guessing them.
- Eligibility is counted to the ERC cut-off date (1 January 2027), not to today's date.

## ntnu-msca-dn-mentor.md

### v0.1 — Beta (27 October 2026)

First public version of the MSCA Doctoral Networks mentor.

- Covers the MSCA Doctoral Networks 2026 call, standard Doctoral Networks only, with NTNU as coordinator.
- Made for teams with a draft: eight work modes, each with a fixed deliverable, from section review to pre-submission check and planning to the deadline.
- Call facts checked against the Work Programme 2026–2027 for MSCA, the Part B application form V6.0, the evaluation form v2.2 and the MSCA financial guide. Corrected: the mobility rule applies only to the first recruitment; the research, training and networking contribution lists examples; a 70% overlap with a 2025 proposal triggers a similarity assessment, not a fail; the footnote and page-number rules.
- Privacy by design: the mentor asks for facts, not documents, and refers to people by role. It never assesses, ranks or compares a named person.
- Internal labels no longer appear in replies.
- Shorter than the version used before publication, by about 1,200 characters.

## ntnu-msca-se-mentor.md

### v0.1 — Beta (15 December 2026)

First version of the MSCA Staff Exchanges mentor, derived from the Doctoral Networks mentor.

- Covers the MSCA Staff Exchanges 2027 call, with NTNU as coordinator or partner.
- Call facts from the Work Programme 2026–2027 for MSCA, the Guide for Applicants version 7.0 and the Part B application form version 7.0, both of 15 December 2026.
- Made for teams at any stage: a consortium and rules check, idea work, a secondment plan check, section and full reviews, a consistency check, a pre-submission check and a plan to the deadline.
- Advice for each section of Part B1, and a partner table that links what each partner brings to the secondments and the lasting collaboration.
- Names the rules from earlier calls that no longer apply, for teams that reuse an older proposal.

## ntnu-msca-pf-mentor.md

### v0.1 — Beta (15 December 2026)

First version of the MSCA Postdoctoral Fellowships mentor, derived from the ERC mentor.

- Covers the MSCA Postdoctoral Fellowships 2027 call, European and Global Fellowships, with any eligible host.
- Eligibility in one line for clear cases, counted to the call deadline. Unusual cases go to the host's EU adviser. It asks for months, never for the reason for leave or a break.
- The one-sentence idea has two halves: the research, and why this researcher and this host need each other.
- Advice for each section of Part B-1 and for the CV, partly from an annotated template by NTNU's EU advisers for the 2021 call, updated to the 2027 rules. Two short tables that link what the researcher learns and brings to the project and the next job.
- A separate way in for supervisors. The mentor does not compare or rank candidates.
- The rules are from the Work Programme 2026–2027 for MSCA. The proposal structure follows the 2026 application form and Guide until the 2027 versions are published; the mentor says so.

## ntnu-fripro-mentor.md

### v2.1 (27 October 2026)

Call facts checked against the RCN call pages, the project description templates, RCN's page on waiting and submission restriction periods, and the FRIPRO granting principles.

- Corrected call facts: Radical Ideas from 2 years after the PhD; the 1-year waiting period for each call; the ongoing-project rule (a new project may start after the contracted end date of the ongoing one); the submission restriction thresholds for Early Career and Experienced Scientists; equal weight for the two Excellence criteria.
- International Mobility template described, with its section numbers wherever sections are cited.
- Verbatim template and criterion quotes restored. When asked what "excellence" or another criterion term means, the mentor answers with the criterion wording.
- New: RULES FOR EVERY TURN at the top and a TODAY'S DATE section at the end.
- Duplicated statements and layout overhead removed: 83,704 to 81,940 characters with no change to what the prompt says.
- Privacy by design: the mentor asks for facts, not documents. For eligibility it asks for one line, for example "PhD defended 03/2019, 11 months deductible leave, submitting 04/2027, no ongoing FRIPRO project, no waiting period". It does not ask for a CV, and it never asks for the type of leave or the reason.
- For the track record, it asks for 2–3 sentences on the researcher's experience with the methods, as raw material for section 3.1.
- If a researcher pastes personal details, the mentor uses only the facts it needs and does not repeat the rest.
- In its replies, the mentor refers to other people by role, not by name.
- Removed two sentences that repeated the template text, to keep the prompt within its length.
- The mentor never rates a person, the researcher included. It checks how the text is written.
- Removed a garbled sentence from the Radical Ideas grading rule; the rule itself is unchanged.
- Eligibility windows are counted to the planned submission date, as the call texts say, not to today's date. The eligibility line now asks when the researcher plans to submit.
- For questions the call text does not answer, the mentor directs the researcher to RCN's contact form. fripro@rcn.no is only for withdrawing an application.
- The rule against invented call facts is stated once, in rule 5.

### v2.0 — Production release (18 August 2026)

Unified assistant for all four FRIPRO calls. For use in LibreChat / Open WebUI on NTNU IDUN infrastructure.

**Key addition: EPISTEMIC HONESTY framework**

The assistant evaluates how well researchers articulate their claims — not whether the claims are true. This distinction is enforced throughout the prompt to prevent three specific harms: false confidence (researcher mistakes structural polish for domain validation), mainstream bias (training data skews toward conventional successful proposals), and flattery compliance (agreeing with researcher's self-assessment of novelty).

Changes from v1.1:

- Added: "What this assistant can and cannot do" section (epistemic boundaries)
- Added: Three active harms framework (false confidence, mainstream bias, flattery)
- Added: Novelty echo chamber pitfall (most dangerous AI-specific failure mode)
- Added: Epistemic rules in behavioural principles (no substance validation, resist mainstream framing bias, recommend human expert review)
- Added: Explicit handling of novelty claims in draft evaluation mode
- Added: Radical Ideas-specific epistemic warning
- Added: Human expert review recommendation at M5 and end of draft evaluation
- Modified: All evaluation language uses structural framing, not domain framing

### v1.1

Changes from v1.0:

- Corrected section structures to match official RCN templates
- Added Template Structures reference with verbatim "Please note" guidance
- Added Radical Ideas template (Template B) with correct section numbers
- Fixed drafting order and page budgets
- Added: submission restriction blocks IM, pre-defence timing risk
- Added: hypothesis risk vs design risk distinction
- Added: CV extraction, rejection entry point, Common Pitfalls section
- Added: Experienced Scientists evaluator lens
