import random
import unittest
from autopilot import config, research, render, scriptgen

class CinematicUpgradeTests(unittest.TestCase):
    def test_language_and_long_prompt(self):
        settings = config.load_settings("/nonexistent")
        variety = {"subgenre":"mystery","structure":"reveal","visual_style":"rain"}
        settings["niche"]["language"] = "hi"
        p = scriptgen.build_script_prompt(settings, {}, variety)
        self.assertIn("Hindi in Devanagari", p)
        self.assertIn("vertical short-form", p)
        settings["niche"]["language"] = "en"
        settings["content"]["mode"] = "long"
        p = scriptgen.build_script_prompt(settings, {}, variety)
        self.assertIn("1200 spoken words", p)
        self.assertIn("horizontal long-form", p)

    def test_repeat_hindi_title(self):
        self.assertEqual(research.novelty("पुराना दरवाजा", "पुराना दरवाजा"), 0)

    def test_retry_duplicate(self):
        class LLM:
            def __init__(self): self.calls = 0
            def generate_json(self, prompt):
                self.calls += 1
                return {"candidates":[{"topic":"Old radio" if self.calls == 1 else "Silent lighthouse"}]}
        llm = LLM()
        result = research.pick_topic(llm, config.load_settings("/nonexistent"), ["Old radio"], [], {}, {"subgenre":"mystery","structure":"reveal"}, random.Random(0))
        self.assertEqual(result["topic"], "Silent lighthouse")
        self.assertEqual(llm.calls, 2)

    def test_distinct_camera_motion(self):
        filters = []
        for i in range(3):
            args = render.still_segment_args("image.jpg", 2, "out.mp4", motion=i)
            filters.append(args[args.index("-vf")+1])
        self.assertEqual(len(set(filters)), 3)


    def test_eased_camera_motion_renders_both_profiles(self):
        import shutil, subprocess, tempfile, json
        from pathlib import Path
        from PIL import Image, ImageDraw
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            self.skipTest("FFmpeg not installed")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            image = Image.new("RGB", (640,640), "navy")
            ImageDraw.Draw(image).rectangle((100,200,400,500), fill="orange")
            src = root / "image.jpg"; image.save(src)
            for w,h in [(180,320),(320,180)]:
                for motion in range(3):
                    dest = root / f"{w}-{motion}.mp4"
                    args = render.still_segment_args(src,1,dest,w=w,h=h,motion=motion)
                    subprocess.run(args,check=True,capture_output=True,timeout=30)
                    result = subprocess.run(["ffprobe","-v","error","-show_entries",
                        "stream=width,height,nb_frames","-of","json",str(dest)],
                        check=True,capture_output=True,text=True,timeout=10)
                    stream = json.loads(result.stdout)["streams"][0]
                    self.assertEqual((stream["width"],stream["height"],int(stream["nb_frames"])),(w,h,30))


    def test_dip_transition_preserves_frame_count(self):
        import shutil, subprocess, tempfile, json
        from pathlib import Path
        from PIL import Image
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            self.skipTest("FFmpeg not installed")
        with tempfile.TemporaryDirectory() as d:
            src = Path(d)/"src.jpg"; Image.new("RGB",(640,640),"white").save(src)
            dest = Path(d)/"fade.mp4"
            args = render.still_segment_args(src,1,dest,w=180,h=320)
            faded = render.transition_args(args,1,True,True)
            self.assertEqual(render.transition_args(args,1),args)
            subprocess.run(faded,check=True,capture_output=True,timeout=30)
            result = subprocess.run(["ffprobe","-v","error","-show_entries",
                "stream=nb_frames","-of","json",str(dest)],check=True,capture_output=True,text=True)
            self.assertEqual(int(json.loads(result.stdout)["streams"][0]["nb_frames"]),30)

if __name__ == "__main__":
    unittest.main()
