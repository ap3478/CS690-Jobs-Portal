# Compliance sources: official texts behind the GDPR rules

**Purpose.** No legal review was done for this project (A-9). Every compliance rule in `AG-4.md`, `S-9.md` and `architecture.md` therefore cites a publicly available official source listed here. Sources were read on 2026-11-15. "UK GDPR" means the retained Regulation (EU) 2016/679 as amended in UK law, published on legislation.gov.uk; "EU GDPR" means Regulation (EU) 2016/679 on EUR-Lex.

**How to use it.** A rule that cites a source must not go further than the source says. Where the source was not read in full, the row says so; check it again before the final report. ICO recruitment and erasure guidance is marked "under review" because of the Data (Use and Access) Act 2025 (DUAA), so re-check those pages before the report.

## 1. Sources

| ID | Source | URL | What it supports |
| --- | --- | --- | --- |
| L-1 | EU GDPR, Regulation (EU) 2016/679 (EUR-Lex) | https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R0679 | EU rules; Recitals 43, 51, 71 |
| L-2 | UK GDPR, per-article pages (legislation.gov.uk) | https://www.legislation.gov.uk/eur/2016/679/contents | UK rules, including DUAA amendments |
| L-3 | Data Protection Act 2018, Schedule 1 | https://www.legislation.gov.uk/ukpga/2018/12/schedule/1 | UK conditions for special-category and criminal-offence data; appropriate policy document |
| L-4 | Data (Use and Access) Act 2025, s.80 | https://www.legislation.gov.uk/ukpga/2025/18/section/80 | UK automated decision-making (Arts 22A–22D), in force 5.2.2026 |
| G-1 | EDPB Guidelines 05/2020 on consent, v1.1 | https://www.edpb.europa.eu/our-work-tools/our-documents/guidelines/guidelines-052020-consent-under-regulation-2016679_en | Consent is not suitable for employees (para 21) |
| G-2 | ICO, legitimate interests | https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/legitimate-interests/what-is-the-legitimate-interests-basis/ | Three-part test |
| G-3 | ICO, right to erasure | https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/individual-rights/right-to-erasure/ | Erasure time limit |
| G-4 | ICO, international transfers | https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/international-transfers/ | UK IDTA, UK Addendum, UK Extension to the DPF |
| G-5 | ICO, recruitment and selection | https://ico.org.uk/for-organisations/employment/recruitment-and-selection/ | Sensitive data in recruitment (guidance under review) |
| G-6 | European Commission, EU-US data transfers | https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/eu-us-data-transfers_en | EU-US Data Privacy Framework, Decision (EU) 2023/1795 |
| G-7 | European Commission, standard contractual clauses | https://commission.europa.eu/law/law-topic/data-protection/international-dimension-data-protection/standard-contractual-clauses-scc_en | EU SCCs, Decision (EU) 2021/914 |

## 2. What each source says, as used here

