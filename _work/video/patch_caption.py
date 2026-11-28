"""Caption bar: evaluate() passes one argument, so send an object."""
import io
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "harness.py")
src = io.open(PATH, encoding="utf-8", newline="").read()

src = src.replace('CAPTION_JS = """\n(text, rtl) => {', 'CAPTION_JS = """\n({text, rtl}) => {')
src = src.replace('        self.page.evaluate(CAPTION_JS, [text, self.rtl if rtl is None else rtl])',
                  '        self.page.evaluate(CAPTION_JS, {"text": text, "rtl": self.rtl if rtl is None else rtl})')

io.open(PATH, "w", encoding="utf-8", newline="").write(src)
print("caption fixed:", '({text, rtl}) =>' in src)
