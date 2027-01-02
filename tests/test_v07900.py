# -*- coding: utf-8 -*-
"""test_v07900 — 0.79 现代 UI 组件:details name / popover / base-select / closedby。"""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)

from engine import kit, render, ui2026  # noqa: E402


class TestUI2026(unittest.TestCase):
    def test_accordion(self):
        h = ui2026.accordion([{"q": "问一", "a": "答一"}, {"q": "问二", "a": "答二"}], "faq-x")
        self.assertEqual(h.count('<details class="acc" name="faq-x">'), 2)
        self.assertIn("<summary>问一</summary>", h)
        self.assertIn("答二", h)

    def test_popover_menu(self):
        h = ui2026.popover_menu("打开", [{"label": "甲", "href": "#a"}, {"label": "乙", "href": "#b"}], "m-1")
        self.assertIn('popovertarget="m-1"', h)
        self.assertIn('id="m-1" popover', h)
        self.assertIn("anchor-name:--m-1", h)
        self.assertIn("position-anchor:--m-1", h)
        self.assertIn('href="#a"', h)

    def test_audit_clean_and_bad(self):
        self.assertEqual(ui2026.audit_ui2026(
            '<details class="acc" name="x"></details>'
            '<button popovertarget="m"></button><script>if (\'popover\' in HTMLElement.prototype){}</script>'
            '<style>@supports (appearance: base-select){select{appearance:base-select}}</style>'), [])
        rules = {x["rule"] for x in ui2026.audit_ui2026(
            '<details class="acc"></details><button popovertarget="m"></button>'
            '<style>select{appearance:base-select}</style>')}
        self.assertEqual(rules, {"accordion-no-name", "unguarded-popover", "unguarded-base-select"})

    def test_kit_guards(self):
        html = render.render({"schema": "aesthete.doc/1", "world": "docs", "h1": "T", "lead": "x",
                              "sections": [{"id": "faq", "title": "FAQ", "type": "accordion",
                                            "items": [{"q": "Q", "a": "A"}]},
                                           {"id": "res", "title": "R", "type": "menu",
                                            "items": [{"label": "L", "href": "#"}]},
                                           {"id": "f", "title": "F", "type": "form", "fields": [
                                               {"name": "s", "label": "S", "type": "select", "options": ["a"]}]}]})
        self.assertIn("@supports (appearance: base-select)", html)
        self.assertIn('closedby="any"', html)
        self.assertIn("'popover' in HTMLElement.prototype", html)
        self.assertEqual(ui2026.audit_ui2026(html), [])

    def test_demo_page_clean(self):
        html = open(os.path.join(ROOT, "docs", "demo", "ui-2026.html"), encoding="utf-8").read()
        self.assertEqual(ui2026.audit_ui2026(html), [])
        self.assertIn('name="faq-1"', html)


if __name__ == "__main__":
    unittest.main()
