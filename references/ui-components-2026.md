# ui-components-2026.md — 现代 UI 组件(0.79)

> 何时读我:页面里需要手风琴、菜单、可定制 select、或灯箱关闭行为,且想用 2026 浏览器原生能力时。
> 最短路径:四组件 → 守卫 → 审计 → 命令 → 边界。
> 回 INDEX:SKILL.md「参考文档(30 秒路由)」。

## 四个组件/增强(engine/ui2026.py)

1. **accordion(手风琴)**:`<details class="acc" name="…">` 原生互斥——一次只开一条,
   零 JS;summary 52px 触控高度;CSS 用 `::after` 画 +/−;旧浏览器不认识 name 时会退化成
   可多开,不影响阅读。
2. **popover_menu(popover 菜单)**:`<button popovertarget="m-x">` + `<div id="m-x" popover>`。
   - 支持 popover 的浏览器:原生 top-layer 打开/收起,脚本一行不执行;
   - 不支持时 `UI_JS` 做 `'popover' in HTMLElement.prototype` 能力检测后,改挂
     `data-fallback-open` 开关 + 点击外部关闭;
   - 定位:按钮 `style="anchor-name:--m-x"`、菜单 `position-anchor:--m-x`,规则
     `position-area: bottom span-right` 包在 `@supports (anchor-name: --a)` 内;不支持
     锚点定位时退回 UA 默认居中弹出,能看能用。
3. **base-select 渐进升级**:`@supports (appearance: base-select){ select, select::picker(select){appearance:base-select} … }`
   ——支持时统一原生 select 弹层样式(44px 选项),不支持时样式整段不可见。
4. **closedby="any"**:灯箱 `<dialog>` 加原生点击外部关闭;原有点击兜底 JS 仍保留给旧浏览器。

## 审计(engine.ui2026.audit_ui2026)

- `accordion-no-name`:有 `.acc` 却没有 `name`(互斥失效)→ P1;
- `unguarded-popover`:用了 `popovertarget` 但没有能力检测兜底 → P1;
- `unguarded-base-select`:用了 `appearance:base-select` 却没包在 `@supports` → P1。

## 用法

在内容模型 section 里用 `type:"accordion"`(items `[{q,a}]`,name 可选)与
`type:"menu"`(label/menu_id/items `[{label,href}]`);表单 select 自动享受 base-select CSS。

```bash
python engine/cli.py render --doc doc.json --out page.html
```

## 边界

- 组件只在"浏览器原生能做"的范围内提供渐进增强,不引入 UI 框架/外链 JS;
- popover 定位用锚点定位但必须有非锚点回退(默认居中),不得依赖单一新特性;
- details name 与 popover 都是渐进能力:关 JS/旧浏览器下内容必须仍可读。
