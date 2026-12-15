# Accident Assistant: Plan

Insurer bot that replaces the human on the accident call. Morocco. Two pipelines.

```
À FROID (admin)                                   À CHAUD (insured calls)
scan -> local OCR -> regex fill -> human review   user -> LangGraph agent (cloud LLM)
     -> encrypted DB                                          | tool call
                                                    local tool layer -> DB lookup
                                                    (PII stays here, LLM sees tokens)
```

## 1. À froid: ingestion (100% local)

- **Scope for now:** the AI pieces only, as plain Python functions (`extract(image) -> fields`, `save(fields)`). FastAPI + React come later and will just wrap these. Planned shape: `POST /documents` (upload, returns extracted fields, nothing saved), `POST /insured` (save after review), `POST /chat`.
- **OCR:** **EasyOCR** (`ar` + `fr`), runs locally. Fallback: Tesseract `ara+fra`, or PaddleOCR if accuracy is poor.
- **Extraction:** regex on the OCR text, see patterns below.
- **Review:** the employee confirms or edits the fields. OCR errors are inevitable, so this step is required.
- **Store:** SQLite + field encryption (section 3). Move to Postgres later.

Documents: CIN (name, CIN number), carte grise (plate, owner), policy attestation (policy no., validity, coverage).

Regex starting points. **Check against real scans, they are guesses:**
- CIN: `\b[A-Z]{1,2}\d{5,6}\b`
- Plate: `\b\d{1,5}\s*[-|]?\s*[أ-ي A-Z]\s*[-|]?\s*\d{1,2}\b`. The format is number, Arabic letter, region code, e.g. `12345 | أ | 6`.
- OCR often confuses `O/0`, `I/1`, `B/8`. Normalize before matching.

Schema:
```
insured(id, cin_enc, cin_hash, name_enc)
vehicle(id, plate_enc, plate_hash, insured_id)
policy(id, vehicle_id, number, valid_until, coverage)
```
`*_hash` = HMAC-SHA256 with a secret key, so we can look up by plate without decrypting every row. `*_enc` = the readable value, encrypted.

## 2. À chaud: LangGraph bot

### Graph

```mermaid
flowchart TD
    START([START]) --> greeting
    greeting -->|intent = faq| faq
    greeting -->|intent = accident| ask_info
    greeting -->|unclear| greeting
    faq -->|asks another question| faq
    faq -->|reports accident| ask_info

    ask_info["ask_info<br/>(asks for plate)"] --> lookup_policy[["lookup_policy<br/>(tool)"]]
    lookup_policy -->|not found, retries < 2| ask_info
    lookup_policy -->|not found, 2 tries| no_plate["no_plate_found<br/>(static: could not verify, an agent will contact you)"]
    lookup_policy -->|overdue / inactive| unpaid["unpaid<br/>(static: pay to activate, then call again)"]
    lookup_policy -->|active| assess["assess_situation"]
    no_plate --> END([END])
    unpaid --> END

    assess -->|hurt| emergency["assess_emergency<br/>(LLM: emergency numbers, follow-up help)"]
    assess -->|all good| offer["offer_constateur"]
    emergency -->|user needs more help| emergency
    emergency -->|no further help needed| END

    offer -->|yes| send["send_constateur<br/>(collect phone + location)"]
    offer -->|no| amiable["constat_amiable<br/>(static: amicable report steps)"]
    send -->|phone or location missing| send
    send -->|both set| req[["request_constateur<br/>(tool)"]]
    req --> done["end_constateur<br/>(static: a constateur will contact you shortly)"]
    done --> END
    amiable --> END
```

Nodes:
- **greeting** (LLM): welcomes the user and classifies the intent as `faq`, `accident`, or `unclear` (loops back to ask again). Structured output, not free text.
- **faq** (LLM): answers from a short FAQ document given in the prompt (no tools). Loops while the user keeps asking questions. If the user reports an accident, route to `ask_info`.
- **ask_info** (LLM extracts, code decides): asks for the plate and normalizes it, then goes to `lookup_policy`.
- **lookup_policy** (tool node): routing is plain Python on the tool result, not the LLM. Not found with `retries < 2` goes back to `ask_info`; after 2 tries, to `no_plate_found`. Inactive goes to `unpaid`, active to `assess_situation`.
- **assess_situation** (LLM): reads from the answer whether anyone is hurt (`hurt` or `all good`), structured output.
- **assess_emergency** (LLM): first gives the emergency numbers (fixed list in code, not improvised), then answers follow-up questions. Loops on itself while the user needs more help (`needs_more_help`), then ends.
- **offer_constateur** (LLM): reads yes or no.
- **send_constateur** (LLM extracts, code validates): collects `phone` and `location`. The phone number is checked in code (`^(\+212|0)[5-7]\d{8}$`). Re-asks for whichever field is missing. It routes on when both are set.
- **request_constateur** (tool node): saves the request, then goes to `end_constateur`.
- **no_plate_found, unpaid, constat_amiable, end_constateur** are **static strings**, no LLM. Safety-critical messages (unpaid, "constateur is coming") must not be improvised.

