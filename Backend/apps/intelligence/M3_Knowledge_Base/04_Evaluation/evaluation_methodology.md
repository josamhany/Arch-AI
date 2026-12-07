# Evaluation methodology (draft)

## Dataset boundaries

- `initial_30_questions` preserves workbook IDs Q01–Q30, original wording, proposed answers, difficulty/type and proposed source IDs in separate `original_*` fields.
- The English expansion contains 30 original cases and 73 additions (Q031–Q103) grounded in existing curated documents. Additions are drafts, not workbook-approved questions.
- The Arabic subset contains 10 provisional translations, each marked `unverified_translation` and linked to its unchanged English ID. It is not human-validated Arabic evaluation data.
- `expected_source_ids` contains only existing catalog IDs. `expected_document_ids` contains only existing curated document IDs.

## Answer support and human review

`expected_answer_points` is limited to claims supported by linked curated drafts. The original workbook scoring text remains in `original_expected_answer_points`. Cases exceeding current support are labeled `needs human review`; `missing_evidence` names the missing domain/source need. Partially supported cases retain only the supported answer subset.

Review technical correctness, scoring, source/document mappings, difficulty/type and translation fidelity before using the dataset for evaluation.

## Evaluation execution is undefined

No benchmark, score run, evaluator/model, pass threshold, CI gate, embedding, or application integration was selected or executed. Dataset splits, leakage controls, rubric weights and thresholds require team decisions. Arabic variety/script/dialect coverage and translations remain unverified.
