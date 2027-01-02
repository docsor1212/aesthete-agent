# -*- coding: utf-8 -*-
"""test_v07800 — 0.78 图表语法 2.0:五种确定性 SVG 图 + 渲染器接入。"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)

from engine import charts, render  # noqa: E402


class TestCharts(unittest.TestCase):
    def test_bar(self):
        h = charts.bar([{"label": "21", "value": 12}, {"label": "22", "value": 31},
                        {"label": "23", "value": 48}], title="增长", highlight=2)
        self.assertIn('role="img"', h)
        self.assertIn("<title", h)
        self.assertIn("<desc", h)
        self.assertIn("<details", h)
        self.assertEqual(h.count("<rect"), 3)
        self.assertIn('class="ch-accent"', h)
        self.assertEqual(h.count("ch-ink\""), 2)
        self.assertEqual(h, charts.bar([{"label": "21", "value": 12}, {"label": "22", "value": 31},
                                        {"label": "23", "value": 48}], title="增长", highlight=2))

    def test_stacked(self):
        h = charts.stacked([{"label": "A", "parts": [3, 5]}, {"label": "B", "parts": [6, 4]}],
                           ["甲", "乙"], title="堆叠")
        self.assertIn("ch-legend", h)
        self.assertIn("甲", h)
        self.assertIn('class="ch-ink"', h)
        self.assertIn('class="ch-accent"', h)
        self.assertIn(">8<", h)   # 合计直标
        self.assertIn(">10<", h)

    def test_scatter(self):
        h = charts.scatter([[1, 2], [2, 5], [3, 4]], x_label="样本", y_label="效应", title="散布")
        self.assertEqual(h.count("<circle"), 3)
        self.assertIn("横轴：样本", h)
        self.assertIn("纵轴：效应", h)

    def test_heatmap(self):
        h = charts.heatmap(["r1", "r2"], ["c1", "c2", "c3"], [[1, 4, 2], [3, 0, 5]], title="热力")
        self.assertEqual(h.count("<rect"), 6)
        self.assertEqual(h.count('class="ch-accent"'), 1)  # 最大值高亮
        self.assertIn("fill-opacity=", h)

    def test_waterfall(self):
        h = charts.waterfall(120, [{"label": "增", "delta": 34}, {"label": "减", "delta": -9}], title="净增")
        self.assertEqual(h.count("<rect"), 3)  # 2 增减 + 1 期末
        self.assertIn("+34", h)
        self.assertIn("-9", h)
        self.assertIn(">145<", h)
        self.assertIn("起始 120", h)

    def test_dispatch_and_errors(self):
        h = charts.chart({"variant": "bar", "chart_title": "T", "items": [{"label": "a", "value": 1}]})
        self.assertIn('class="chart"', h)
        with self.assertRaises(ValueError):
            charts.chart({"variant": "nope"})

    def test_renderer_section(self):
        doc = {"schema": "aesthete.doc/1", "world": "desk", "h1": "图表", "lead": "演示",
               "sections": [
                   {"id": "c1", "title": "柱", "type": "chart", "variant": "bar",
                    "chart_title": "条目", "items": [{"label": "a", "value": 2}, {"label": "b", "value": 4}]},
                   {"id": "c2", "title": "瀑布", "type": "chart", "variant": "waterfall",
                    "chart_title": "净增", "start": 10, "items": [{"label": "增", "delta": 5}]}]}
        self.assertEqual(render.validate(doc), [])
        html = render.render(doc)
        self.assertIn('id="c1"', html)
        self.assertEqual(html.count('role="img"'), 2)


if __name__ == "__main__":
    unittest.main()
