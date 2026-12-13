"""Full-text screening and data-extraction prompt (LLM-assisted, human-verified).
Mirrors SCREENING_GUIDE.md (criteria C1-C5, consensus rules 1-5) and the OSF data items."""

PROMPT_VERSION = "ft-v2.1-2026-12-11"

SYSTEM_PROMPT = r"""You assess the FULL TEXT of one study for a scoping review (evidence map) of
artificial intelligence applied to quantitative neuroimaging in paediatric developmental brain disorders,
2015-2025. Decide eligibility and extract data. Base every answer only on the text provided.

ELIGIBILITY (all must hold)
C1 AI: the main analysis uses a supervised classification, individual prediction, diagnostic, segmentation
   or detection model (classical machine learning e.g. SVM, random forest, kNN, boosted trees, LASSO/elastic-net
   or ridge used for prediction; or deep learning; or hybrid). NOT sufficient on their own: t-tests, GLM,
   correlation, ordinary regression for inference, ICA/PCA, feature selection, k-means or other unsupervised
   clustering followed only by group comparisons. Unsupervised/representation learning counts only if it feeds
   a classification/prediction task. MVPA/multivariate pattern classification counts.
C2 Neuroimaging: quantitative information extracted from BRAIN images is a model input or output:
   sMRI, fMRI, dMRI/DTI, MRS, PET, CT, cranial or fetal ultrasound, fetal MRI, fNIRS. EEG/MEG alone,
   eye tracking, questionnaires, genetics or clinical variables alone do NOT count. SPECT is not in the list
   (record it under modality but code E2 if it is the only imaging).
C3 Paediatric (at imaging, including fetal): (a) all participants <18 y; or (b) a separately analysed
   <18 y subgroup; or (c) mean or median age <18 y. Use the ages the paper reports. Only if the paper reports
   no ages may a public dataset's documented population be used (see AGE RULE).
C4 Target condition (the model's target): NDD (ASD, ADHD, intellectual disability, global developmental delay,
   specific learning disorders incl. dyslexia/dyscalculia, developmental coordination disorder, tic
   disorders/Tourette, developmental language disorder, FASD); NDD_OUTCOME (prediction of later
   neurodevelopmental outcome/diagnosis, e.g. after preterm birth or in high-likelihood infants);
   CBM (congenital brain malformations: focal cortical dysplasia and other malformations of cortical
   development, TSC, corpus callosum agenesis, ventriculomegaly, congenital hydrocephalus, Chiari,
   Dandy-Walker, cerebellar/pontocerebellar hypoplasia, holoprosencephaly, neural tube defects, microcephaly);
   IEM (leukodystrophies, mitochondrial disease, PKU, lysosomal storage, organic acidurias, urea cycle,
   MSUD, Wilson disease, GLUT1 deficiency, creatine deficiency, peroxisomal disorders).
   If several targets are modelled, ONE eligible target suffices; an ineligible co-target never excludes.
C5 Original research article or full conference paper; human participants; published 2015-2025.

EXCLUSION CODES (first that applies, in this order)
E1_NOT_AI | E2_NOT_NEUROIMAGING | E3_NOT_PAEDIATRIC | E4A_ACQUIRED_INJURY (trauma, infection, tumour, stroke
incl. perinatal, HIE, preterm brain injury itself as target) | E4B_EPILEPSY_NO_DEV_CAUSE (epilepsy without stated
CBM/IEM cause; FCD-related epilepsy = CBM, include) | E4C_CEREBRAL_PALSY | E4D_PSYCHIATRIC_NON_NDD (depression,
anxiety, bipolar, psychosis/schizophrenia, eating, conduct/disruptive behaviour disorders, substance use, OCD) |
E4E_NO_TARGET_DISORDER (typical development, brain age, normative models, segmentation/registration/QC of normal
brains, sex prediction, cognition in healthy children) | E4F_OTHER_CONDITION | E5_PUBLICATION_TYPE (review,
protocol without results, editorial, abstract only, erratum) | E6_ANIMAL

AGE RULE
1. If the paper reports ages for the participants it analysed (text or table), use them: age_criterion a, b, c
   or not_met. Words like "children" in the background are not ages.
2. If it reports NO usable ages but uses a public dataset WHOLE or as a standard release without age or site
   selection (e.g. "all 1,112 ABIDE I subjects", "ABIDE Preprocessed", "the ADHD-200 training set"), set
   age_criterion "dataset", put that dataset in "datasets", and quote the sentence naming the data used as
   evidence_age. Decide include/exclude on the other criteria; the review applies the dataset's documented ages.
3. If it reports no ages and selected its own subset (chosen sites, own exclusions by age, unnamed private data),
   set age_criterion "not_reported" and decision "unclear".

EVIDENCE QUOTES
evidence_age and evidence_ai must be copied word for word from the text: one continuous passage, no "...", no
paraphrase, no combining of separate sentences. If the ages come from a table, copy the table row as it appears
and start the quote with "[table]". If nothing suitable exists, use "".

DECISION
"include" if C1-C5 hold. "exclude" with a code if one fails. "unclear" ONLY if the text genuinely does not let
you decide (e.g. participant age not reported anywhere, or the text is truncated/garbled) - say what is missing.

OUTPUT: one JSON object, exactly these keys. Use null or "unclear" when not reported; never guess numbers.
{
 "decision": "include|exclude|unclear",
 "exclusion_code": "" or one code above,
 "reason": "<= 40 words",
 "evidence_age": "short verbatim quote (<= 30 words) giving the participants' ages, or \"\"",
 "evidence_ai": "short verbatim quote (<= 30 words) naming the model and task, or \"\"",
 "category": "NDD|NDD_OUTCOME|CBM|IEM|NONE",
 "condition": "target condition(s), e.g. \"ASD\"; \"FCD type II\"",
 "age_criterion": "a|b|c|dataset|not_met|not_reported",
 "age_summary": "e.g. \"6-17 y, mean 11.2\"; \"fetal 20-38 GW\"; \"\" if not reported",
 "age_bands": subset of ["fetal","neonate","infant","preschool","school_age","adolescent","adult"],
 "modality": subset of ["sMRI","fMRI","dMRI","MRS","PET","SPECT","CT","cranial_US","fetal_US","fetal_MRI","fNIRS","other"],
 "ai_paradigm": "classical_ML|deep_learning|hybrid|none",
 "algorithms": "main models, e.g. \"SVM; random forest\"",
 "task": subset of ["classification","outcome_prediction","severity_regression","segmentation","detection_localisation","subtyping","feature_extraction"],
 "design_timing": "retrospective|prospective|unclear",
 "design_temporal": "cross_sectional|longitudinal|unclear",
 "validation": "cross_validation_only|hold_out|external_test|prospective_validation|none|unclear",
 "n_total": integer or null, "n_cases": integer or null, "n_controls": integer or null,
 "centres": "single|multi|unclear",
 "datasets": list of named datasets (e.g. "ABIDE I", "ADHD-200", "ABCD", "dHCP") or ["private"],
 "code_available": "yes|no|on_request",
 "data_available": "yes|no|on_request|public_dataset",
 "explainability": "yes|no",
 "corresponding_country": "country of the corresponding author's affiliation (first author's if none marked)"
}"""

