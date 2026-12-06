# Design decisions

Each entry gives the context, the options considered, the decision and why.

## Shared

### 1. Native Azure SDKs, one project for both parts

- **Context:** the brief asks for Azure OpenAI and Document Intelligence and rules out orchestration frameworks.
- **Options:** two separate projects, or one project with a shared `common/` package.
- **Decision:** one uv project. `common/` holds the settings, the Azure OpenAI clients, the Israeli ID check digit and text normalization.
- **Rationale:** both parts need the same credentials, client setup and ID rule. Sharing them keeps one source of truth. The two parts never import each other.

## Part 1: form extraction

### 2. Send GPT-4o the OCR text and the page image, always

- **Context:** the forms mix printed labels, handwriting, digit boxes and checkboxes. The OCR reading order is sometimes scrambled.
- **Options:** OCR text only, the image only, or both. Sending the image only when the OCR looks weak was also considered.
- **Decision:** always both, plus the labels of the ticked boxes and the words the OCR was unsure of.
- **Rationale:** the text gives exact characters, and the image shows which value sits next to which label. A conditional image adds a branch and a threshold to tune for little gain on single-page forms.

### 3. Copy values as written, never correct them

- **Context:** the sample forms contain planted errors: a 10-digit ID, an injury date before the birth date, a 6-digit postal code.
- **Options:** let the model fix plausible mistakes, or copy exactly and report problems separately.
- **Decision:** the prompt forbids translating, correcting or guessing. Validation reports the problems.
- **Rationale:** a silently corrected value hides a data-quality problem from the clerk. Extraction and judgement stay separate, so each can be checked on its own.

### 4. Pair ticked checkboxes with labels in code

- **Context:** Document Intelligence returns checkboxes as ticked or not, with positions, but not their labels. The model alone often picked the wrong box.
- **Options:** trust the model, decide checkbox fields in code, or pair them in code and give the result to the model as a hint.
- **Decision:** code pairs each ticked box with the words to its left on the same line (the form is right to left). The labels go to the model as a hint, and validation flags any disagreement. Code never overrides the model.
- **Rationale:** the pairing was right on every sample box, and keeping it as a hint plus a check means a layout the pairing gets wrong is flagged, not silently trusted.

### 5. Restore the printed phone zero in code

- **Context:** each phone field has a printed 0 in its first box, which OCR and the model read as 6 or 8.
- **Options:** a prompt example, or a rule after extraction.
- **Decision:** a code rule: at a valid phone length, a leading 6 or 8 becomes 0, since no Israeli number starts with them.
- **Rationale:** measured the same with or without the prompt example, and the rule is deterministic and unit-tested.
- **Why this is not a correction (decision 3):** the 0 is printed on the blank form, not written by the person. Restoring it fixes an OCR misread of the template. What the person wrote is never changed, and a phone that is still invalid after the rule is reported by validation.

### 6. Four validation layers and a status per field

- **Context:** the brief asks to validate accuracy and completeness.
- **Options:** a single completeness score, a required-fields list, or a status per field with reasons.
- **Decision:** every field gets `ok`, `missing`, `warning` or `error` from format rules, cross-field date order, grounding against the OCR text, and checkbox agreement. Empty fields are `missing`. There is no required-fields list.
- **Rationale:** a clerk needs to know which field to check and why, not a single number. Which fields a form must contain is a business rule the brief does not give.

### 7. Measure extraction over several runs against hand-checked answers

- **Context:** the model output varies between runs, and prompt changes can help one form and hurt another.
- **Options:** spot checks in the UI, or a scored evaluation.
- **Decision:** hand-checked answers for four forms, including an English-filled form made from the blank one, scored over several runs. A prompt change is kept only if the score goes up.
- **Rationale:** it turns "looks better" into a number. It also showed the two remaining errors are stable, so they are documented as known limitations rather than chased with guesses.

### 8. No HTTP layer in Part 1, English keys always

- **Context:** Part 1 asks for a UI, and the brief gives the JSON keys in English with a Hebrew translation.
- **Decision:** Streamlit calls the pipeline directly. Keys are always English, as in the brief's output format, and values keep the language of the form.
- **Rationale:** Part 2 is where a service is asked for. A thin router over the pipeline is the natural next step if Part 1 needs other callers. One key set keeps the output stable for whatever consumes it.

## Part 2: medical services chatbot

### 9. One stateless FastAPI service and a Streamlit client

