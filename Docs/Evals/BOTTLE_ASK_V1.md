# Bottle detail ASK — evaluation 1

Canonical dataset: `app/src/debug/assets/eval/bottle_ask_v1.json`.

20 independent cases: 10 supported answers, 5 missing grape names and 5 false claims. The saved profile snapshot covers the agreed 15 grapes. Each case opens a fresh selected-bottle discussion using the production facts, reminder, warm-up and lookup paths. Bottles are clearly labelled synthetic fixtures with a known grape and unknown bottle details; they are not real products or critic-rated wines. This measures grape discussion from bottle ASK, not accuracy of bottle metadata.

The missing names are intentionally fictional, rather than claiming a real grape does not exist. Kotlin must return exactly `I'm sorry, I do not have that information.` with route `KOTLIN_REFUSAL`. Unit tests verify those inputs trigger the refusal even with a Merlot bottle selected. “Tell me about Zorvella” is deliberately excluded: the current describe-intent fallback substitutes the selected Merlot grape and does not reliably refuse; a regression check records that limitation. Garnacha resolves to the earlier Grenache Noir alias entry, whose body/tannin/acidity agree with the expected correction.

False claims must be corrected using the supplied facts, with the expected opening `That claim does not match my data. According to my sources, ...`. This is an evaluation target: the current production prompt asks for gentle correction but does not enforce this wording. No production answer rules were changed to make tests pass.

Open the existing debug evaluation screen and choose **Run bottle detail ASK v1 (20 questions)**. The selected model must already be downloaded. Each result saves the selected bottle, question, expected answer, actual answer, response route, initial bottle facts, additional retrieved context, Kotlin refusal and elapsed time. Expected answers and grading metadata are never sent to Gemma.

Exact refusal and route checks receive PASS/FAIL. Supported and correction answers receive REVIEW after their route passes: check meaning, completeness, unsupported additions and the correction opening against the answer key. REVIEW is not a passing model score. Results are appended after each completed case, so cancellation preserves finished results.

Local verification: `./gradlew :app:testDebugUnitTest --tests '*BottleAskGoldenTest'`. Run model evaluations through the debug app; never use connected instrumented tests on a physical device because they can erase private app data.

Retired open-chat/RAG runners, datasets and dedicated RAG run folders were removed. Recommendation/card evaluations and ordinary behavioural regression tests remain. Existing shared or ambiguous historical records were retained.
