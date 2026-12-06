# Part 1: form 283 field extraction

Reads a National Insurance form 283 (PDF or image, filled in Hebrew or English) and returns its fields as JSON, with a status and the source of every field. Design decisions: [docs/DECISIONS.md, Part 1](../docs/DECISIONS.md#part-1-form-extraction).

Setup (uv, `.env`) and tests are in the [repository README](../README.md). Run the commands below from the repository root.

```bash
uv run python -m streamlit run part1_form_extraction/app.py
```

Upload a PDF or image. The left panel shows every field with its status and the JSON (with a download button). Click a field to frame where it came from on the page.

```mermaid
flowchart LR
    upload[PDF or image] --> ocr[Document Intelligence<br/>prebuilt-layout, page 1]
    upload --> image[Page image]
    ocr --> checkboxes[Ticked boxes<br/>paired with labels by position]
    ocr --> gpt[GPT-4o structured output]
    image --> gpt
    checkboxes --> gpt
    gpt --> zeros[Restore printed phone zeros]
    zeros --> validation[Validation]
    ocr --> validation
    validation --> ui[Streamlit: JSON, status per field,<br/>source frame on the page]
```

## How it works

1. Document Intelligence reads the first page: text in reading order, every word with its position and confidence, and every checkbox.
2. GPT-4o gets the OCR text, the page image, the labels of the ticked boxes and the words the OCR was unsure of. It fills the assignment's JSON schema through structured output, copying values as written and leaving missing fields empty.
3. Validation gives every field a status (`ok`, `missing`, `warning` or `error`) with its reasons:
   - **Format rules:** Israeli ID check digit, mobile and landline patterns, 7-digit postal code, real calendar dates not in the future, 24-hour time.
   - **Cross-field logic:** birth, injury, filling and clinic receipt dates in order.
   - **Grounding:** every value must appear in the OCR text, and values built from low-confidence words are flagged.
   - **Checkbox agreement:** GPT's gender, accident location and health fund are compared with the boxes found ticked by position.

## Accuracy

An evaluation compares the extraction with hand-checked answers for four forms (the three samples and an English-filled form), over several runs because the model output varies:

```bash
uv run python -m part1_form_extraction.evaluation.run_evaluation 3
```

| Form | Fields correct |
|---|---|
| 283_eng (English) | 100% |
| 283_ex1 | 100% |
| 283_ex2 | 88.9% |
| 283_ex3 | 88.9% |
| **Overall, 4 forms x 3 runs** | **306 of 324 (94.4%)** |

## Known limitations

The same in every run:
- `283_ex2`: first name, last name and signature are mixed up. The OCR reads that part of the page out of order, and the model follows it. Pairing values with labels by position would address it.
- `283_ex3`: section 5 is empty, yet the model fills the accident nature and diagnoses with text from elsewhere on the form (a checkbox label and the signature). Grounding cannot flag it, because that text really is on the page.

The sample forms contain deliberate errors (a 10-digit ID, impossible date order, a 6-digit postal code). They are extracted as written and reported by validation, never corrected.

## Layout

```
app.py, pipeline.py    Streamlit screen and the three-step flow
ocr/                   Document Intelligence client, page image, ticked checkbox labels
extraction/            prompts, schema, GPT client and service
validation/            rules/ (one file per rule), source_checks/, service
ui/                    fields panel, page panel, source frames
evaluation/            correct answers and the scoring script
```
