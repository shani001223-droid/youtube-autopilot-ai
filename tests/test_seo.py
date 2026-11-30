import unittest
from autopilot import config, seo
from tests.helpers import good_script


class SeoTests(unittest.TestCase):
    def test_choose_title_avoids_thumb_duplicate_and_length(self):
        r = seo.choose_title(["The Radio That Knew My Name And Everything About My Whole Life Story Today Now",
                              "The 3 AM radio voice", "3 AM: the radio said my name"], ["WRONG VOICE", "HE KNEW"])
        self.assertLessEqual(len(r["title"]), 60); self.assertIn(r["thumb_text"], ["WRONG VOICE", "HE KNEW"])
        self.assertLessEqual(len(r["thumb_text"].split()), 3)

    def test_clean_tags(self):
        t = seo.clean_tags(["#Horror", "horror", " Scary Stories ", "x" * 80] + [f"tag{i}" for i in range(40)])
        self.assertEqual(t[0], "Horror"); self.assertLessEqual(len(t), 15); self.assertLessEqual(sum(len(x) + 1 for x in t), 450)
        self.assertEqual(len({x.lower() for x in t}), len(t)); self.assertTrue(all(len(x) <= 30 for x in t))

    def test_description(self):
        s = config.load_settings("/nonexistent"); sc = good_script()
        d = seo.build_description(sc, "The 3 AM radio voice", ["Video by Jane on Pexels (https://pexels.com/@jane)"], s)
        first_two = "\n".join(d.splitlines()[:2]).lower()
        self.assertIn("radio", first_two); self.assertIn("Pexels", d); self.assertIn("fiction", d.lower()); self.assertLess(len(d), 5000)
        self.assertNotIn("<", d); self.assertNotIn(">", d)

    def test_query_test_reports_uncovered_queries(self):
        miss = seo.query_test("The 3 AM radio voice", "A night watchman hears his own voice on the radio.\nMore.",
                              ["radio voice story", "lighthouse mystery"])
        self.assertEqual(miss, ["lighthouse mystery"])

    def test_chapters_validator_follows_youtube_rules(self):
        ok = ["00:00 Intro", "00:20 Middle", "01:00 End"]
        self.assertTrue(seo.chapters_valid(ok))
        self.assertFalse(seo.chapters_valid(["00:05 Intro", "00:20 Middle", "01:00 End"]))   # must start at 00:00
        self.assertFalse(seo.chapters_valid(["00:00 Intro", "00:20 Middle"]))                 # at least three
        self.assertFalse(seo.chapters_valid(["00:00 A", "00:05 B", "01:00 C"]))               # each >= 10 s


    def test_multilingual_query_coverage(self):
        self.assertEqual(seo.query_test("पुराना किला", "रात की कहानी", ["किले का रहस्य", "पुराना किला", "कहानी"]), ["किले का रहस्य"])
        self.assertEqual(seo.query_test("پرانا قلعہ", "رات کی کہانی", ["پرانا قلعہ", "خفیہ دروازہ"]), ["خفیہ دروازہ"])

    def test_thumbnail_text_fits_both_aspect_ratios(self):
        from PIL import Image, ImageDraw
        from autopilot import thumbnail
        for w,h in [(1080,1920),(1280,720)]:
            d = ImageDraw.Draw(Image.new("RGB",(w,h)))
            y = int(h * (.62 if h > w else .55))
            available = int(h * .90) - y
            for words in [["MYSTERIOUS","ABANDONED","FORTRESS"],["रहस्यमयी","पुराना","किला"]]:
                font,lines = thumbnail._fit(d,words,int(w*.86),int(w*.16),max_height=available)
                self.assertLessEqual(len(lines)*int(font.size*1.25),available)
                self.assertTrue(all(d.textlength(line,font=font)<=int(w*.86) for line in lines))


if __name__ == "__main__":
    unittest.main()
