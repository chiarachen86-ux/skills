# Standalone AI photo diagnosis

## Purpose

Analyze the supplied portrait and produce an explainable adjustment map before any editing. This mode is read-only: do not call Photoshop, image generation, retouching, or file mutation tools.

Do not score attractiveness or describe stable facial traits as defects. Separate what is visible in this photograph from permanent anatomy.

## Required input

- One highest-resolution target portrait.
- Ask for another same-person reference only when capture distortion, occlusion, or identity uncertainty materially limits the diagnosis.
- A style reference is optional and must be treated as style-only unless the user explicitly authorizes pose, gaze, expression, or composition transfer.

## Analysis order

1. File health: dimensions, orientation, crop, compression, blur, highlight clipping, and shadow loss.
2. Identity and scene locks: features, marks, hair, clothing, pose, composition, and background structures that must remain unchanged.
3. Capture factors: camera height, near-camera perspective, head angle, expression, gaze, lighting direction, white balance, and occlusion.
4. Face presentation: global contour, local asymmetry, eyes, brows, nose, mouth, chin, and uncertain areas.
5. Tone and texture: face/body exposure, skin color consistency, temporary blemishes, pores, facial hair, makeup, hotspots, sharpening, and noise.
6. Route boundary: distinguish non-geometric retouch, deterministic local geometry, AI regeneration, and changes that should not be made.

## Required report

Return:

```markdown
# AI 照片诊断

## 一句话结论
<what most affects this image>

## 必须锁定
- <identity, hair, clothing, pose, scene, crop>

## 建议调整点
| 优先级 | 观察 | 可能原因 | 建议操作 | 强度 | 锁定区域 | 置信度 | 推荐路线 |
|---|---|---|---|---|---|---|---|

## 不建议调整
- <unsupported or identity-risk changes>

## 推荐执行顺序
1. <first approved module>
2. <second module>

## 下一步
1. 保守修图
2. Photoshop 可编辑精修
3. AI 重绘预览
4. AI 重绘 + Photoshop 混合流程
5. 仅保留诊断
```

Use `高 / 中 / 低` as coarse confidence labels. Do not fabricate percentages, focal lengths, or landmark measurements.

## Routing rules

- Route exposure, color, local light, skin-tone transitions, texture, grain, sharpening, vignette, and masked effects to non-geometric retouch or Photoshop.
- Route pose, limb action, hand gesture, expression, gaze, camera viewpoint, perspective, composition, and missing occluded pixels to AI regeneration only after explicit authorization.
- Route small, supported contour corrections to a separate deterministic or masked geometry branch.
- Keep subjective preferences such as slimming the face or narrowing the nose separate from evidence-led recommendations.

The diagnosis does not authorize execution. Wait for the user to select a route or explicitly approve adjustment points.