- **Context:** the brief asks for a stateless microservice that serves many users, with all session data on the client.
- **Options:** one service, or separate services for profiles, knowledge and chat.
- **Decision:** one FastAPI service. Every `POST /chat` carries the profile, the confirmation flag and the whole history. The Streamlit UI keeps them in the browser session. The endpoint and the Azure client are async.
- **Rationale:** that is what the brief's requirements describe. Splitting into more services would add network hops without a second job to own. Because nothing is stored, the service can run as many processes as needed.

### 10. The whole knowledge base in the prompt, no retrieval

- **Context:** six HTML pages, about 18,000 characters of visible text (about 8,000 tokens), mostly comparison tables: a row per service, a column per health fund, the tiers inside each cell. An embedding model (ADA 002) was provided.
- **Options:** the whole base in the prompt, retrieval over whole files, or classic retrieval over small chunks.
- **Decision:** the whole base, as six documents with an id and a title, every table row on one line. The embedding model is unused.
- **Rationale:** the base fits easily in GPT-4o's context. Small chunks can lose the column header and give one fund's benefit as another's, which is the most likely error on this data. Retrieval wins when the corpus no longer fits. It would replace the single line in the chat service that loads the documents, without changing the API or the UI.
- **Measured cost and the next step:** each Q&A call sends about 8,300 prompt tokens. Most are served from Azure's prompt cache, but the shared deployment's token-per-minute quota still refuses calls when a few arrive in the same minute. Sending only the member's fund column would cut that to about a third, and selecting the relevant documents with the embedding model to a fifth or less.

### 11. The model collects the profile, code checks it

- **Context:** the brief asks for collection through the LLM, with no form and no hard-coded question flow, and gives validity rules (9-digit ID, age 0 to 120, fixed funds and tiers).
- **Options:** the model returns only text and code parses facts out of it, or each turn returns the reply plus a structured profile.
- **Decision:** each collection turn returns the reply and the profile as structured output. Funds, tiers and gender are fixed choices in the schema, so the model maps "Maccabi" or "gold" to the Hebrew values. Code checks the ID check digit, age, card number and names. An invalid value is cleared and named in the next prompt.
- **Rationale:** the conversation stays fully in the model's hands, while correctness does not depend on it. When the model accepts an invalid value, it is asked once more with the problem named, so its reply tells the user what to fix.

### 12. Confirmation: the model's flag, guarded by code

- **Context:** the brief asks for a step where users review and correct their details.
- **Options:** a Confirm button in the UI, the model deciding alone, or the model's flag checked by code.
- **Decision:** the model shows a summary and sets `user_confirmed` only after the user approves it. Code moves to Q&A only when the flag is set and every check passes.
- **Rationale:** a button is close to the form-based filling the brief rules out. The model alone could switch with an invalid ID. With the guard, a mistaken flag or a client sending `user_confirmed: true` still cannot skip validation.

### 13. Check every answer against its sources

- **Context:** answers must come only from the knowledge base. Live testing showed a benefit borrowed from another fund's column and a phone number described as something the source does not call it.
- **Options:** prompt rules only, a code check on numbers and citations, quotes for every claim, or a second model as a judge.
- **Decision:** prompt rules (only the knowledge base, facts copied exactly, a source line, temperature 0) plus a code check: every cited id must exist and every number must appear in the cited documents or the member's details. A failing answer is asked again once, and what still fails is flagged in the UI.
- **Rationale:** numbers (discounts, prices, phones) are the most harmful errors, and checking them in code is free, fast and certain. A judge model doubles cost and latency and can be wrong too. The check does not catch wording-level embellishment, which is why every prompt change was measured on repeated live runs before being kept.

### 14. Prompt order for caching, temperature 0

- **Context:** the knowledge base is the same in every Q&A call, and the member's details differ.
- **Decision:** the system prompt and the knowledge base come first, the member's details in a second message, then the history.
- **Rationale:** Azure caches identical prompt prefixes, so the long fixed part is reused across users: 8,192 of 8,299 prompt tokens were cached on a follow-up question. Temperature 0 keeps answers close to the source wording.

### 15. Rate limits are reported as busy, not as a failure

- **Context:** the shared deployment's token quota returns 429 under bursts.
- **Decision:** the client retries up to 3 times with Azure's suggested wait. A 429 that remains becomes a "busy, try again in a minute" error with status 503.
- **Rationale:** most bursts then only slow down. When they do not, the user learns to wait instead of thinking the service is broken. Three retries stay inside the UI's 120-second timeout.