| Topic | EU | UK | Quote (short) | Used in |
| --- | --- | --- | --- | --- |
| Who is covered | Art 3(1), L-1 | Art 3(1), L-2 | "in the context of the activities of an establishment of a controller or a processor in the United Kingdom" (UK wording; the EU text says "in the Union") | AG-4 R1 |
| Lawful basis | Art 6(1)(f), L-1 | Art 6(1)(f), L-2 | "necessary for the purposes of the legitimate interests pursued by the controller or by a third party" | AG-4 R2 |
| Legitimate interests test | — | G-2 | "Purpose test", "Necessity test", "Balancing test"; "satisfy all three parts of the test before you start" | AG-4 R2, D4 |
| Not consent | Recital 43, L-1; G-1 para 21 | (same reasoning; G-1 is EU guidance) | Recital 43: "where there is a clear imbalance between the data subject and the controller"; G-1: "An imbalance of power also occurs in the employment context." | AG-4 R2 |
| UK recognised legitimate interests | — | Art 6(1)(ea), L-2 (added by DUAA) | Exists, but its listed purposes do not cover recruitment, so it is not used | AG-4 R2 |
| Privacy notice contents | Art 13, L-1 | Art 13, L-2 | 13(1)(a) "the identity and the contact details of the controller"; (c) purposes and "legal basis"; (d) the legitimate interests; (e) "recipients"; 13(2)(a) "the period for which the personal data will be stored"; 13(2)(f) "the existence of automated decision-making" | AG-4 R3 |
| Data minimisation | Art 5(1)(c), L-1 | Art 5(1)(c), L-2 | "adequate, relevant and limited to what is necessary in relation to the purposes" | AG-4 R4, R6 |
| By design | Art 25(1), L-1 | Art 25(1), L-2 | "appropriate technical and organisational measures, such as pseudonymisation" | AG-4 R4 |
| Special categories | Art 9(1), L-1 (not re-read; same list as UK) | Art 9(1), L-2 | "racial or ethnic origin, political opinions" … (religious or philosophical beliefs, trade union membership, genetic data, biometric data for unique identification, health, sex life or sexual orientation) | AG-4 R5 |
| UK special-category condition | — | DPA 2018 Sch 1 para 1(1), L-3 | "necessary for the purposes of performing or exercising obligations or rights … in connection with employment"; needs an appropriate policy document | AG-4 D5 |
| Appropriate policy document | — | DPA 2018 Sch 1 para 39, L-3 | must explain compliance with "the principles in Article 5" and "policies as regards the retention and erasure of personal data" | AG-4 D5 |
| Criminal-offence data | Art 10, L-1 | Art 10, L-2 | "shall be carried out only under the control of official authority" (or when authorised by law; UK via DPA 2018 Sch 1) | AG-4 R5 |
| Photographs | Recital 51, L-1 | — | "should not systematically be considered to be processing of special categories of personal data" | AG-4 R6 |
| Biometric data | Art 4(14), L-1 | Art 4(14), L-2 | "resulting from specific technical processing relating to the physical, physiological or behavioural characteristics" | AG-4 R6 |
| Automated decisions (EU) | Art 22(1), L-1; Recital 71 (mentions "e-recruiting practices without any human intervention"; re-check wording) | — | A person has the right not to be subject to a decision based solely on automated processing with legal or similarly significant effects | architecture R7, AG-4 R9 |
| Automated decisions (UK) | — | Arts 22A–22D, L-2; in force 5.2.2026 per L-4 | 22A: solely automated if "there is no meaningful human involvement"; 22B: significant decisions based on Art 9(1) data may not be solely automated unless conditions are met; 22C: safeguards (information, representations, human intervention, contest) | architecture R7, AG-4 R9 |
| Retention | Art 5(1)(e), L-1 | Art 5(1)(e), L-2 | storage limitation; the period must be stated in the notice (Art 13(2)(a)) | AG-4 R7 |
| Erasure | Art 17(1), L-1 | Art 17(1), L-2; G-3 | G-3: "without undue delay and at the latest within one month" | S-9, AG-9 |
| Processor contract | Art 28(3), L-1 | Art 28(3), L-2 | "Processing by a processor shall be governed by a contract or other legal act" | AG-4 R8, D6 |
| DPIA | Art 35(1), L-1 | Art 35(1), L-2 | "using new technologies … likely to result in a high risk to the rights and freedoms of natural persons" | AG-4 D6 |
| EU → US transfers | Arts 45, 46(2)(c), L-1; G-6; G-7 | — | G-6: data "can flow freely from the EU to companies in the United States that participate in the Data Privacy Framework" (Decision 2023/1795); G-7: SCCs issued "On 4 June 2021" (Decision 2021/914) | AG-4 R8, `offices.transfer_basis` |
| UK → US transfers | — | Art 46(2)(c), (d), L-2; G-4 | Clauses set by UK regulations (IDTA) or the UK Addendum to EU SCCs; the UK Extension to the DPF | AG-4 R8 |
| Employment-specific rules | Art 88, L-1 (not re-read) | Omitted in UK law since 31.12.2020 | EU Member States may add employment rules (for example works-council rules) | AG-4 D7 |

## 3. Not verified yet
- EU Art 9(1), Art 12(3), Art 44–46 and Art 88(1) wording on EUR-Lex (UK wording was read instead).
- UK Art 12A (time limits after the DUAA).
- The date the UK Extension to the DPF took effect (not stated on G-4).
- ICO recruitment sub-pages on retention, lawful basis and automated decisions (G-5 is under review).
