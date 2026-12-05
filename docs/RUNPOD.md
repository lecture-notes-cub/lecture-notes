# RunPod configuration for Lecture Notes

Use this configuration for the [vision branch](https://github.com/lecture-notes-cub/lecture-notes/tree/vision). It covers the test suite, the comparison on the frozen transcript, and GPU transcription from a new recording.

## Pod settings

| Setting | Recommended value |
|---|---|
| Pod type | Secure Cloud, GPU Pod, On-Demand |
| GPU | 1 × NVIDIA A100 80 GB PCIe to match the supplied configuration. For timing comparisons with archived M3 results, select A100 SXM4 80 GB if available and record the actual GPU. |
| Host driver | RunPod-managed NVIDIA driver with CUDA 12.8 support. The previously observed driver, 595.112.07, is suitable. |
| Container image | `runpod/base:2.1.1-cuda1281-ubuntu2404` |
| Image architecture and runtime | Linux amd64, Ubuntu 24.04 LTS, CUDA 12.8.1 |
| Python | 3.12 using the repository's `uv.lock` |
| CPU and RAM | If selectable, aim for at least 8 vCPUs and 32 GB RAM. These are sizing estimates. RunPod assigns the host CPU and RAM with the offer. |
| Container disk | 30 GB for OS packages and ephemeral working files |
| Network volume | Attach the existing standard network volume at `/workspace`. For a new one, start at 100 GB to hold the original video, model caches, and multiple runs with image traces. |
| Data center | Use the location shown for the existing volume in RunPod. Select `CA-MTL-3` if the console confirms the volume and GPU are available there. |
| Access and startup | Keep the image's default startup. Add your SSH public key and use RunPod's SSH connection. For SCP, enable SSH over exposed TCP with container port `22/tcp`. Leave HTTP ports empty and bind Ollama to `127.0.0.1:11434`. |

The published amd64 image digest is `sha256:97ea50731a4f2dc9b673d83612314f2c47fb2d6718fd38e6d6945c798ea0b1d8`. [Published RunPod base image](https://hub.docker.com/layers/runpod/base/2.1.1-cuda1281-ubuntu2404/images/sha256-97ea50731a4f2dc9b673d83612314f2c47fb2d6718fd38e6d6945c798ea0b1d8)

If RunPod reports no matching hosts for CUDA 12.8, select CUDA 13.2 in the compute filter and use `runpod/base:2.1.1-cuda1320-ubuntu2404` if the GPU is available under that filter. The tests and frozen-transcript evaluation use the same commands. For optional GPU transcription, install the CUDA 12 cuBLAS and cuDNN packages below even on the CUDA 13.2 image. [CUDA 13.2 base image](https://hub.docker.com/layers/runpod/base/2.1.1-cuda1320-ubuntu2404/images/sha256-d4afaa81a3d20a558c085493fafb30eacc60b5173c82d66f648dec3668d8789b)

CUDA 13.2 was the host driver's reported capability. The container uses CUDA 12.8.1, and GPU ASR needs CUDA 12 cuBLAS and cuDNN 9. FFmpeg samples video on the CPU, Ollama runs the two language models on the GPU, and CTranslate2 runs Whisper on the GPU when requested. The historical CPU and RAM figures describe that machine. [NVIDIA CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/latest/why-cuda-compatibility.html), [faster-whisper GPU requirements](https://github.com/SYSTRAN/faster-whisper#gpu)

Regional network volumes are tied to the selected data center and replace the Pod's default disk at `/workspace`. Keep recordings, models, and outputs there so they survive Pod replacement. [RunPod network volumes](https://docs.runpod.io/storage/network-volumes#network-volumes-for-pods), [RunPod SSH](https://docs.runpod.io/pods/configuration/use-ssh)

## Install and test

Run these commands in the Pod's Bash terminal as the image's root user. The base image includes `uv`.

```bash
apt-get update
apt-get install -y --no-install-recommends ca-certificates curl ffmpeg git zstd tmux
cd /workspace
git clone --branch vision --single-branch https://github.com/lecture-notes-cub/lecture-notes.git
cd /workspace/lecture-notes
export RUNTIME_DIR=/workspace/lecture-notes-runtime
export UV_CACHE_DIR="$RUNTIME_DIR/uv-cache"
export HF_HOME="$RUNTIME_DIR/huggingface"
export PATH="$RUNTIME_DIR/ollama-0.40.16/bin:$PATH"
export OLLAMA_MODELS="$RUNTIME_DIR/ollama-models"
export OLLAMA_HOST=127.0.0.1:11434
mkdir -p "$OLLAMA_MODELS" "$HF_HOME" "$RUNTIME_DIR/logs" /workspace/media

nvidia-smi
uv --version
ffmpeg -version | head -n 1
uv sync --frozen --python 3.12 --extra dev
uv run --no-sync pytest -q
```

If the repository is already on the volume, enter the existing checkout and select `vision` instead of cloning again. Reapply the exports when opening a fresh SSH shell. The tests use fixtures and scripted model replies. The video tests need FFmpeg. A running Ollama server and the original lecture video are needed for the real evaluation.

## Start Ollama and run the evaluation

Use Ollama 0.40.16 to match the archived M3 runtime. The Linux release archive installs into the persistent runtime directory. [Ollama Linux installation](https://docs.ollama.com/linux), [Ollama 0.40.16 assets](https://github.com/ollama/ollama/releases/expanded_assets/v0.40.16)

```bash
mkdir -p "$RUNTIME_DIR/ollama-0.40.16"
curl -fL --retry 3 \
  https://github.com/ollama/ollama/releases/download/v0.40.16/ollama-linux-amd64.tar.zst \
  -o "$RUNTIME_DIR/ollama-linux-amd64.tar.zst"
printf '%s  %s\n' \
  87bfafb2acbc89b2e6a1be0a9043de6aa75fb450696f86bc426e65fc448f788d \
  "$RUNTIME_DIR/ollama-linux-amd64.tar.zst" | sha256sum --check &&
  tar --zstd -xf "$RUNTIME_DIR/ollama-linux-amd64.tar.zst" -C "$RUNTIME_DIR/ollama-0.40.16"

nohup ollama serve > "$RUNTIME_DIR/logs/ollama.log" 2>&1 &
```

Once `curl -fsS http://127.0.0.1:11434/api/version` returns `0.40.16`, pull both models. Check the log above if the server fails to start.

```bash
ollama pull qwen3:4b
ollama pull qwen2.5vl:3b
```

Upload the original recording to `/workspace/media/lecture.mp4`. Use the original timeline from the start of the recording. The repository's `scripts/fetch_lecture.sh` fetches audio only. The frozen transcript already exists in the repository, so the variant comparison can reuse it directly.

```bash
export LECTURE_VIDEO=/workspace/media/lecture.mp4
ffprobe -v error -select_streams V:0 \
  -show_entries stream=codec_name,width,height:format=duration "$LECTURE_VIDEO"

RUN_DIR="runs/runpod-smoke-$(date -u +%Y%m%dT%H%M%SZ)"
printf 'Evaluation output directory: %s\n' "$RUN_DIR"
uv run --no-sync lecture-notes eval \
  --video "$LECTURE_VIDEO" \
  --variants m2_loop m2_loop_vision \
  --model qwen3:4b --vision-model qwen2.5vl:3b \
  --limit 2 --timeout 600 --output "$RUN_DIR"

ollama ps
```

Check that both variants produce notes, that the vision runs have nonzero frame counts, and that `ollama ps` reports GPU placement. Use a fresh output directory and omit `--limit 2` for the full 20-task comparison. Long evaluations can run in `tmux`. To resume an interrupted run, repeat its original command with the same output path and `--resume`. The run records model metadata, the video hash, and per-task traces. The archived [M3 runtime](../eval/m3_results/runtime.json) records the historical Qwen3 digest and reports A100 SXM4 hardware.

## Optional GPU transcription from a recording

Use this path for processing new media end to end. The CUDA library pins are the ones documented by the project. Set their library paths before starting Python. The command below uses the multilingual Whisper `small` model for the Russian benchmark recording. `small.en` is the historical ASR setting and remains the CLI default.

```bash
uv sync --frozen --python 3.12 --extra dev --extra audio
uv pip install nvidia-cublas-cu12==12.8.4.1 nvidia-cudnn-cu12==9.10.2.21
cuda_asr_libs="$(uv run --no-sync python -c \
  'from pathlib import Path; import nvidia.cublas, nvidia.cudnn; print(":".join(str(Path(next(iter(module.__path__))) / "lib") for module in (nvidia.cublas, nvidia.cudnn)))')"
export LD_LIBRARY_PATH="$cuda_asr_libs${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

uv run --no-sync lecture-notes run \
  --variant m2_loop_vision --media "$LECTURE_VIDEO" \
  --start 184.35 --end 331.6 \
  --device cuda --asr-model small \
  --model qwen3:4b --vision-model qwen2.5vl:3b --timeout 600 \
  --task "Make study notes on conditional probability and independence." \
  --output "runs/runpod-gpu-media-$(date -u +%Y%m%dT%H%M%SZ)/notes.md"
```

The real-video smoke command verifies the selected Pod, Ollama runner, and image processing together.
