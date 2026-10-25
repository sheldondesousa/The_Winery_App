# Attribution notes for the broad three-run evaluation

The requested scoring target is Gemma, not the app. Direct Kotlin refusals are excluded from Gemma successes and failures. When Kotlin's output checks replace a generated answer, score the recorded `gemma_answer`, not the replacement `actual_answer`. Record the substitution separately. Both initial and retry model responses are preserved; the effective model answer is the last response before output checking.

The first diagnostic pass lacked this distinction and was cancelled; a second attempt was also cancelled after three cases. Neither is a completed replicate. The final batch is tracked in RUN_STATUS.json.

In the final batch, ASK4-005 demonstrates why provenance matters: Kotlin supplies Parellada's summary, body, acidity, tannins, aromas, ageing and origin. Gemma returns a sourced description with “best drunk young.” The final checker receives the short reminder/question rather than the earlier grape facts, flags “best” as unsupported in that short message, and replaces the response with the missing-information refusal. The description must be judged independently of Kotlin's replacement. This is evidence about that checker path, not proof that every refusal has the same cause.

No production answer behavior was changed for this batch. Logging was added to distinguish initial model text, final model text, visible output, retries and output source. Prompt and dataset remain frozen during all three final passes. The newly requested Syrah/Shiraz same-grape sentence was added before freezing the dataset.
