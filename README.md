# Lecture notes

**Group:** Dzhamilia Erkenova, Iuliia Liutova

## M4 peer review of AI Research Digest Agent

[Presentation (PDF)](m4/peer-review-presentation.pdf) | [PowerPoint](m4/peer-review-presentation.pptx) | [10-minute script](m4/presentation-script.md) | [Full review](REVIEW.md)

# Task definition

### What does the agent do?

The agent transcribes video and audio recordings into notes with optional additional context.

# M2 MVP: running it

This implementation follows the proposal above with a deliberately smaller scope.
**All model inference is local.** The model chooses its next tool and arguments,
can return to transcript passages, saves/revises notes, and chooses `finish`.
Code bounds execution and validates tools; it does not prescribe their order.

## Video showcase

https://drive.google.com/file/d/1_r11P9_SnXLTjgA6NUg0V-pKBpXZL1Gr/view?usp=sharing



## Quick start (frozen lecture tasks, no audio setup required)

Requirements: Python 3.11+, [uv](https://docs.astral.sh/uv/getting-started/installation/),
and [Ollama](https://ollama.com/download). Internet is needed for initial downloads,
not subsequent inference. Allow about 8 GB free disk for the basic runtime/model;
audio/CUDA dependencies need more. CPU inference is supported but slower.

```bash
uv sync --frozen --extra dev
ollama serve
```

Leave the server running; in a **second terminal**, from this repository:

(If Ollama is already running, skip `ollama serve`.)

```bash
ollama pull qwen3:4b
uv run lecture-notes --help
uv run lecture-notes run \
  --transcript eval/lecture_excerpt.json \
  --start 184.35 --end 331.6 \
  --task "Make study notes on conditional probability and independence." \
  --output runs/demo/notes.md
```

M3 variants use the same entry point:

```bash
uv run lecture-notes run --variant lean_loop \
  --transcript eval/lecture_excerpt.json --start 184.35 --end 331.6 \
  --task "Make study notes on conditional probability and independence." \
  --output runs/lean-demo/notes.md
uv run lecture-notes run --variant claim_check \
  --transcript eval/lecture_excerpt.json --start 184.35 --end 331.6 \
  --task "Make study notes on conditional probability and independence." \
  --output runs/check-demo/notes.md
```

The frozen data is committed, so this command needs no lecture download or ASR.
Each run creates:

- `notes.md`: timestamped Markdown notes (a draft if the run fails to finish).
- `notes.trace.jsonl`: flushed structured events: exact model requests/responses,
  short decision summaries, tool arguments/results, final answer, and run status.
- `notes.stats.json`: finish status, steps/calls, latency, API spend.

Exit status `0` means the model chose to finish; `2` means the loop did not finish.
**Finishing is not a factual-correctness guarantee.** Existing outputs/traces are
never silently overwritten: use a new output path for each run.

## Your own audio/video

Install FFmpeg using your OS package manager (e.g. `sudo apt-get install ffmpeg`
on Ubuntu), then install the audio extra:

```bash
uv sync --frozen --extra audio --extra dev
uv run lecture-notes run \
  --media /path/to/lecture.mp4 --start 0 --end 180 \
  --task "Make concise study notes, preserving definitions and important examples." \
  --output runs/my-lecture/notes.md
```

This first runs local English ASR (`small.en`, CPU int8 by default), then the
model-directed notes loop. It also saves the timestamped transcript and ASR trace.
The default `m2_loop` uses the audio track. Use `m2_loop_vision` to include visible writing.
Use `--asr-model small` for multilingual Whisper; multilingual quality is not evaluated.
Prefer 2–10 minute sections for this MVP; whole-lecture coverage is not guaranteed.

For reusable ASR, independently of notes:

```bash
uv run lecture-notes transcribe /path/to/lecture.mp4 \
  --start 0 --end 180 --output runs/transcript.json
uv run lecture-notes run --transcript runs/transcript.json \
  --task "Make study notes." --output runs/notes.md
```

Optional terminology/context: `--context glossary.md` (UTF-8 text, maximum 12,000
characters). Context is explicitly marked as non-lecture evidence. PDF ingestion
is not implemented; the supplied conspect is used only as evaluation reference.

### Include handwritten or on-screen material

Install FFmpeg and run Ollama with the notes and vision models. The models are
selected independently via `--model` and `--vision-model`.

```bash
ollama pull qwen3:4b
ollama pull qwen2.5vl:3b
uv run lecture-notes run --variant m2_loop_vision \
  --media /path/to/lecture.mp4 --start 0 --end 180 \
  --task "Make study notes with definitions and worked examples." \
  --output runs/vision-demo/notes.md
```

FFmpeg saves the first decoded frame in each five-second interval, starting at
the requested clip start. A clip shorter than five seconds yields one screenshot
when it contains a decodable frame. The vision model receives small batches of
screenshots and nearby ASR text and extracts timestamped observations for the
notes loop. Sampling is time-based, so page changes and scrolls between samples
can be missed. If the run omits `--end`, it ends at the transcript's last segment.

To reuse a transcript, replace `--media lecture.mp4` with
`--transcript transcript.json --video lecture.mp4`. Both files must use the same
timeline. The trace contains the submitted images and extracted observations.
Statistics include frame count, vision calls, and vision latency.

### GPU ASR

Add `--device cuda` when CUDA 12 and cuDNN 9 are installed. The tested machine
already has these libraries. On a clean CUDA-capable machine, one option is:

```bash
uv pip install nvidia-cublas-cu12==12.8.4.1 nvidia-cudnn-cu12==9.10.2.21
export LD_LIBRARY_PATH="$(uv run python -c 'import importlib.util; print(":".join(str(next(iter(importlib.util.find_spec(m).submodule_search_locations)))+"/lib" for m in ("nvidia.cublas", "nvidia.cudnn")))')${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
uv run lecture-notes transcribe /path/to/lecture.mp4 \
  --device cuda --output runs/gpu-transcript.json
```

If library discovery fails, use the CPU default; frozen-sample evaluation does not
need ASR or CUDA. ASR uses batched inference (GPU batch 16, CPU batch 4).

## Evaluation and tests

```bash
uv run pytest -q
uv run lecture-notes eval --output runs/eval-smoke --limit 2
uv run lecture-notes eval --output runs/eval-full --judge
```

Without video, evaluation runs `m2_loop`, `lean_loop`, `claim_check`, and the
`one_call_baseline`. Restrict a smoke run with, for example,
`--variants lean_loop claim_check --limit 2`. Use `--timeout 600` on slower CPU
machines. Key-claim labels are loaded from `eval/key_claims.json` and must be marked
team-verified there before measured results are reported.

The same frozen tasks and source intervals are given to the agent and one-call
baseline. Expected concepts are **not** passed to either. `--judge` adds a separate,
fallible local grounding/clarity assessment. It does not influence notes.
Evaluation emits per-task notes/traces/statistics, `results.json`, and `summary.json`.
Use a new output directory each time. See [the M2 report](docs/M2_REPORT.md) for
results, sample provenance, limitations, and three annotated failure traces.

With the original recording on the frozen sample's timeline, compare the M3
winner with its multimodal variant using the same transcript, tasks, and notes
model:

```bash
uv run lecture-notes eval --video /path/to/original-lecture.mp4 \
  --output runs/eval-vision --limit 2
```

With `--video`, the default variants are `m2_loop` and `m2_loop_vision`.
Remove `--limit 2` for all 20 tasks. The optional judge uses the transcript and
the vision model's extracted observations for the multimodal variant, so its
score does not independently verify image recognition.

**First measured results (20 section tasks):** agent finished 19/20; the
structure-and-coverage success proxy passed 19/20 versus baseline 15/20.
Lexical coverage was 97.5% versus 100%; mean generation latency 8.40 s versus
5.16 s. The loop helps formatting, but a factual-quality improvement is **not
established**. These are one-recording results, not general accuracy estimates.

If a long evaluation is interrupted, resume without losing completed tasks:

```bash
uv run lecture-notes eval --output runs/eval-full --judge --resume
```

Use the same sample/model/options. Incomplete attempts are archived under
`interrupted/`, not overwritten or counted as successful tasks.

See the [M3 report](docs/M3_REPORT.md) for the pre-registered mechanisms, four-way
measured comparison, per-task costs, pass³ analysis, and rational winner selection. Committed M3 artifacts
live under `eval/m3_results/`, `eval/m3_passk_run{2,3}/`, and
`eval/m3_others_passk_run{2,3}/`.
The [M3 recording script](docs/M3_RECORDING_SCRIPT.md) gives a timed 3–5 minute
voiceover and exact commands for showing two variants on the same task live.

## How this relates to M1

| M1 proposal | M2 implementation / reason |
|---|---|
| Qwen3-Omni-30B, Qwen3-ASR, VideoLLaMA | Qwen3 4B Q4_K_M via Ollama and Whisper small.en: faster setup and measurement within the time budget. Exact tested metadata is in `eval/results/runtime.json`; Ollama tags can change. |
| Act → reason → write → observe/revise | Model-selected `read_transcript`, `search_transcript`, `save_notes`, `finish`; draft feedback can trigger another read or revision. |
| Short-term memory and scratchpad | Visible conversation history, tool observations, current Markdown draft. No hidden chain-of-thought is requested or logged. |
| Long-term course knowledge base | Deferred; saved transcript/notes artifacts are not an automatic retrieval system. |
| Audio/video synchronization | The optional multimodal variant adds timestamped observations from sampled frames alongside timestamped ASR. |
| Speaker mapping, PDFs, web research | Deferred rather than superficially implemented. No diarization or web tools. |

Safety/recovery: tools have fixed capabilities, bounded observations, interval and
argument validation, recoverable tool errors/empty search results, a bounded model
retry, HTTP timeouts, and a maximum of 10 decisions by default (`--max-steps`).
The model cannot execute shell commands or choose arbitrary output paths.
Local API defaults to `http://127.0.0.1:11434`; override with `OLLAMA_HOST`.
Do not expose Ollama publicly; transcripts can contain private information.
