#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""engine/ui2026.py — 现代 UI 组件(0.79),对应 2026 CSS Wrapped / Baseline 能力。

三个组件 + 两道能力守卫,全部渐进增强:

1. accordion:`<details name="…">` 原生互斥手风琴(零 JS);summary 52px 触控;
2. popover_menu:`popovertarget` + `popover` 菜单(Baseline);不支持 popover 的浏览器
   由 UI_JS 切到 data-fallback-open 开关(能力检测后才挂);
3. base-select:`appearance: base-select` 放在 `@supports (appearance: base-select)` 内,
   支持时升级原生 select 弹层,不支持时保持默认外观;
4. 灯箱 dialog 加 `closedby="any"`(原生点击外部关闭),原有点击外部 JS 仍作兜底。

audit_ui2026(html) 机械检查:acc 必须有 name;popovertarget 必须有能力检测兜底;
base-select 必须包 @supports。
"""
import html as _h
import re


def _esc(s):
    return _h.escape(str(s), quote=True)


UI_CSS = """
/* 0.79 modern UI components */
details.acc{border-top:1px solid var(--line)}
details.acc:last-of-type{border-bottom:1px solid var(--line)}
details.acc summary{display:flex;justify-content:space-between;align-items:center;gap:16px;
  min-height:52px;cursor:pointer;list-style:none;font:500 16px/1.4 "Songti SC","Noto Serif CJK SC","STSong",serif;
  color:var(--ink)}
details.acc summary::-webkit-details-marker{display:none}
details.acc summary::after{content:"+";font:400 18px/1 "SF Mono",Consolas,monospace;color:var(--muted)}
details.acc[open] summary::after{content:"–"}
details.acc .acc-b{padding:0 0 16px;font-size:13px;line-height:1.8;color:var(--muted);max-inline-size:34em}
.menu-wrap{position:relative;display:inline-block}
.menu-pop[popover]{border:1px solid var(--ink);background:var(--bg);color:var(--ink);
  padding:0;min-width:230px;max-width:min(92vw,320px)}
@supports (anchor-name: --a){
  .menu-pop[popover]{position-area:bottom span-right;margin:6px 0 0}
}
.menu-pop a{display:flex;align-items:center;min-height:44px;padding:0 14px;
  border-bottom:1px solid var(--line-soft);text-decoration:none;font-size:14px;color:var(--ink)}
.menu-pop a:last-child{border-bottom:0}
.menu-pop:not([popover]){display:none}
.menu-pop[data-fallback-open]{display:block;position:absolute;z-index:30;top:calc(100% + 6px);left:0;
  min-width:230px;background:var(--bg);border:1px solid var(--ink)}
@supports (appearance: base-select){
  select, select::picker(select){appearance:base-select}
  select::picker(select){border:1px solid var(--ink);background:var(--bg);color:var(--ink)}
  select option{min-height:44px;padding:8px 10px}
  select::picker-icon{color:var(--muted)}
}
"""

UI_JS = """
(function(){
  if ('popover' in HTMLElement.prototype) return;
  document.querySelectorAll('[popovertarget]').forEach(function(btn){
    var el=document.getElementById(btn.getAttribute('popovertarget')); if(!el) return;
    el.removeAttribute('popover');
    btn.addEventListener('click', function(){ el.toggleAttribute('data-fallback-open'); });
    document.addEventListener('click', function(e){
      if (el.getAttribute('data-fallback-open')!==null && !el.contains(e.target) && e.target!==btn)
        el.removeAttribute('data-fallback-open');
    });
  });
})();
"""


def accordion(items, name="acc"):
    """items: [{q, a}] → <details class="acc" name="…"> 互斥手风琴。"""
    out = []
    for it in items:
        out.append(
            f'<details class="acc" name="{_esc(name)}"><summary>{_esc(it.get("q", ""))}</summary>'
            f'<div class="acc-b">{_esc(it.get("a", ""))}</div></details>')
    return '<div class="acc-wrap">' + "".join(out) + "</div>"


def popover_menu(label, items, mid="menu"):
    """popover 菜单:按钮 + popover 列表;id 由调用方给稳定值。"""
    links = "".join(
        f'<a href="{_esc(it.get("href", "#"))}">{_esc(it.get("label", ""))}</a>'
        for it in items)
    return (f'<div class="menu-wrap"><button class="btn ghost menu-btn" type="button" '
            f'popovertarget="{_esc(mid)}" aria-haspopup="true" style="anchor-name:--{_esc(mid)}">'
            f'{_esc(label)} ▾</button>'
            f'<div class="menu-pop" id="{_esc(mid)}" popover style="position-anchor:--{_esc(mid)}">{links}</div></div>')


def audit_ui2026(html):
    """检查 0.79 组件的守卫纪律;返回 issue 列表。"""
    issues = []
    if 'class="acc"' in html and not re.search(r'<details class="acc" name="[^"]+"', html):
        issues.append({"sev": "P1", "rule": "accordion-no-name",
                       "msg": "手风琴缺 name 属性(互斥失效)"})
    if "popovertarget=" in html and "in HTMLElement.prototype" not in html:
        issues.append({"sev": "P1", "rule": "unguarded-popover",
                       "msg": "popover 菜单缺能力检测兜底"})
    if "appearance:base-select" in html and "@supports (appearance: base-select)" not in html:
        issues.append({"sev": "P1", "rule": "unguarded-base-select",
                       "msg": "base-select 未包在 @supports 内"})
    return issues
