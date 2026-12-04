import base64
import json
import shutil
import subprocess

import pytest

from lecture_notes.agent import VISION_VARIANT
from lecture_notes.evaluation import evaluate
from lecture_notes.transcript import fingerprint
from lecture_notes.vision import _sample_frames
from test_agent import ScriptedModel, action


@pytest.fixture
def video(tmp_path):
    if not shutil.which("ffmpeg"):
        pytest.skip("FFmpeg is required for video integration tests.")
    path = tmp_path / "lecture.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi",
                    "-i", "testsrc=size=320x240:rate=10:duration=13",
                    "-c:v", "mpeg4", "-pix_fmt", "yuv420p", str(path)], check=True)
    return path


@pytest.mark.parametrize(("start", "end", "expected"), [
    (1.25, 1.85, [1.3]),
    (1.25, 11.85, [1.3, 6.3, 11.3]),
    (0, 5, [0]),
])
def test_video_sampling_uses_clip_timestamps(video, tmp_path, start, end, expected):
    frames = _sample_frames(video, start, end, tmp_path)
    assert [seconds for seconds, _ in frames] == pytest.approx(expected)
    assert all(start <= seconds < end and path.read_bytes().startswith(b"\xff\xd8")
               for seconds, path in frames)


def test_eval_vision_uses_short_task_frames_and_keeps_m2_control(video, tmp_path):
    transcript = tmp_path / "source.json"
    transcript.write_text(json.dumps({"segments": [{"start": 1.25, "end": 1.8, "text": "spoken context"}]}))
    sample = tmp_path / "tasks.json"
    sample.write_text(json.dumps({
        "transcript": transcript.name, "transcript_sha256": fingerprint(transcript),
        "tasks": [{"id": "short", "task": "Make notes", "start": 1.25, "end": 1.85,
                   "concepts": [{"name": "prior", "aliases": ["prior"]}]}],
    }))
    notes = "# Prior\n- The prior is shown as a worked formula alongside the spoken context. [00:00:01]"
    actions = [action("read_transcript", start=1.25, end=1.85),
               action("save_notes", markdown=notes), action("finish")]
    output = tmp_path / "results"
    variants = ("m2_loop", VISION_VARIANT)
    vision = ScriptedModel([{"observations": [{"frame": 1, "text": "The written prior is Beta(2, 3)."}]}])
    vision.model = "test-vision-model"
    summary = evaluate(sample, output, ScriptedModel(actions * 2), variants=variants,
                       video=video, vision_model=vision)
    assert summary["variants"][VISION_VARIANT]["mean_visual_frames"] == 1
    assert summary["vision_model"] == "test-vision-model"
    for variant in variants:
        rows = [json.loads(line) for line in
                (output / variant / "short.trace.jsonl").read_text(encoding="utf-8").splitlines()]
        requests = [r for r in rows if r["event"] == "model_request"]
        if variant == VISION_VARIANT:
            frame_message = requests[0]["messages"][-1]
            assert "spoken context" in frame_message["content"]
            assert len(frame_message["images"]) == 1
            assert base64.b64decode(frame_message["images"][0]).startswith(b"\xff\xd8")
            assert "[00:00:01] The written prior is Beta(2, 3)." in requests[1]["messages"][1]["content"]
        else:
            assert all("images" not in msg for req in requests for msg in req["messages"])
            assert "Timestamped video observations" not in requests[0]["messages"][1]["content"]
    resumed = evaluate(sample, output, ScriptedModel([]), resume=True, variants=variants,
                       video=video, vision_model=vision)
    assert resumed == summary
    with pytest.raises(ValueError, match="configuration"):
        evaluate(sample, output, ScriptedModel([]), resume=True, variants=variants,
                 video=video, vision_model=ScriptedModel([]))