State: `intent, plate, policy_status, injured, wants_constateur, phone, location, retries`.

Tools (run locally, the LLM only sees their output):
- `lookup_policy(plate)` -> `{found: true, active: true, coverage: "tous risques"}`. No name or CIN in the result.
- `request_constateur(plate, phone, location)`: saves the request for the insurer's dispatch.

Decisions I made that you didn't specify (change if wrong):
- **Overdue policy:** the bot only says the policy isn't active, asks the user to settle payment and call back, and ends (no return to `ask_info`). It does not discuss coverage. **Ask the insurer what really happens.** Under Moroccan insurance law, cover is usually suspended after unpaid premiums and a formal notice, so the real rule (and any grace period) needs confirming. If the insurer still opens a claim file for overdue clients, add that branch.
- **Injuries:** if hurt, the bot immediately gives emergency numbers (verify: 15 protection civile, 141 SAMU, 19 police, 177 gendarmerie), keeps helping until the user needs nothing more, then ends. It doesn't continue the constateur flow.
- **No identity check:** the plate alone unlocks the flow. This is fine because the bot reveals only active/not-active and never any personal data.
- **Plate not found:** 2 retries, then handoff to a human.
- **No constateur:** the bot gives the short amicable report (*constat amiable*) steps and ends: fill in the constat with the other driver, take photos, don't admit fault, declare to the insurer within the legal deadline. Confirm the deadline with the insurer.

Start text-only. Voice (STT and TTS) comes later, as a swap of the I/O layer.

## 3. Protecting data before the cloud LLM

**Encryption alone doesn't solve this.** The LLM can't reason over ciphertext. So there are two layers:

### a) Keep PII out of the prompt (pseudonymization), the main defense
- The LLM never sees the real name, CIN, plate, phone or location. It sees placeholders (`<PLATE_1>`) and non-identifying facts (policy active, coverage).
- The caller will speak their own name or plate in the chat. Before sending to the cloud, run a **local** scrubber that replaces them with placeholders. A local **vault** `{<PLATE_1>: real, <NAME_1>: real}` (kept in the LangGraph state, never in a prompt) restores them in the reply.
  - **Scrubber = regex + our fine-tuned Arabic NER.** Regex for plate, CIN and phone. NER for names and locations (PER, LOC).
  - **Outbound:** `scrub(text, vault)` on every message before it goes to the cloud.
  - **Tool calls:** the LLM calls `lookup_policy(plate="<PLATE_1>")`. A local wrapper swaps in the real value from the vault, runs the DB query, and returns only non-identifying fields.
  - **Inbound:** `unscrub(text, vault)` on the LLM's reply before the user sees it.
  - **Exact-match backup:** after a successful lookup, add the insured's real name and CIN from the DB to the vault. Later scrubbing also does exact and fuzzy replacement of those known values, so a name the NER missed is still caught.
  - **Minimize what goes to the cloud:** plate, phone and location nodes extract locally (regex and the raw reply). The cloud LLM is only needed for greeting, FAQ and short yes/no answers.
  - **Fail closed:** if scrubbing errors out, the message is not sent. Tracing tools (e.g. LangSmith) must be off or redacted.
  - To check: NER recall on Moroccan names in French and Latin-script Arabic (Darija written in Latin letters), and on code-switched text. Evaluate on a test set of fake dialogues before trusting it.
- Final bot messages are rendered locally: the LLM writes `Hello {NAME}`, and our code fills in `{NAME}`.
- Log prompts locally only. Check the cloud provider's data-retention and zero-retention terms.

### b) Encryption at rest and in transit
- Field encryption: `cryptography.Fernet` (AES-128-CBC + HMAC), or `AES-GCM`. Alternative: SQLCipher for the whole DB file.
- Keys: environment variable for the prototype, a KMS or vault in production. Never commit keys.
- TLS for all traffic, including the admin UI.
- Delete uploaded scan images after extraction, or encrypt them.

### Legal
Law **09-08** (CNDP) governs personal data in Morocco. Check whether processing needs declaring or authorization, whether the CIN is treated as sensitive data, and whether transfer abroad (cloud LLM) requires CNDP approval. **Ask a lawyer before using real data.** Use fake documents for development.

## 4. Build order

1. `db.py`: schema, encrypt/decrypt, hash lookup.
2. `ingest.py`: OCR + regex, `extract(image) -> fields`. Test on fake scans.
3. `scrub.py`: regex + NER scrubber, vault, `scrub`/`unscrub`, with tests on fake dialogues.
4. `bot.py`: LangGraph with the 2 tools.
5. Later: FastAPI wrapper, React UI (upload + review form + login), voice, deployment.

## Open questions
- Which languages are the documents in (Arabic only, or French too)?
- Is the cloud LLM in the EU, US or Morocco? This decides the CNDP transfer question.
- Does the insurer have a fixed claim procedure document to encode in `give_steps`?
