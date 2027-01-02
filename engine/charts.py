#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""engine/charts.py — 图表语法 2.0(0.78)。

五种由数据生成的确定性 SVG 图形,规则来自 0.58 dataviz 语法 + 2026 实践:

- 能直标就不做图例:数值/类目直接写在图形旁;
- 面积必须零基线;单系列不堆双轴;禁渐变/3D/阴影;
- 颜色只用角色:ink(主)/accent(强调一个点)/line/muted,经 CSS class 取 var(--*),
  自动跟随世界配色;SVG 文本 ≥12px(字号地板);
- 每个图形 role="img" + <title>/<desc>,并附可展开数据表回退;
- 纯函数确定性输出,同输入字节一致。

导出:bar / stacked / scatter / heatmap / waterfall,以及 chart(spec) 分发器。
"""
import hashlib
import html as _html

SVG_W, SVG_H = 640, 300
TXT = 12


def _esc(s):
    return _html.escape(str(s), quote=True)


def _id(title, width):
    return "ch" + hashlib.sha1(f"{title}|{width}".encode("utf-8")).hexdigest()[:8]


def _wrap(title, desc, body, w=SVG_W, h=SVG_H, fallback="", legend=""):
    cid = _id(title, w)
    return (f'<figure class="chart"><svg viewBox="0 0 {w} {h}" role="img" '
            f'aria-labelledby="{cid}-t {cid}-d" preserveAspectRatio="xMidYMid meet">'
            f'<title id="{cid}-t">{_esc(title)}</title>'
            f'<desc id="{cid}-d">{_esc(desc)}</desc>{body}</svg>'
            f'<figcaption>{_esc(title)}</figcaption>{legend}{fallback}</figure>')


def _fallback(head, rows):
    h = "".join(f"<th>{_esc(x)}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{_esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return (f'<details class="ch-data"><summary>数据表</summary>'
            f"<table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></details>")


def _nice_max(v):
    if v <= 0:
        return 1.0
    import math
    exp = 10 ** math.floor(math.log10(v))
    for m in (1, 2, 2.5, 5, 10):
        if v <= m * exp:
            return m * exp
    return 10 * exp


def _fmt(v):
    return f"{v:g}"


def bar(items, title="柱状图", desc="", w=SVG_W, h=SVG_H, highlight=None):
    """items: [{label, value}];零基线竖柱,柱顶直标数值。"""
    items = [{"label": str(x["label"]), "value": float(x["value"])} for x in items]
    if not items:
        return ""
    mx = _nice_max(max(x["value"] for x in items))
    ml, mr, mt, mb = 16, 16, 26, 40
    pw, ph = w - ml - mr, h - mt - mb
    y0 = mt + ph
    step = pw / len(items)
    bw = min(46, step * 0.56)
    body = [f'<line class="ch-axis" x1="{ml}" y1="{y0}" x2="{w - mr}" y2="{y0}"/>']
    for frac in (0.5, 1.0):
        gy = y0 - ph * frac
        body.append(f'<line class="ch-line" x1="{ml}" y1="{gy:.1f}" x2="{w - mr}" y2="{gy:.1f}"/>')
        body.append(f'<text class="ch-muted" x="{ml - 2}" y="{gy - 4:.1f}" font-size="{TXT}" '
                    f'text-anchor="start">{_fmt(mx * frac)}</text>')
    for i, it in enumerate(items):
        cx = ml + step * (i + 0.5)
        bh = ph * it["value"] / mx
        cls = "ch-accent" if (highlight is not None and i == highlight) else "ch-ink"
        body.append(f'<rect class="{cls}" x="{cx - bw / 2:.1f}" y="{y0 - bh:.1f}" '
                    f'width="{bw:.1f}" height="{max(1.0, bh):.1f}"/>')
        body.append(f'<text class="ch-txt" x="{cx:.1f}" y="{y0 - bh - 6:.1f}" '
                    f'font-size="{TXT}" text-anchor="middle">{_fmt(it["value"])}</text>')
        body.append(f'<text class="ch-muted" x="{cx:.1f}" y="{y0 + 18}" font-size="{TXT}" '
                    f'text-anchor="middle">{_esc(it["label"])}</text>')
    fb = _fallback(["类目", "数值"], [[x["label"], _fmt(x["value"])] for x in items])
    return _wrap(title, desc or "柱状图,零基线", "".join(body), w, h, fb)


def stacked(items, series, title="堆叠柱状图", desc="", w=SVG_W, h=SVG_H):
    """items: [{label, parts:[v1, v2, ...]}] 与 series 名一一对应。"""
    series = [str(x) for x in series]
    items = [{"label": str(x["label"]), "parts": [float(v) for v in x["parts"]]} for x in items]
    if not items:
        return ""
    totals = [sum(x["parts"]) for x in items]
    mx = _nice_max(max(totals))
    ml, mr, mt, mb = 16, 16, 40, 40
    pw, ph = w - ml - mr, h - mt - mb
    y0 = mt + ph
    step = pw / len(items)
    bw = min(46, step * 0.56)
    body = [f'<line class="ch-axis" x1="{ml}" y1="{y0}" x2="{w - mr}" y2="{y0}"/>']
    for frac in (0.5, 1.0):
        gy = y0 - ph * frac
        body.append(f'<line class="ch-line" x1="{ml}" y1="{gy:.1f}" x2="{w - mr}" y2="{gy:.1f}"/>')
        body.append(f'<text class="ch-muted" x="{ml - 2}" y="{gy - 4:.1f}" font-size="{TXT}" '
                    f'text-anchor="start">{_fmt(mx * frac)}</text>')
    classes = ["ch-ink", "ch-accent", "ch-soft"]
    for i, it in enumerate(items):
        cx = ml + step * (i + 0.5)
        acc = 0.0
        for j, v in enumerate(it["parts"]):
            if v <= 0:
                continue
            bh = ph * v / mx
            yb = y0 - ph * acc / mx - bh
            body.append(f'<rect class="{classes[j % len(classes)]}" x="{cx - bw / 2:.1f}" '
                        f'y="{yb:.1f}" width="{bw:.1f}" height="{max(1.0, bh - 1):.1f}"/>')
            acc += v
        body.append(f'<text class="ch-txt" x="{cx:.1f}" y="{y0 - ph * totals[i] / mx - 6:.1f}" '
                    f'font-size="{TXT}" text-anchor="middle">{_fmt(totals[i])}</text>')
        body.append(f'<text class="ch-muted" x="{cx:.1f}" y="{y0 + 18}" font-size="{TXT}" '
                    f'text-anchor="middle">{_esc(it["label"])}</text>')
    lg_cls = ["lg-ink", "lg-accent", "lg-soft"]
    legend = '<div class="ch-legend">' + "".join(
        f'<span><i class="{lg_cls[j % len(lg_cls)]}"></i>{_esc(name)}</span>'
        for j, name in enumerate(series)) + "</div>"
    rows = [[x["label"]] + [_fmt(v) for v in x["parts"]] + [_fmt(t)] for x, t in zip(items, totals)]
    fb = _fallback(["类目"] + series + ["合计"], rows)
    return _wrap(title, desc or "堆叠柱状图,零基线", "".join(body), w, h, fb, legend)


def scatter(points, title="散点图", desc="", x_label="x", y_label="y",
            w=SVG_W, h=SVG_H):
    """points: [[x, y], ...];均匀自动刻度(0 或 min 起)。"""
    pts = [(float(x), float(y)) for x, y in points]
    if not pts:
        return ""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1 = min(xs), max(xs)
    y0v, y1v = min(0.0, min(ys)), max(ys)
    if x1 == x0:
        x1 = x0 + 1
    if y1v == y0v:
        y1v = y0v + 1
    y1v = _nice_max(y1v)
    ml, mr, mt, mb = 44, 20, 20, 44
    pw, ph = w - ml - mr, h - mt - mb
    ax, ay = ml, mt + ph

    def px(x):
        return ml + pw * (x - x0) / (x1 - x0)

    def py(y):
        return mt + ph - ph * (y - y0v) / (y1v - y0v)

    body = [f'<line class="ch-axis" x1="{ax}" y1="{ay}" x2="{w - mr}" y2="{ay}"/>',
            f'<line class="ch-axis" x1="{ax}" y1="{mt}" x2="{ax}" y2="{ay}"/>']
    for frac in (0.5, 1.0):
        gy = mt + ph - ph * frac
        body.append(f'<line class="ch-line" x1="{ax}" y1="{gy:.1f}" x2="{w - mr}" y2="{gy:.1f}"/>')
        body.append(f'<text class="ch-muted" x="{ax - 6}" y="{gy + 4:.1f}" font-size="{TXT}" '
                    f'text-anchor="end">{_fmt(y0v + (y1v - y0v) * frac)}</text>')
    body.append(f'<text class="ch-muted" x="{ax}" y="{ay + 18}" font-size="{TXT}">{_fmt(x0)}</text>')
    body.append(f'<text class="ch-muted" x="{w - mr}" y="{ay + 18}" font-size="{TXT}" '
                f'text-anchor="end">{_fmt(x1)}</text>')
    for i, (x, y) in enumerate(pts):
        cls = "ch-accent" if i == 0 else "ch-ink"
        body.append(f'<circle class="{cls}" cx="{px(x):.1f}" cy="{py(y):.1f}" r="4.5"/>')
    fb = _fallback([x_label, y_label], [[_fmt(x), _fmt(y)] for x, y in pts])
    legend = f'<div class="ch-legend"><span>横轴：{_esc(x_label)}</span><span>纵轴：{_esc(y_label)}</span></div>'
    return _wrap(title, desc or "散点图", "".join(body), w, h, fb, legend)


def heatmap(rows, cols, values, title="热力图", desc="", w=SVG_W, h=SVG_H):
    """rows/cols: 标签列表;values: len(rows)×len(cols) 数值矩阵(0..max)。"""
    rows, cols = [str(r) for r in rows], [str(c) for c in cols]
    vals = [[float(v) for v in row] for row in values]
    if not rows or not cols or not vals:
        return ""
    mx = max(1.0, max(max(r) for r in vals))
    cell = min((w - 76) / len(cols), (h - 46) / len(rows), 46)
    ml, mt = 64, 26
    body = []
    for j, c in enumerate(cols):
        body.append(f'<text class="ch-muted" x="{ml + cell * (j + 0.5):.1f}" y="{mt - 8}" '
                    f'font-size="{TXT}" text-anchor="middle">{_esc(c)}</text>')
    for i, r in enumerate(rows):
        body.append(f'<text class="ch-muted" x="{ml - 8}" y="{mt + cell * (i + 0.5) + 4:.1f}" '
                    f'font-size="{TXT}" text-anchor="end">{_esc(r)}</text>')
        for j, v in enumerate(vals[i]):
            op = max(0.06, min(1.0, v / mx))
            cls = "ch-accent" if v >= mx * 0.98 else "ch-ink"
            body.append(f'<rect class="{cls}" x="{ml + cell * j + 1:.1f}" y="{mt + cell * i + 1:.1f}" '
                        f'width="{cell - 2:.1f}" height="{cell - 2:.1f}" fill-opacity="{op:.2f}"/>')
    fb_rows = [[r] + [_fmt(v) for v in vals[i]] for i, r in enumerate(rows)]
    fb = _fallback(["行"] + cols, fb_rows)
    return _wrap(title, desc or "热力图,深色=高频", "".join(body), w, h, fb)


def waterfall(start, items, title="瀑布图", desc="", w=SVG_W, h=SVG_H):
    """start: 初始值;items: [{label, delta}];柱体表示增减,末柱为期末合计。"""
    base = float(start)
    items = [{"label": str(x["label"]), "delta": float(x["delta"])} for x in items]
    if not items:
        return ""
    runs = [base]
    for it in items:
        runs.append(runs[-1] + it["delta"])
    lo = min(0.0, min(runs))
    hi = _nice_max(max(runs))
    ml, mr, mt, mb = 16, 16, 34, 40
    pw, ph = w - ml - mr, h - mt - mb
    y0 = mt + ph
    span = hi - lo if hi > lo else 1.0
    step = pw / (len(items) + 1)
    bw = min(42, step * 0.56)

    def py(v):
        return y0 - ph * (v - lo) / span

    body = [f'<line class="ch-axis" x1="{ml}" y1="{y0}" x2="{w - mr}" y2="{y0}"/>']
    if lo < 0:
        body.append(f'<line class="ch-line" x1="{ml}" y1="{py(0):.1f}" x2="{w - mr}" y2="{py(0):.1f}"/>')
    prev_top = py(base)
    body.append(f'<text class="ch-muted" x="{ml + step * 0.5:.1f}" y="{py(base) - 6:.1f}" '
                f'font-size="{TXT}" text-anchor="middle">起始 {_fmt(base)}</text>')
    for i, it in enumerate(items):
        cx = ml + step * (i + 1.5)
        a, b = runs[i], runs[i + 1]
        top, bot = min(py(a), py(b)), max(py(a), py(b))
        cls = "ch-accent" if it["delta"] < 0 else "ch-ink"
        body.append(f'<rect class="{cls}" x="{cx - bw / 2:.1f}" y="{top:.1f}" '
                    f'width="{bw:.1f}" height="{max(1.5, bot - top):.1f}"/>')
        body.append(f'<line class="ch-line" x1="{cx - bw / 2 - 6:.1f}" y1="{top:.1f}" '
                    f'x2="{cx - bw / 2:.1f}" y2="{top:.1f}"/>')
        sign = "+" if it["delta"] > 0 else ""
        ty = py(max(a, b)) - 6 if it["delta"] >= 0 else py(min(a, b)) + TXT + 6
        body.append(f'<text class="ch-txt" x="{cx:.1f}" y="{ty:.1f}" font-size="{TXT}" '
                    f'text-anchor="middle">{sign}{_fmt(it["delta"])}</text>')
        body.append(f'<text class="ch-muted" x="{cx:.1f}" y="{y0 + 18}" font-size="{TXT}" '
                    f'text-anchor="middle">{_esc(it["label"])}</text>')
    # 期末合计柱(浅色)
    ex = ml + step * (len(items) + 0.5)
    body.append(f'<rect class="ch-soft" x="{ex - bw / 2:.1f}" y="{py(max(0.0, runs[-1])):.1f}" '
                f'width="{bw:.1f}" height="{abs(py(0) - py(runs[-1])):.1f}"/>')
    body.append(f'<text class="ch-txt" x="{ex:.1f}" y="{py(runs[-1]) - 6:.1f}" font-size="{TXT}" '
                f'text-anchor="middle">{_fmt(runs[-1])}</text>')
    body.append(f'<text class="ch-muted" x="{ex:.1f}" y="{y0 + 18}" font-size="{TXT}" '
                f'text-anchor="middle">期末</text>')
    fb_rows = [[it["label"], ("+" if it["delta"] > 0 else "") + _fmt(it["delta"]), _fmt(runs[i + 1])]
               for i, it in enumerate(items)]
    fb = _fallback(["条目", "增减", "累计"], fb_rows)
    return _wrap(title, desc or "瀑布图,起始到期末", "".join(body), w, h, fb)


def chart(spec):
    """render.py 的分发入口:spec 为 section 字典。"""
    v = spec.get("variant", "bar")
    title = spec.get("chart_title") or spec.get("title") or "图表"
    desc = spec.get("desc", "")
    if v == "bar":
        return bar(spec.get("items") or [], title, desc,
                   highlight=spec.get("highlight"))
    if v == "stacked":
        return stacked(spec.get("items") or [], spec.get("series") or [], title, desc)
    if v == "scatter":
        return scatter(spec.get("points") or [], title, desc,
                       x_label=spec.get("x_label", "x"), y_label=spec.get("y_label", "y"))
    if v == "heatmap":
        return heatmap(spec.get("rows") or [], spec.get("cols") or [],
                       spec.get("values") or [], title, desc)
    if v == "waterfall":
        return waterfall(spec.get("start", 0), spec.get("items") or [], title, desc)
    raise ValueError(f"未知图表变体 {v!r}")
