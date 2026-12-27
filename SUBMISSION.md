# SUBMISSION — 系列图的素材与风格统一（figure-series-unify）

## 好任务

本 Skill 面向“系列图的素材与风格统一”中的核心子任务：一套科研插图中多张图稿，同类对象画法不统一、配色与字体不一致、素材未复用，且新增或替换一张图稿时需反复重调视觉细节。典型输入为 `case.json` + `task.md` 组织的一组已有或待增补/替换的图稿、对象说明、可用素材（现成文件或描述）与参考样式要求；期望产出为每张图的可编辑 SVG + PNG 预览、可复用的素材—图稿映射与样式配置，以及满足案例 `output_contract` 的 `result.json`。

明确不处理：自行创造科学内容或凭空补数据/标注；单张孤立插图的纯美化；以“顶刊风格/去 AI 味”为唯一目标的重绘。

这个任务值得做，因为系列一致性是论文与汇报配图中反复出现、耗时且易出错的问题：多图之间的对象画法、图标、配色、字体只要有一处漂移，整套图就显失专业；而“新增一张图就要重新对齐全部视觉细节”是典型的高成本返工。把“用哪些素材、怎么统一、如何复用到新图”固化为可执行规则，能同时降低返工与漂移风险。

## 好作品

入口 `SKILL.md` 携带有效 `name`/`description` YAML frontmatter。核心设计是**把一致性从“口头要求”变成“机制保证”**：风格一致与内容逐字保留不靠模型手写多张 SVG（会漂移、会漏字、会转义出错），而是交给确定性渲染器；模型只做它擅长的一步——把 case 输入翻译成一份归一化 spec。文件分工：

- `SKILL.md`：五步流程（盘点 → 写 spec → 跑 render.py → 补 PNG → 定稿 result.json）+ 归一化 spec 格式 + 默认样式令牌 + 兜底手写路径 + 限制与预算。
- `scripts/render.py`：**确定性 SVG 渲染器**（Python 3 标准库，可选 `cairosvg` 光栅化）。读入 spec，生成一套共享 `<defs>`（样式 + 箭头 + 素材符号）与逐字转义的每图 SVG、`style_config.yaml`、`asset_mapping.yaml`、`result.json` 骨架；节点宽度按标签自适应，`count>1` 自动画数量角标，支持 `lr/rl/tb/bt/grid/自由坐标` 版式，节点形状按对象类型区分（`rect/ellipse/diamond/hexagon`，可覆盖）；`--case` 可从 case.json 自动补齐缺失的图稿/对象/素材/契约；位图素材复制到 `assets/` 并以 `<image>` 复用。
- `templates/spec.template.json`：归一化 spec 的起手模板（字段尽量少、可省略的用默认值）。
- `templates/figure_template.svg`：render.py 不可用时的手写兜底骨架（共享 `<style>` + `<marker>` + 最小示例，含 CJK 回退与 `xlink:href`）。
- `templates/style_config.template.yaml` / `asset_mapping.template.yaml` / `result.template.json`：与 render.py 输出一致的配置/映射/结果结构模板。
- `references/`：风格统一、内容/数量/版式保留、交付契约三份细则。
- `scripts/check.py`：只读自检脚本（Python 3 标准库），校验契约必填字段、递归图稿路径、保留项原文存在性、对象标签覆盖、配置存在性。

对契约采取“字段名自适应 + 以 `output_contract` 为准”的策略：case.json 的字段名不固定时按语义定位，result.json 始终补齐 `case_id` 与契约全部必填字段，降低隐藏案例 schema 变化带来的失分风险。新增/替换图稿时只追加素材符号或映射条目、不改既有规则，保证系列可扩展而不破坏一致性。

## 好效果

以下为实际做过并复核的验证，不使用任何基准分数或未执行的检查：

1. **渲染器功能验证**：在合成 spec（含两类素材、三节点一图/两节点一图、`count=2` 数量角标、`CO₂` 等特殊字符、中英文标题、`left-right`/`top-bottom` 版式）上运行 `render.py`，确认：两份 SVG 共享逐字节一致的 `<defs>` 块；素材符号以 `<use>` 复用而非逐图重画；文字（含 Unicode 上下标）逐字保留且 XML 转义正确；位图素材被复制到 `assets/` 并以 `<image>` 引用；`result.json` 含 `case_id`、每图 `svg/png/nodes/labels`、`preserved` 与配置路径。
2. **自动抽取验证**：在仅含 `case_id` 的最小 spec 上配合 `--case` 运行，确认 render.py 能从 case.json 自动补齐图稿/对象/素材/契约并正确渲染；spec 缺失内容时才回退自动抽取，二者均产出 `case_id` 一致的结果。
2. **自检脚本正/反向验证**：`scripts/check.py` 覆盖契约三种形态（对象 schema、字段名列表、文字描述提示）与键名变体；合法产物 PASS，缺失 `case_id`、契约必填字段缺失、图稿文件缺失、保留项未出现在 SVG 时正确 FAIL；`preserve` 字符串按 Unicode NFKC 归一化后逐字查找（`CO₂` 匹配下标形式），只在 SVG 图稿中校验、不以 result.json 自我声明代替证据。
3. **包约束核验**：全部文件为允许的文本类型（.md/.txt/.py/.yaml/.json/.svg），无 pdf/docx/pptx/png 等违禁类型、无符号链接、无账号/口令/令牌/API Key；`SKILL.md` frontmatter 可解析，`render.py`/`check.py` 通过语法检查，`result.template.json` 为合法 JSON。

限制与失败点：平台公开测试数据（case-0101~0104，wenyon 数据集 `paper2arm-task-challenge-c6011c12-86d907f2@1`）在本机无法拉取——`bohr wenyon` 需要平台注入的 Vouch 凭证，本地托管会话未提供，因此未在真实隐藏案例上运行，也不声称任何基准得分。为此 SKILL 采用“字段名自适应 + 归一化 spec + 确定性渲染”的组合，使模型只需把语义正确的图稿/对象/素材/样式翻译进 spec，渲染与一致性由脚本保证；case.json 结构与本 spec 无法对应时，退化为模板手写路径。
