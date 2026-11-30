# Standalone CPU speech

ContentFlow translates a selected local audio clip into timestamped text for
review and synthesizes a local narration preview. Both actions work without
the Local AI package. They preserve the supplied sources and emit a versioned
receipt containing the input and tool digests.

```sh
contentflow media transcribe input.wav --sha256 AUDIO_SHA256 --language ko \
  --engine /path/to/whisper-cli ENGINE_SHA256 --model /path/to/local.bin MODEL_SHA256

contentflow media voice-digest /path/to/espeak-ng-data
contentflow media synthesize narration.txt --sha256 TEXT_SHA256 --language ko \
  --engine /path/to/espeak-ng ENGINE_SHA256 \
  --voice-data /path/to/espeak-ng-data VOICE_DATA_SHA256 --output narration.wav
```

The STT path accepts mono 16-bit PCM WAV at 16 kHz and a local model up to
256 MiB. It uses whisper.cpp in CPU mode with two threads and an explicit
English or Korean language. The receipt preserves ordered millisecond offsets
and the selected language. It records text as `PENDING_REVIEW` or
`NO_SPEECH_DETECTED`.

The TTS path uses eSpeak NG with an explicit local data tree, English or Korean,
and UTF-8 text. It checks the staged data against the reviewed digest,
verifies audible mono 16-bit PCM output at 22,050 Hz and creates a new WAV.
Existing output is preserved on a repeated invocation. Publishing uses a no-replace rename on Windows and requires local
hard-link support on POSIX. Treat the digest
command as an inventory step and review the engine and data provenance before
using them.

Audio is limited to 60 seconds, and each child has a 30-second timeout.
Use reviewed executables and native dependencies on a trusted local host.
The receipt identifies the named inputs and tool; the runtime dependency
closure and distribution rights require separate admission. This preview does
not qualify voice intelligibility, real-speaker transcription, domain
approval, Windows native tool packaging, or GPU execution.

## Verification

Three TDD cases failed before the speech actions were registered. They pass
with the existing four OCR cases. The tests exercise source and model staging,
timing validation, malformed audio, changed voice data and existing-output
preservation. This adds partial evidence for CF-033/034, T-033-1 and T-034-1.
Voice usage rights, review persistence, uncertain-span policy and downstream
export remain open.

A Linux CPU run with socket creation denied exercised the public CLI with two
synthetic Korean utterances. For both TTS cases, the output bytes matched the
earlier eSpeak NG canaries exactly (4,037 ms and 2,896 ms). The tiny quantized
whisper.cpp model produced valid ordered timestamps but substantially
misrecognized both texts. That pairing is evidence for the execution path and
is unsuitable as a Korean quality baseline. No model or binary is distributed
with either wheel.

### Windows native qualification

The Windows job stages a hash-checked eSpeak NG 1.52.0 MSI administrative
image and the whisper.cpp 1.8.2 CPU bundle in runner scratch. The Whisper
test uses a pinned tiny English model and compares the multilingual base
and quantized small models on the same Korean clip. The installed ContentFlow wheel
runs with the Basic User token.

The probe verifies English and Korean synthesis, byte-repeatable Korean
output, preservation of the text input, and refusal to replace a WAV. It
resamples both synthetic outputs to mono PCM at 16 kHz. Both languages
must return reviewable transcription with valid offsets and unchanged
input hashes. The report records word edit counts. The English canary
allows two edits in its nine-word fixture. The Korean check records its
observed errors without a language-quality threshold. The native Korean
case exposed a whole 30-second Whisper window on a roughly 3-second clip.
ContentFlow keeps the single segment within the recording and warns that
its timing needs review. Other out-of-range offsets still fail. The test checks this synthetic clip. Real-speaker accuracy, Korean
transcription quality, audio intelligibility and GPU execution have their
own evidence gates.
