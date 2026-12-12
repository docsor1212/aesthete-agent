# -*- coding: utf-8 -*-
"""test_v03800 — 0.38 无障碍语义闸(lint_page)。"""
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
LP = os.path.join(ROOT, "scripts", "lint_page.py")
TMP = tempfile.mkdtemp(prefix="t380_")
BOARD = '<meta name="aesthete-palette" content="EFF6E0,E0E6D3,01161E,2E7D5B">'


def w(name, body):
    p = os.path.join(TMP, name)
    open(p, "w", encoding="utf-8").write(body)
    return p


def lint(page, *extra):
    return subprocess.run([sys.executable, LP, page] + list(extra),
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


DOC = ("<!doctype html><html lang=\"zh-CN\"><head>%s<style>body{background:#EFF6E0;color:#01161E}"
       "p{font-size:13px}</style></head><body><main><h1>t</h1><p>x</p></main></body></html>" % BOARD)


class TestA11yGate(unittest.TestCase):
    def test_clean_doc_passes(self):
        r = lint(w("ok.html", DOC))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("无障碍", r.stdout)

    def test_missing_lang_p1(self):
        r = lint(w("nolang.html", DOC.replace(' lang="zh-CN"', "")))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("缺 lang", r.stdout)
        self.assertIn("P1", r.stdout)

    def test_no_main_and_multi_h1_p2(self):
        html = DOC.replace("<main>", "<div>").replace("</main>", "</div>") \
                  .replace("<h1>t</h1>", "<h1>t</h1><h1>u</h1>")
        r = lint(w("dup.html", html))
        self.assertEqual(r.returncode, 0, r.stdout)   # P2 不翻 rc
        self.assertIn("缺 <main>", r.stdout)
        self.assertIn("h1 数量=2", r.stdout)

    def test_fragment_skipped(self):
        """片段页(无 DOCTYPE)不判无障碍(素材片段/组件不给文档级闸)。"""
        r = lint(w("frag.html", "<div><h1>t</h1></div>" + \
                   '<style>body{background:#EFF6E0}</style>'))
        self.assertNotIn("无障碍", r.stdout)


if __name__ == "__main__":
    unittest.main()
