import base64, tempfile, unittest, wave
from pathlib import Path
from autopilot import production
from autopilot.cinematic_media import GeminiMedia, MediaError, generate_visuals

class ProductionTests(unittest.TestCase):
    def test_caps_per_profile(self):
        items = [{"profile":"hindi_shorts","status":"awaiting_approval"}]*3
        self.assertFalse(production.should_generate(items,"hindi_shorts"))
        self.assertTrue(production.should_generate(items,"english_long"))
        self.assertTrue(production.should_generate([dict(items[0],demo=True)]*3,"hindi_shorts"))
    def test_memory_skips_demo(self):
        self.assertEqual(production.story_memory([{"topic":"demo","demo":True},{"topic":"original","premise":"p"}])[0]["topic"],"original")
    def test_chapters(self):
        self.assertEqual(production.chapters([20]*6),["00:00 The first clue","00:40 The mystery deepens","01:20 The revelation"])
    def test_visual_report(self):
        r=production.visual_report([{"kind":"ai_image"},{"kind":"illustration"}],["forest","forest"])
        self.assertEqual(r["repeated_queries"],1)
        self.assertEqual(r["sources"]["ai_image"],1)
    def test_speech_wav(self):
        class Response:
            status_code=200
            def json(self):
                return {"candidates":[{"content":{"parts":[{"inlineData":{"mimeType":"audio/L16;rate=24000","data":base64.b64encode(b"\x01\x00"*24000).decode()}}]}}]}
        class Session:
            def post(self,*args,**kwargs):
                self.payload=kwargs["json"]; return Response()
        session=Session()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"voice.wav"
            GeminiMedia("test-key",session).speech("test-model","Hindi")("नमस्ते",p)
            with wave.open(str(p),"rb") as w:
                self.assertEqual(w.getframerate(),24000)
                self.assertEqual(w.getnframes(),24000)
        self.assertEqual(session.payload["generationConfig"]["responseModalities"],["AUDIO"])
    def test_image_budget_and_reference(self):
        class Fake:
            def __init__(self): self.refs=[]
            def image(self,model,prompt,aspect,out,reference):
                self.refs.append(reference); Path(out).write_bytes(b"fake")
        m=Fake()
        with tempfile.TemporaryDirectory() as d:
            rows=generate_visuals(m,"model",{"logline":"story","scenes":[{}]*3},["a","b","c"],d,max_calls=2)
            self.assertEqual(len(m.refs),2)
            self.assertIsNone(m.refs[0])
            self.assertIsNotNone(m.refs[1])
            self.assertIsNone(rows[2]["path"])

    def test_original_channel_reserve(self):
        import random
        from autopilot import config, profiles, reserve, scriptgen
        for name, count in [("hindi_shorts",3),("english_long",1)]:
            settings=profiles.select_profile(config.load_settings("/nonexistent"),name)
            recent=[]
            for _ in range(count):
                topic, script=reserve.reserve_story(settings,recent,random.Random(3))
                self.assertEqual(scriptgen.validate_script(script,settings),[])
                self.assertNotIn(topic["topic"],recent)
                recent.append(topic["topic"])
            from autopilot.llm import GeminiUnavailable
            with self.assertRaises(GeminiUnavailable):
                reserve.reserve_story(settings,recent,random.Random(3))

    def test_multilingual_title_thumbnail_lint(self):
        from autopilot.skills.title import check, words
        for phrase in ("काली रात", "पुराना किला", "تاریخ کا راز"):
            self.assertEqual(words(phrase), phrase.split())
        self.assertEqual(words("OLD Fort"), ["old", "fort"])
        for title, thumb in [("पुराना किला 1857", "किला"), ("تاریخ کا راز 1857", "راز")]:
            self.assertIn("duplicate", {code for code, _ in check(title, thumb)["issues"]})
        self.assertIn("thumb-length", {code for code, _ in check("1857 की कहानी", "एक दो तीन चार")["issues"]})
        self.assertNotIn("thumb-length", {code for code, _ in check("1857 की कहानी", "एक दो तीन")["issues"]})

    def test_media_malformed_response_is_recoverable(self):
        class Response:
            status_code = 200
            def __init__(self, payload): self.payload = payload
            def json(self):
                if isinstance(self.payload, Exception): raise self.payload
                return self.payload
        class Session:
            def __init__(self, payload): self.payload = payload
            def post(self, *args, **kwargs): return Response(self.payload)
        bad = [ValueError("bad JSON"), None, [], {"candidates": None},
               {"candidates": [None, {"content": {"parts": [None, {"inlineData": []}]}}]},
               {"candidates": [{"content": {"parts": [{"inlineData": {
                   "mimeType": "audio/L16", "data": "!!!"}}]}}]}]
        for payload in bad:
            with self.subTest(payload=payload):
                with self.assertRaises(MediaError):
                    GeminiMedia("test-key", Session(payload)).request("test-model", [], {}, "audio")

    def test_invalid_speech_wav_is_recoverable(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "voice.wav"
            with patch.object(GeminiMedia, "request", return_value=("audio/wav", b"RIFF" + b"0" * 5000)):
                with self.assertRaises(MediaError):
                    GeminiMedia("test-key").speech("test-model", "Hindi")("test", p)
            self.assertFalse(p.exists())

    def test_full_voice_fallback_never_mixes_providers(self):
        from autopilot import tts
        calls = []
        def write(out, rate, sample):
            with wave.open(str(out), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
                w.writeframes(sample * rate)
        def primary(text, out):
            calls.append(("primary", text))
            if text == "second": raise MediaError("provider unavailable")
            write(out, 24000, b"\x01\x00")
        def fallback(text, out):
            calls.append(("fallback", text))
            write(out, 16000, b"\x02\x00")
        with tempfile.TemporaryDirectory() as d:
            result = tts.synthesize_with_fallback(["first","second","third"], d, primary, fallback,
                                                   "gemini_tts", "espeak_preview")
            self.assertEqual(result["source"], "espeak_preview")
            self.assertEqual(calls, [("primary","first"),("primary","second"),
                                    ("fallback","first"),("fallback","second"),("fallback","third")])
            with wave.open(result["wav"], "rb") as w:
                self.assertEqual(w.getframerate(), 16000)
                self.assertNotIn(b"\x01\x00", w.readframes(w.getnframes()))

    def test_voice_fallback_not_used_when_primary_succeeds(self):
        from unittest.mock import patch
        from autopilot import tts
        with patch.object(tts, "synthesize_all", return_value={"duration": 1}) as synth:
            result = tts.synthesize_with_fallback(["first"], ".", object(), object(), "gemini_tts")
        self.assertEqual(result["source"], "gemini_tts")
        synth.assert_called_once()

    def test_fixed_character_reference_used_for_every_shot(self):
        from PIL import Image
        class Fake:
            def __init__(self): self.refs=[]; self.prompts=[]
            def image(self, model, prompt, aspect, out, reference):
                self.refs.append(reference); self.prompts.append(prompt)
                Path(out).write_bytes(b"fake")
        with tempfile.TemporaryDirectory() as d:
            approved = Path(d) / "approved.png"
            Image.new("RGB", (512, 512), "blue").save(approved)
            media = Fake()
            rows = generate_visuals(media, "model", {"logline":"story","scenes":[{},{}]},
                                    ["a","b"], Path(d)/"shots", character_reference=approved)
            self.assertEqual(media.refs, [approved,approved])
            self.assertTrue(all(row["character_reference_used"] for row in rows))
            self.assertTrue(all("fixed identity reference" in prompt for prompt in media.prompts))

    def test_missing_character_reference_does_not_invent_identity(self):
        class Fake:
            def image(self,*args): raise AssertionError("must not generate an unapproved identity")
        with tempfile.TemporaryDirectory() as d:
            rows = generate_visuals(Fake(), "model", {"logline":"story","scenes":[{}]},
                                    ["a"], Path(d)/"shots", character_reference=Path(d)/"missing.png")
            self.assertIsNone(rows[0]["path"])
            self.assertFalse(rows[0].get("character_reference_used",False))
