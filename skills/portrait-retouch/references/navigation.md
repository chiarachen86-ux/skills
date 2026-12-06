# Progressive navigation

## Entry message

Send this before analysis or editing:

```text
请选择本次处理方式：

1. AI 照片诊断（推荐）
   先分析透视、姿态、脸部呈现、光影、肤质与风险点，输出可确认的调整清单；不修改原图。
2. 只调影调
   只调整曝光、颜色、明暗层次和质感，不改变人物结构。
3. 精修人脸
   在保留身份的前提下处理局部五官、轮廓、肤质和脸部光影。
4. AI 重绘
   用于改变动作、表情、视角、构图或需要生成新像素的修改。
5. 完整精修
   先诊断，再按批准范围完成人脸、影调、质感和质量检查。

建议先选择 1，确认 AI 给出的调整点，再决定修图或重绘。
```

When the user already explicitly requested one branch, append:

```text
已根据你的要求选择：<route>。下面直接进入该流程。
```

## Progressive disclosure

Ask only for the selected branch:

- **AI diagnosis:** one highest-resolution target photo; optional same-person identity references and style reference.
- **Tone only:** target photo, desired look or style reference, and intensity.
- **Face retouch:** target photo, required identity locks, desired strength, and optional same-person references.
- **AI regeneration:** target photo, explicitly authorized geometry/action changes, identity and clothing references, and output ratio.
- **Full retouch:** target photo, required locks, target finish, strength, and preferred delivery route.

Do not ask for Photoshop, PSD, landmarks, reference actions, effects, or batch settings unless the selected branch needs them.

## Photoshop consent gate

Before the first Photoshop tool call, ask once:

```text
当前步骤适合连接 Photoshop，可获得可编辑图层、局部蒙版和稳定的非破坏调整。是否连接？

1. 连接 Photoshop
2. 改用快速 AI 预览
3. 只输出方案，暂不执行
```

If the user already explicitly requested Photoshop or an editable PSD, treat that as consent. Briefly announce the connection and continue without asking again.

Do not ask before every approved layer operation. Ask again only if the scope expands to a new face-shape change, strong skin smoothing, deletion of an important subject, destructive overwrite, or another materially different edit.

## Route after diagnosis

After presenting the diagnosis, show only:

1. Apply approved non-geometric retouch.
2. Connect Photoshop for editable production.
3. Generate an AI redraw preview for approved geometry, pose, expression, viewpoint, or composition changes.
4. Use a hybrid route: AI redraw first, Photoshop finish second.
5. Stop after diagnosis.
