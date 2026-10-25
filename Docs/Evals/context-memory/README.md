# Gemma context memory benchmark

This opt-in instrumentation benchmark uses the installed LiteRT-LM 0.17.0 engine and the app's downloaded model. Production context remains 8,192 tokens. It does not launch MainActivity or load a second production engine.

## Safety and preparation

Run only on a provisioned Android emulator. Never run connected test Gradle tasks against the physical phone: instrumentation installation can erase private app data. The test also refuses known physical devices, but this check cannot protect against installation before the test starts. Build only with `./gradlew :app:assembleDebugAndroidTest` when an emulator is unavailable.

Use a disposable emulator with sufficient RAM and storage, install the app/test APKs there, and provision the model inside that emulator's app files directory (`files/models/gemma-4-E2B-it.litertlm`). Do not copy or delete the phone's private data. Check the emulator serial explicitly before any installation or instrumentation command.

## Run one case

For an already provisioned emulator, replace `emulator-5554` with its verified serial:

```sh
adb -s emulator-5554 shell am instrument -w \
  -e class com.sheldondesousa.uncork.model.GemmaContextMemoryTest \
  -e contextMemory true -e contextTokens 8192 -e promptRepeats 1 -e backend gpu \
  com.sheldondesousa.uncork.test/androidx.test.runner.AndroidJUnitRunner
```

Run a fresh instrumentation command for each case, keeping backend and prompt constant. Supported capacities: 8192, 16384, 32768, 65536, 131072. Start with 8192; advance one step at a time only after reviewing results. There is no automatic CPU fallback. GPU support on an emulator is not representative of the Pixel GPU.

First use `promptRepeats=1` at every capacity to compare baseline versus engineReady versus conversationReady. Then increase repeats gradually (for example 32, 128, 512) at a fixed capacity to explore populated context. Repeats are repeated wine-reference lines, NOT tokens. Prompt characters are recorded; this test cannot establish exact full-window utilization without an engine/tokenizer token count. An overflow or rejected capacity is a test failure, not proof of insufficient RAM. The output is limited to 64 tokens.

## Results and interpretation

Files are written incrementally in the emulator app's private `files/context-memory-*.jsonl`. Retrieve with `adb -s emulator-5554 shell run-as com.sheldondesousa.uncork ls files`, then `run-as ... cat files/<filename>` and save locally. Each file records capacity, backend, prompt characters, memory at each phase, 500 ms samples, available device memory, first-text latency, total reply time, answer and exceptions.

Memory comes from Android Debug.MemoryInfo: total PSS and available category statistics, including graphics where the device reports them. Values are KB as reported by Android. GPU accounting can vary; corroborate with `adb -s emulator-5554 shell dumpsys meminfo -s com.sheldondesousa.uncork`. Swapped memory is not an additional equal-sized physical RAM allocation. Baseline differences are estimates, not exact attribution to context. Sampling can miss short peaks and itself adds small overhead.

Stop escalation if initialization fails, the emulator becomes unresponsive, or low-memory flags appear. There is no reliable in-process timeout for a stalled native engine; terminate the disposable emulator externally if necessary. A process killed for lack of memory may leave only partial results without a failure row. Emulator results do not establish whether 128K fits on the physical phone; that requires a separate data-preserving debug-app benchmark, not instrumentation on that phone.
