# Reference style extraction and execution routing

## Contents

1. Purpose and safety boundary
2. Extraction prompt
3. JSON contract
4. Execution routing
5. Delivery contract

## 1. Purpose and safety boundary

Use a reference image to describe reusable visual treatment. Do not copy the reference person's identity, facial geometry, body identity, scars, tattoos, logos, or other unique marks.

Analyse face and body skin rendering, eye direction, expression, pose/action, colour, lighting, composition, subject detail, camera language, and effects. Separate observation from transfer intent: an attribute visible in the reference is not automatically authorized for transfer.

Do not infer gender identity, ethnicity, health, personality, or attractiveness from appearance. Use `null` and a short uncertainty note when evidence is insufficient.

## 2. Extraction prompt

Use this prompt with the reference image:

```text
请分析这张参考图片，只提取可复用的视觉风格，不复制参考人物的身份、独特五官、身体身份、疤痕、纹身、文字、Logo 或专属标识。

请以严格 JSON 输出，不要附加 JSON 以外的解释。系统化提取以下信息：
1. 整体视觉风格与情绪；
2. 主色、辅色、肤色倾向、黑白场、高光、阴影、饱和度和色彩关系；
3. 脸部与身体皮肤的质感、反光、毛孔、锐度、柔化程度和明暗塑形；
4. 眼神方向、眼睑状态、表情、头部姿态、身体动作和手势；
5. 构图、主体位置、景别、留白、前中后景关系和画面比例；
6. 镜头语言，包括视角、机位、焦段观感、景深、透视、运动感、颗粒和锐化；
7. 人物细节，包括头发、妆容、服装材质、轮廓光和局部重点；
8. 特效，包括雾、辉光、光晕、颗粒、漏光、色散、运动模糊和环境粒子；
9. 置信度、歧义和不可从单张图片确定的项目；
10. 执行路由：哪些属性可由 Photoshop 非破坏性完成，哪些属性需要 AI 重生成，哪些属性必须保持不变。

Photoshop 只负责不改变人物或场景几何的颜色、影调、光线、质感、镜头观感和可蒙版特效。
改变动作、手势、眼神方向、表情、头部姿态、机位、透视或构图时，标记为 ai_regeneration_required，不要假装 Photoshop 能可靠完成。
参考图中出现某种动作或表情，不代表自动授权迁移；只有用户明确要求时，transfer_authorized 才能为 true。
未知值使用 null，不要编造精确焦段、灯具型号或参数。
```

## 3. JSON contract

Return this shape. Keep enums stable so another tool can route the work.

```json
{
  "schema_version": "1.0",
  "reference_summary": {
    "style_label": "",
    "mood": [],
    "overall_confidence": 0.0
  },
  "visual_style": {
    "color": {
      "dominant_palette": [],
      "accent_palette": [],
      "temperature": "warm|neutral|cool|mixed|null",
      "saturation": "low|medium|high|null",
      "contrast": "soft|medium|hard|null",
      "black_point": "lifted|neutral|crushed|null",
      "highlight_rolloff": "soft|neutral|hard|null",
      "skin_tone_tendency": "",
      "notes": ""
    },
    "lighting": {
      "direction": "",
      "quality": "soft|hard|mixed|null",
      "key_fill_relationship": "",
      "face_body_separation": "",
      "rim_or_environment_light": "",
      "confidence": 0.0
    },
    "skin_rendering": {
      "face": {
        "texture": "",
        "pore_visibility": "low|medium|high|null",
        "specular_quality": "",
        "smoothing": "none|low|medium|high|null",
        "local_sculpting": ""
      },
      "body": {
        "texture": "",
        "specular_quality": "",
        "tonal_evenness": "",
        "local_sculpting": ""
      }
    },
    "subject_performance": {
      "eye_direction": "",
      "eyelid_state": "",
      "expression": "",
      "head_pose": "",
      "body_pose": "",
      "hand_gesture": "",
      "motion_quality": "",
      "observed_only": true
    },
    "composition": {
      "aspect_ratio": "",
      "shot_size": "close_up|medium|full_body|wide|null",
      "subject_position": "",
      "negative_space": "",
      "foreground_midground_background": "",
      "crop_notes": ""
    },
    "camera_language": {
      "viewpoint": "",
      "camera_height": "",
      "focal_length_impression": "wide|normal|telephoto|null",
      "depth_of_field": "deep|medium|shallow|null",
      "perspective_character": "",
      "motion_blur": "",
      "grain": "",
      "sharpness_character": ""
    },
    "subject_detail": {
      "hair_rendering": "",
      "makeup_rendering": "",
      "wardrobe_material": "",
      "edge_separation": "",
      "detail_priority": []
    },
    "effects": {
      "atmosphere": [],
      "glow_or_bloom": "",
      "light_leak": "",
      "chromatic_effect": "",
      "particles": "",
      "other": []
    }
  },
  "transfer_plan": {
    "photoshop": [
      {
        "attribute": "",
        "method": "adjustment_layer|camera_raw|lut|smart_filter|masked_pixel_layer",
        "strength": 0.0,
        "mask_scope": "",
        "transfer_authorized": true
      }
    ],
    "ai_regeneration_required": [
      {
        "attribute": "",
        "reason": "requires_new_pixels|changes_pose|changes_gaze|changes_expression|changes_viewpoint|changes_composition",
        "transfer_authorized": false,
        "identity_locks": []
      }
    ],
    "locked": [
      "target_identity",
      "target_face_geometry",
      "target_body_identity",
      "reference_identity"
    ]
  },
  "uncertainties": []
}
```

Use confidence values only as coarse routing evidence. Do not imply measurement precision from a single image.

## 4. Execution routing

### Photoshop route

Use Photoshop for changes that can remain nondestructive and geometry-preserving:

- curves, exposure, colour balance, selective colour, gradient map, and Color Lookup/LUT;
- Camera Raw tone, colour grading, grain, vignette, sharpening, and lens-style treatment;
- local dodge-and-burn, skin-tone balancing, and texture work through protected masks;
- fog, bloom, light leak, particles, or other effects that can be isolated without covering identity anchors.

Keep every module on an adjustment layer, Smart Filter, or masked layer. Protect face geometry, gaze, expression, hairline, hands, clothing marks, and background structure.

### AI regeneration route

Use an independent AI branch when the requested transfer changes:

- head or body pose;
- hands, limbs, gesture, or action;
- gaze direction, eyelid state, or expression;
- camera position, view angle, perspective, or composition;
- occluded content that must be newly synthesised.

Require explicit user authorization for these transfers. Use the target original as the identity anchor and the reference only for style/action guidance. Reject identity drift, altered body proportions, extra fingers, changed clothing identity, or unrequested scene redesign.

### Hybrid route

For a request that changes action and matches tone:

1. Generate an isolated action/composition preview from the target original.
2. Obtain approval when multiple valid identity-safe directions remain.
3. Apply the reference colour, skin rendering, lens character, and effects in Photoshop.
4. Deliver the AI branch, PSD finish, rendered proof, comparison, and manifest separately.

## 5. Delivery contract

Save:

```text
reference_style.json
08_ai_action_preview.png       # only when requested
09_reference_grade.psd         # only after Photoshop verification
09_reference_grade.png
10_reference_comparison.png
```

Record the reference file, extraction prompt version, JSON, authorized transfers, Photoshop layers or loaded preset files, AI model/tool route, and unresolved limitations. Never record credentials.
