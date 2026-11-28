"""Record chapter marks with each video so the reports can link to the moment."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harness.py")
src = io.open(PATH, encoding="utf-8", newline="").read()

# imports
if "import json\nimport time" not in src:
    src = src.replace("import os\nimport shutil\nimport subprocess\nimport sys",
                      "import json\nimport os\nimport shutil\nimport subprocess\nimport sys\nimport time")

# state on init
src = src.replace("""        os.makedirs(RAW, exist_ok=True)
        os.makedirs(OUT, exist_ok=True)""",
"""        os.makedirs(RAW, exist_ok=True)
        os.makedirs(OUT, exist_ok=True)
        self.chapters = []
        self._started_at = None""")

# start clock
src = src.replace("""        self.page = self.context.new_page()
        return self""",
"""        self.page = self.context.new_page()
        self._started_at = time.time()
        return self""")

# write sidecar on exit
src = src.replace("""        if path and os.path.exists(path):
            self._to_mp4(path)""",
"""        if self.chapters:
            sidecar = os.path.join(OUT, f"{self.name}.chapters.json")
            with open(sidecar, "w", encoding="utf-8") as fh:
                json.dump(self.chapters, fh, ensure_ascii=False, indent=1)
            print(f"  chapters: {sidecar}")
        if path and os.path.exists(path):
            self._to_mp4(path)""")

# log each caption
src = src.replace("""    def caption(self, text, rtl=None):
        self.page.evaluate(CAPTION_JS, {"text": text, "rtl": self.rtl if rtl is None else rtl})""",
"""    def caption(self, text, rtl=None):
        if self._started_at:
            self.chapters.append({"t": round(time.time() - self._started_at, 1), "text": text})
        self.page.evaluate(CAPTION_JS, {"text": text, "rtl": self.rtl if rtl is None else rtl})""")

io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("harness: chapter marks enabled")
