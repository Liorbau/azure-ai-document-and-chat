# Part 2: medical services chatbot

A stateless chatbot service that collects a member's details in conversation, then answers questions about their health fund's services from the provided HTML pages, in Hebrew or English. Design decisions: [docs/DECISIONS.md, Part 2](../docs/DECISIONS.md#part-2-medical-services-chatbot).

Setup (uv, `.env`) and tests are in the [repository README](../README.md). Run the commands below from the repository root.

Start the service, then the UI in a second terminal:

```bash
uv run uvicorn part2_medical_chatbot.api:app --port 8000
uv run python -m streamlit run part2_medical_chatbot/ui/app.py --server.port 8502
```

Chat in Hebrew or English. The bot asks for your details, shows a summary to confirm or correct, then answers questions for your health fund and membership tier. The right panel shows the details collected so far.

The ID check digit is enforced, so a made-up ID such as `123456789` is rejected. Use a valid one, for example `123456782`.

```mermaid
flowchart LR
    ui[Streamlit UI<br/>keeps profile and history] -->|POST /chat<br/>profile + confirmed + history| api[FastAPI service<br/>keeps no user state]
    api --> phase{Confirmed and<br/>all checks pass?}
    phase -->|no| collect[Collection prompt<br/>returns reply + profile + confirmed]
    collect --> checks[Profile checks<br/>ID, age, card, names]
    phase -->|yes| qa[Q&A prompt<br/>all six documents + member]
    qa --> grounding[Source check<br/>numbers and citations]
    checks --> api
    grounding --> api
    api -->|reply + profile + phase| ui
```

## How it works

- **Stateless service.** `POST /chat` receives the profile, the confirmation flag and the whole history, and returns the reply with the updated profile. The service stores nothing between calls, so any number of users and server processes can share it. The endpoint and the Azure client are async, so one process serves many waiting users.
- **Collection phase.** The model leads the conversation and returns its reply plus the profile it has gathered. Code then checks the values (ID check digit, age 0 to 120, 9-digit card number, names). An invalid value is cleared and named to the model, which asks for it again. Health fund, tier and gender are fixed choices in the schema.
- **Confirmation.** The model shows a summary and sets a `user_confirmed` flag only after the user approves it. Code switches to Q&A only when that flag is set and every check passes, so neither the model nor a client can skip validation.
- **Q&A phase.** Each HTML page becomes a titled document with every table row on one line, so each health fund column stays next to its value. The whole knowledge base (about 8,000 tokens) goes into the prompt, then the member's fund and tier. Answers must come only from the documents and end with the ids of the documents used.
- **Source check.** Every answer is checked in code: each cited id must be a real document, and each number it states (discounts, prices, phone numbers) must appear in the cited documents or the member's details. A failing answer is asked again once with the problems named. If it still fails, the UI warns the user to check with their health fund.

## Error handling and logging

Every error returns one envelope, `{"error": {"code", "message"}}`, with its status: 422 for an invalid request, 502 for an unreadable model answer, 503 when Azure is unreachable or rate-limited. Every log line carries a request id, also returned in the `X-Request-ID` header. Requests log method, path, status and duration. Model calls log duration and token counts, including cached tokens. Turns log the phase and which fields failed a check. Message text and personal details are never logged.

## Performance

The knowledge base sits at the start of the Q&A prompt, so Azure serves it from its prompt cache: on a follow-up question, 8,192 of 8,299 prompt tokens were cached. A turn takes about 2 to 2.5 seconds. Azure's token-per-minute quota on the shared deployment is the real limit: a few Q&A calls in the same minute can be refused. The client retries with Azure's suggested wait, and a refusal that remains is shown as "busy, try again in a minute". Sending only the member's fund column, or only the relevant documents, would cut the tokens per question by 3 to 5 times. See [decision 10](../docs/DECISIONS.md#part-2-medical-services-chatbot).

## Layout

```
api.py                 FastAPI app, error handlers, request logging
chat/                  schemas, prompts, Azure client, service, source check, router
knowledge/             HTML to documents
profile/               member schema and checks
ui/                    Streamlit chat and its link to the API
```
