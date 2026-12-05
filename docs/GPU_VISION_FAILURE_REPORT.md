# Qwen2.5VL GPU inference investigation

## Outcome

The evaluation framework now preserves failed task traces, records partial vision metrics, continues through all frozen tasks, and unloads the Qwen2.5VL runner after each task. Sampled frames are also normalized to JPEG quality 85. This made all eight t01 vision batches complete on the A100.

This is a partial mitigation, not a complete fix. In a full 20-task run with quality 85 and a fresh runner for each task, 2 tasks finished, 1 reached the existing agent step limit, and 17 stopped during vision inference with Ollama's empty response. The frame encoding and model parameters remain fixed across that run. A uniform image transformation that makes the current Ollama CUDA path reliable across the whole frozen dataset was not found.

The behavior matches [Ollama issue #18369](https://github.com/ollama/ollama/issues/18369): particular JPEG byte streams trigger a GPU-specific multimodal inference failure that appears as an empty grammar stack when structured output is enabled. The issue reports that the grammar is incidental, text-only calls work, and a failed process can continue failing on later inputs. Our exact t01 reproduction also failed with the schema removed; disabling Flash Attention did not resolve it. The local CPU control was stopped before completion because the image prompt was progressing too slowly, so CPU behavior on this RunPod remains unconfirmed.

## Environment

- GPU: NVIDIA A100 80GB PCIe, 81,920 MiB, driver 595.112.07.
- Ollama: 0.40.16; Flash Attention enabled for the GPU evaluation.
- Models: `qwen3:4b` (`359d7dd4bcda`) and `qwen2.5vl:3b` (`fb90415cde1e`).
- Python: 3.12.3; Pillow: 13.0.0.
- Peak sampled GPU memory during the run: 10,377 MiB; sampled utilization reached 100%.
- Frozen task and transcript hashes match the archived M3 benchmark.

## Controlled diagnostics

| Condition | Result |
| --- | --- |
| Original t01 batch, frames 244.360–259.360s, q=3 JPEG | GPU failure; empty response / grammar error |
| Original t01 frames individually | 244.360s failed; the other three succeeded |
| Same original t01 batch without JSON schema | Still failed (HTTP 500) |
| Original t01 batch, Pillow JPEG q80, q84, q85, q86, q90 | Succeeded on GPU |
| Original t01 batch, Pillow JPEG q95 or lossless PNG | Failed on GPU |
| Original t01 batch with Flash Attention disabled | Failed on GPU |
| FFmpeg q=4 / q=5 | Fixed one t01 batch but failed on other t01 batches |
| Uniform Pillow q85, preserving source chroma subsampling | All eight t01 batches succeeded |
| Exact t02 first batch, fresh server and successful text control; q80, q84, q85, q86, q90, q95 | All six failed on GPU |
| Exact q85 t02 frames individually | 331.600s and 336.600s succeeded; 341.600s and 346.600s failed |
| q85 4:4:4 / 4:2:2 for t02 frame 341.600s individually | Succeeded; the corresponding four-frame batch still failed |
| CPU control | Incomplete; stopped before an inference result |

The per-image tests show why changing JPEG quality alone is not a universal fix: success varies with the exact frame and encoding. The diagnostic matrix includes requests, raw responses, frame hashes, and fresh-server logs under `/workspace/results/lecture-notes/vision-evaluation/diagnostics/`.

## Evaluation results

| Metric | Vision, q85 task-isolated run | Archived non-vision M3 `m2_loop` | Archived baseline |
| --- | ---: | ---: | ---: |
| Frozen tasks completed | 2/20 (10%) | 20/20 (100%) | 20/20 (100%) |
| Vision inference errors | 17/20 | — | — |
| Step-limit failures | 1/20 | 0/20 | 0/20 |
| Task-success proxy | 2/20 | 20/20 | 17/20 |
| M3-success proxy | 2/20 | 18/20 | 16/20 |
| Mean concept coverage | 10.0% | 96.25% | 98.75% |
| Mean key-claim score* | 25.0% | 66.7% | 79.2% |
| Mean model calls/task | 0.80 | 4.15 | 1.00 |
| Mean tokens/task | 25,485 | 7,092 | 1,681 |
| Mean execution time/task | 51.41s | 10.65s | 5.48s |
| Mean vision calls/task | 3.40 attempted | — | — |
| Mean sampled frames/task | 56.95 | — | — |

\* Key claims are annotated for only four tasks. Vision-run aggregate quality and cost figures are not directly comparable to the non-vision benchmark because 18 tasks did not yield notes; failed attempts still contribute sampled frames, tokens, and elapsed time. The successful t01-only run passed the task, structure, concept, and key-claim proxies (all 100%); it used 30 frames, 8 vision calls, 85.50s vision latency, 73,710 total tokens, and 122.41s total latency. Its local judge returned a 0.875 faithfulness proxy and clarity 4/5.

The current results do not establish that vision improves note quality or justifies its extra compute. Most tasks failed before note generation. Full task-level results, notes, traces, GPU samples, logs, and comparison inputs are in `/workspace/results/lecture-notes/vision-evaluation/`.

## Changes in this commit

- Pin Pillow 13.0.0 and normalize every extracted frame to JPEG quality 85 while preserving timestamps, resolution, and source chroma subsampling. This is validated for all t01 batches, but not for all benchmark tasks.
- Preserve task-level exceptions as failed results, include partial vision frame/call counts, and continue to later frozen tasks.
- Unload the vision model after each evaluated task to limit state carryover. Fresh task runners did not eliminate the image-specific failures.
- Retain all complete evaluation attempts and diagnostics in persistent storage; these large artifacts are intentionally outside Git.

## Reproduction

Start Ollama with Flash Attention enabled:

```bash
source /root/.config/lecture-notes/env.sh
export OLLAMA_FLASH_ATTENTION=1
ollama serve
```

Run the full evaluation with the unchanged frozen sample and models:

```bash
source /root/.config/lecture-notes/env.sh
/root/venvs/lecture-notes/bin/lecture-notes eval \
  --video /workspace/media/lecture.mp4 \
  --variants m2_loop_vision \
  --model qwen3:4b --vision-model qwen2.5vl:3b \
  --judge --timeout 600 \
  --output /workspace/results/lecture-notes/vision-evaluation/reproduction
```

The output directory must be new. The run records each task result as it completes and continues after task errors.
