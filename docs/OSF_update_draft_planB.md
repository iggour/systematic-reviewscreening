# OSF update draft (plan B) - to submit via OSF "Update"

**Justification (for the update):**
After the 20-paper pilot (LLM vs independent human: decision agreement 19/20, kappa 0.89; no record kept by the human was excluded by the LLM), the human-verification scheme was specified as follows. All eligibility decisions are verified by a human; extracted data items are verified field by field on a random 20% sample of included studies, and field-level agreement is reported. Analysis rule added: when a study reports no participant ages but uses a whole public dataset (e.g. ABIDE, ADHD-200, ABCD), age eligibility follows the dataset's documented age distribution; these studies are removed in a sensitivity analysis.

**Fields to edit:**
- Screening step 4 / full-text: "...LLM-assisted (DeepSeek, prompt ft-v2.1); every unclear record and every include decision verified by a human reviewer against verbatim evidence quotes; 20% random sample of LLM excludes re-checked (seed 20261211)."
- Data extraction procedure: "Data items extracted by the LLM; a random 20% of included studies verified field by field by a human reviewer, with field-level agreement reported; all disagreements resolved by discussion. 20% duplicate independent extraction retained as registered."
- Eligibility (age): add the dataset-age rule and the sensitivity analysis above.