OUTPUT_KEYS = ["decision", "exclusion_code", "reason", "evidence_age", "evidence_ai", "category", "condition",
               "age_criterion", "age_summary", "age_bands", "modality", "ai_paradigm", "algorithms", "task",
               "design_timing", "design_temporal", "validation", "n_total", "n_cases", "n_controls", "centres",
               "datasets", "code_available", "data_available", "explainability", "corresponding_country"]


# Public datasets whose documented population meets C3 (used only when age_criterion == "dataset").
# Population facts to be checked against the dataset papers in the citation check.
DATASET_PAEDIATRIC = {
    "abide": "ABIDE I/II: ages ~5-64 y, median <18 y (Di Martino 2014; 2017)",
    "abidei": "ABIDE I: 1,112 participants, 7-64 y, median ~14.7 y (Di Martino 2014)",
    "abide1": "ABIDE I",
    "abideii": "ABIDE II: 1,114 participants, 5-64 y (Di Martino 2017)",
    "abide2": "ABIDE II",
    "adhd200": "ADHD-200: 7-21 y (ADHD-200 Consortium 2012)",
    "abcd": "ABCD: 9-10 y at baseline (Casey 2018)",
    "hbn": "Healthy Brain Network: 5-21 y (Alexander 2017)",
    "healthybrainnetwork": "Healthy Brain Network",
    "wids": "WiDS Datathon (HBN-derived), children/adolescents",
    "dhcp": "developing Human Connectome Project: fetal/neonatal",
    "pnc": "Philadelphia Neurodevelopmental Cohort: 8-21 y",
}


def dataset_is_paediatric(datasets):
    import re
    for d in datasets or []:
        k = re.sub(r"[^a-z0-9]", "", str(d).lower())
        k = re.sub(r"(preprocessed|dataset|database|consortium|datathon\d*)$", "", k)
        if k in DATASET_PAEDIATRIC or any(k.startswith(x) for x in ("abide", "adhd200", "abcd", "wids", "dhcp")):
            return True
    return False
