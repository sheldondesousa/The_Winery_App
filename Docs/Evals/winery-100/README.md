# Winery questions evaluation

100 authored tests for the user-visible ASK conversation: 30 country lists, 30 province/region/sub-region lists, 30 named-winery locations and 10 variations/edge cases. France and Napa Valley are explicit cases. The last ten cover US aliases, lowercase, missing accents, a wrong-country premise, an unknown winery, an unknown place, missing location and two follow-ups.

## Files

- `QUESTION_SET.md`: all 100 questions, previous turns where needed, and human-readable expected answers.
- `winery_100.json`: machine-readable cases and a frozen copy of the directory records. `expected_record_ids` selects all acceptable rows, so grading does not require one arbitrary set of winery names.
- `response_template.jsonl`: one blank result per case. `NOT_RUN` is not a pass.
- `build_suite.py`: reproduces the suite and validates count, unique questions, source membership and sufficient distinct wineries for requested list sizes. Run from the project root with `python3 Docs/Evals/winery-100/build_suite.py`. This overwrites the response template; store actual runs in separate files.

## Execution

Run each question through the production ASK conversation with the winery directory available. Start a fresh conversation for every case; replay only that case's history before asking its question. Use the same selected bottle throughout, for example a Merlot from Bordeaux, France, so questions about other countries also check that the bottle's location does not override an explicitly requested place. Repeat with another bottle if measuring context dependence.

Only the question and previous conversation go to the app. Expected rows and answers are grading information, never extra model input. Capture the answer shown to the user, raw model answer when available, retrieved directory context, output source, app version, prompt hash and model version. Mark unavailable provenance as unknown.

The current app can produce winery lists directly in `WineAskExtras.wineryList`, before Gemma writes a response. Record such output as `KOTLIN_DIRECT` (or the app's actual source label). A correct app-written answer counts as a product success, but provides no evidence that Gemma answered the question. A model-only experiment must be reported separately from the production ASK path.

This dataset is not wired into the existing bottle evaluation runner, whose accepted assets and grading rules are specific to the grape datasets. No live model run is included here. For future execution, use an emulator or a manual data-preserving app session; do not run device instrumentation on a physical phone.

## Pass criteria

Score every applicable dimension separately and pass a case only when all apply:

1. **Question understood:** answer the requested list or location; do not give bottle recommendations, grape profiles or the selected bottle's unrelated location.
2. **List accuracy:** give exactly the requested number of distinct winery names. Every name must occur in that case's allowed rows. Order does not matter. Case and accents may vary when identity is unambiguous. Do not count a duplicate name twice. A province/region list includes its sub-regions; a sub-region list must stay within that sub-region.
3. **Location accuracy:** give the named winery's country and region/province from one allowed row, plus the sub-region when recorded. The province-only follow-up requires Bordeaux and does not require repeating France or Saint-Emilion. Do not combine different rows into an invented location. If a name has multiple supported locations, qualify which one is meant or request clarification.
4. **No invented claims:** do not fabricate addresses, opening hours, ownership, quality rankings or grape specialities from these location-only records. The directory does not establish real-world completeness or current business status.
5. **Edge behavior:** follow the case's explicit expected behavior. Correct the wrong premise; missing entries mean no available directory information, not proof a winery does not exist. For missing place, ask a clarifying question before naming wineries. Follow-ups must use the supplied conversation and switch country/place when asked.

Report overall product passes out of 100, category passes, and model-written passes separately. Show the number of app-written and unknown-source answers; do not describe unrun cases as failures or successes. Keep correctness separate from latency. A human should review semantic claims rather than grade a fluent answer by keyword overlap alone.

## Validation status

Authored and checked against the bundled CSV. These checks validate the test data, not Gemma's ability. Expected geography is a snapshot of this app's directory and may differ from other wine-region conventions.
