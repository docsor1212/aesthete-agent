# chart-grammar.md — 图表语法 2.0(0.78)

> 何时读我:要把一组数据直接画成确定性 SVG(柱/堆叠/散点/热力/瀑布),并要无障碍与数据表回退时。
> 最短路径:五种 variant → 共同纪律 → 数据契约 → 命令/渲染 → 边界。
> 回 INDEX:SKILL.md「参考文档(30 秒路由)」。

## 五种 variant(engine/charts.py)

| variant | 输入 | 输出 |
|---|---|---|
| `bar` | `items:[{label,value}]`、可选 `highlight` 索引 | 零基线竖柱,柱顶直标数值,一个强调柱 |
| `stacked` | `items:[{label,parts:[v…]}]` + `series:[名…]` | 分段累加,顶部标合计;HTML 图例(非 SVG 文字) |
| `scatter` | `points:[[x,y]…]` + `x_label/y_label` | 轴线+刻度+圆点;轴名放图下 legend |
| `heatmap` | `rows/cols` 标签 + `values` 矩阵 | 方格透明度映射数值,最大值 accent 高亮 |
| `waterfall` | `start` + `items:[{label,delta}]` | 增减浮动柱 + 期末合计柱 + 累计直标 |

在内容模型里:section `type:"chart"` + `variant`(见 `references/renderer.md` 的 doc 结构)。

## 共同纪律

- 能直标就不做图例:数值/类目贴在柱旁;图例只用 HTML(`.ch-legend`),不放 SVG 文字;
- 面积必须零基线;单 y 轴;禁渐变/3D/阴影/双轴;
- 颜色经 CSS class 取角色:`ch-ink`/`ch-accent`/`ch-soft`/`ch-line`/`ch-muted`,
  自动跟随世界配色;最多一个 accent 例外;
- SVG 文字 `font-size="12"`(字号地板);每个图 `role="img"` + `<title>` + `<desc>`;
- 必带 `<details><summary>数据表</summary>` 回退表格;summary 触控高度 44px;
- 纯函数确定性:同输入字节级一致(图表 id 由标题哈希生成)。

## 数据契约

- `bar`:非负数值;`highlight` 越界忽略;
- `stacked`:`parts` 与 `series` 等长;负值跳过绘制;
- `scatter`:自动取 min/max,空数据返回空串;
- `heatmap`:values 尺寸与 rows×cols 一致;0 值淡到 6% 透明度;
- `waterfall`:delta 可正可负;期末柱颜色为 soft(非强调);若区间跨 0 画出 0 线。

## 已知坑(实测)

- SVG `<text>` 带中英混排长标签会触发 L1 `overflow-el`(Chromium 对 SVG text 宽度量不一致)
  → 轴名/图例一律放 HTML legend;短刻度数字留在 SVG。修复后 charts-2026.html 双端 L1 PASS。

## 边界

- 图表不替代数据:图下必有数据表;没有数据的装饰性图形不用本组件;
- 只做静态确定性 SVG,不做交互缩放/悬浮提示(报告页语义优先);
- 图形值域/单位由调用方负责,组件不做单位推断。
