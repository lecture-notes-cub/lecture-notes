import argparse
import json
import subprocess
import sys
from pathlib import Path

from .agent import M3_VARIANTS, VARIANTS, VISION_VARIANT, run
from .model import Ollama
from .transcript import transcribe
from .vision import DEFAULT_VISION_MODEL


def main():
    parser = argparse.ArgumentParser(description="Local lecture notes: transcribe, run agent, evaluate.")
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("transcribe", help="Local ASR to reusable timestamped JSON")
    prep.add_argument("media", type=Path)
    prep.add_argument("--output", type=Path, required=True)
    prep.add_argument("--asr-model", default="small.en")
    prep.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    prep.add_argument("--start", type=float, default=0)
    prep.add_argument("--end", type=float)
    agent = sub.add_parser("run", help="Model-controlled notes agent (or one-call baseline)")
    source = agent.add_mutually_exclusive_group(required=True)
    source.add_argument("--transcript", type=Path)
    source.add_argument("--media", type=Path)
    agent.add_argument("--video", type=Path, help="Matching video when using a saved transcript with m2_loop_vision")
    agent.add_argument("--task", required=True)
    agent.add_argument("--output", type=Path, required=True)
    agent.add_argument("--start", type=float, default=0)
    agent.add_argument("--end", type=float)
    agent.add_argument("--context", type=Path, help="Optional UTF-8 glossary/context (.txt/.md)")
    agent.add_argument("--max-steps", type=int, default=10)
    choice = agent.add_mutually_exclusive_group()
    choice.add_argument("--variant", choices=VARIANTS, default="m2_loop")
    choice.add_argument("--baseline", action="store_true", help="Deprecated alias for --variant one_call_baseline")
    agent.add_argument("--asr-model", default="small.en")
    agent.add_argument("--device", choices=["cpu", "cuda"], default="cpu")
    agent.add_argument("--model", default="qwen3:4b")
    agent.add_argument("--vision-model", default=DEFAULT_VISION_MODEL, help="Local model for m2_loop_vision image analysis")
    agent.add_argument("--timeout", type=float, default=180, help="Model HTTP timeout in seconds")
    evaluate = sub.add_parser("eval", help="Frozen tasks: agent + baseline + metrics")
    evaluate.add_argument("--sample", type=Path, default=Path("eval/tasks.json"))
    evaluate.add_argument("--output", type=Path, required=True)
    evaluate.add_argument("--model", default="qwen3:4b")
    evaluate.add_argument("--video", type=Path, help="Original recording for the frozen sample's timestamps")
    evaluate.add_argument("--vision-model", default=DEFAULT_VISION_MODEL, help="Local model for m2_loop_vision image analysis")
    evaluate.add_argument("--variants", nargs="+", choices=VARIANTS, help="Variants to compare")
    evaluate.add_argument("--key-claims", type=Path,
                          help="Key-claim labels (default: key_claims.json beside the sample)")
    evaluate.add_argument("--timeout", type=float, default=180, help="Model HTTP timeout in seconds")
    evaluate.add_argument("--limit", type=int)
    evaluate.add_argument("--judge", action="store_true", help="Also run a local, fallible grounding/quality judge")
    evaluate.add_argument("--resume", action="store_true", help="Resume a matching interrupted evaluation; preserve partial traces")
    args = parser.parse_args()
    try:
        if args.command == "transcribe":
            transcribe(args.media, args.output, args.asr_model, args.device, args.start, args.end)
        elif args.command == "run":
            if not 1 <= args.max_steps <= 30:
                parser.error("--max-steps must be between 1 and 30")
            variant = "one_call_baseline" if args.baseline else args.variant
            if args.video and (not args.transcript or variant != VISION_VARIANT):
                parser.error("--video is for --transcript with --variant m2_loop_vision")
            video = (args.video or args.media) if variant == VISION_VARIANT else None
            if variant == VISION_VARIANT and video is None:
                parser.error("m2_loop_vision requires --media or --transcript with --video")
            transcript = args.transcript
            if args.media:
                transcript = args.output.with_suffix(".transcript.json")
                # ASR preparation is deterministic; the notes loop is model-controlled.
                transcribe(args.media, transcript, args.asr_model, args.device, args.start, args.end)
            context = args.context.read_text(encoding="utf-8") if args.context else ""
            if len(context) > 12000:
                parser.error("Context exceeds 12000 characters; supply a concise glossary.")
            if args.timeout <= 0:
                parser.error("--timeout must be positive")
            vision = Ollama(args.vision_model, timeout=args.timeout) if video else None
            stats = run(transcript, args.task, args.output, Ollama(args.model, timeout=args.timeout),
                        args.start, args.end, context, args.max_steps, variant=variant,
                        video=video, vision_model=vision)
            print(json.dumps(stats, indent=2))
            if stats["status"] != "finished":
                sys.exit(2)
        else:
            from .evaluation import evaluate
            if args.timeout <= 0:
                parser.error("--timeout must be positive")
            variants = args.variants or (("m2_loop", VISION_VARIANT) if args.video else M3_VARIANTS)
            vision = Ollama(args.vision_model, timeout=args.timeout) if args.video else None
            evaluate(args.sample, args.output, Ollama(args.model, timeout=args.timeout),
                     args.limit, args.judge, args.resume, variants, args.key_claims,
                     video=args.video, vision_model=vision)
    except (ValueError, OSError, RuntimeError, ImportError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
