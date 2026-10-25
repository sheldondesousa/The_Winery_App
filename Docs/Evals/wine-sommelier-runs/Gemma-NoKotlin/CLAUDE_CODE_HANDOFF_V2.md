# Handoff v2: on-device card evals, "Gemma without interference"

## Goal
Run a fixed set of test cases through the **updated** Uncork flow on the **physical phone** and save, for every Gemma call, exactly what was sent, exactly what Gemma wrote, and what the app finally showed. I score it afterwards on a computer. This task is the runner and logging only.

## The flow under test (as you just changed it)
- **Call 1 (card list):** the app sends only the user's selections as JSON. Gemma returns three wines from memory, each with `name`, `country`, `province`, `variety` (null when unknown). The app no longer overwrites Gemma's answers, no longer checks cards against the selections, no longer rewrites provinces. Still dropped: cards with no name or an obviously fake name. Still converted: country abbreviations/demonyms.
- **Call 2 (detail screen):** unchanged except body, tannin and acidity are shown exactly as Gemma wrote them. Sweetness still goes through the old clean-up.

## Hard rules
1. Debug builds only; nothing ships in release.
2. **Physical device only.** The emulator uses a software GPU and is not representative.
3. **First, confirm the app builds, launches and answers a normal Find and Chat request on the phone.** Last session you reported it was not run on a device, and 30 of 130 unit tests failed ("SystemClock not mocked", Kaggle conversation tests). Tell me if any failure comes from the Call 1/Call 2 code paths. Do not spend time fixing unrelated tests.
4. Use the app's **real request builders and real call path**. Do not rebuild prompts by hand.
5. Save Gemma's reply **untouched**, before any parsing.
6. Fresh conversation/context for every case.
7. Do not add any repair or normalisation. If a hook would change behaviour, stop and ask.

## Input files (folder `data/`)
- `evalA_criteria_only.jsonl` (67 cases): `payload_dict` holds the selections (`"Unknown"` = user skipped). Build the real preferences object from `payload_dict`; `payload_text` is only my reference. Tell me if what the real builder sends differs from `payload_text`.
- `evalB_name_given.jsonl` (100 cases): `known_facts_sent_to_gemma` is the "Known wine data" JSON. **Never send `hidden_truth`, `preset_by_user`, `gemma_should_fill` or `high_confidence_traits` to Gemma**; copy them through untouched into the output.

## Run plan
- **Stage 1 (required):** both files, **1 pass each**, shuffled. Earlier runs at the default settings were identical, so repeats add nothing here.
- Batches of about 25 cases with pause/cancel. Record thermal status or battery temperature per batch if the API allows.
- **Stage 2 (optional, after Stage 1 works):** a confidence probe on 30 Eval A cases and 30 Eval B cases. Ask each case **5 times with sampling turned on** (state the temperature/top-k/top-p you used) and, if the runtime exposes them, record token log-probabilities for the answer fields. I use this to test whether Gemma's confidence predicts whether it is right.

## Output: one JSONL line per Gemma call
```
{
  "run_id": "...", "stage": 1|2, "sample": 1-5,
  "eval": "A"|"B", "case_id": "...",
  "request_sent": { "system_instruction": "...", "user_message": "..." },
  "raw_response": "<Gemma text, untouched>",
  "cards_shown": [ ...exact fields the card/detail screen displayed... ],
  "app_actions": [ {"kind": "card_dropped|country_alias_converted|sweetness_cleaned|json_parse_failed|...", "field": "...", "detail": "..."} ],
  "parse_ok": true|false,
  "logprobs": null | [...],
  "ms": 0, "error": null
}
```
Plus `run_meta.json`: app commit, device model, Android version, Gemma model file and size, sampling settings, hashes of `chat_search_instruction.txt` and `wine_detail_instruction.txt`.

## Done when
1. I can start a run from a debug menu on the phone and pull the files with `adb pull`.
2. Spot check 3 Eval A and 3 Eval B lines: request, raw reply and shown card all present.
3. For Eval A, `cards_shown` shows what the user would really see, including any card the app dropped (listed in `app_actions` with the reason).

## Flag to me
- Any difference between `payload_text` and the real request.
- Any app step that still alters Gemma's output between the raw reply and the card (for example country conversion), so I can account for it.
- Whether Call 1 can return more or fewer than three cards.
