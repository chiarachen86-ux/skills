# Photoshop and UXP production workflow

## Contents

1. Route and prerequisites
2. Layer contract
3. Geometry and mask rules
4. Tone and texture
5. UXP companion panel
6. Verification and delivery

## 1. Route and prerequisites

Use this route when the user requests Photoshop, editable layers, local masks, exact repeatability, or a production master. Require a working official Photoshop installation and UXP Developer Tool. Enable Developer Mode through the Adobe prompt; administrator approval is required.

Do not treat loading a panel as proof of success. Verify the installed Photoshop `.app`, open a real document, load the panel, execute each requested command, and inspect the resulting PSD layers.

## 2. Layer contract

Keep these modules separate:

```text
人像脸部调整｜身份安全工作区
├── 03_光色纹理
│   ├── 03C_中性灰光影（柔光 100%）
│   ├── 03B_高频纹理（线性光 100%）
│   ├── 03A_低频色调（普通 100%）
│   └── 02_几何底片（备用）
├── 02_局部几何工作层（液化或蒙版回贴）
└── 00_身份锚点（隐藏锁定｜勿改）
```

Do not merge these modules during iteration. Keep the untouched source outside or inside the group as an additional recovery layer when practical.

## 3. Geometry and mask rules

- Diagnose before using Liquify or a generated reference.
- Apply only the adjustment map's supported local operation.
- Keep mean displacement below about 1% of face width and local maxima below about 2% unless the user approves a stronger preference branch.
- Mask the modified face region; feather enough to avoid seams but not enough to spill into hair, ears, neck, clothing, or background.
- Lock iris size, catchlights, eye corners, gaze, hairline, ears, mouth, nose, chin, and full face width unless a supported operation explicitly targets them.
- Keep user-preference reshaping on an independent layer or PSD branch.
- Do not use Face-Aware Liquify sliders as an automatic attractiveness preset.

If an AI geometry result is used, place it above the local geometry layer and reveal only the approved region through a layer mask. The original must remain the identity anchor. Reject the result if pixels outside the approved region change.

## 4. Tone and texture

Build tone/texture only after geometry is approved.

- Use frequency separation to separate residual colour transitions from texture, not to blur skin.
- Use the low-frequency layer only for local tone/colour cleanup.
- Use the high-frequency layer only for texture defects; preserve pores, follicles, facial hair, stable marks, and fine lines.
- Use the neutral-grey Soft Light layer for low-flow corrective dodge-and-burn. Preserve structural shadows and the original light direction.
- Do not whiten skin, erase under-eye anatomy, or add global sharpening.

Choose the Gaussian radius at 100% zoom: high-frequency texture should remain, while broad colour transitions move to the low-frequency layer. Record the final radius in the manifest.

## 5. UXP companion panel (reserved interface)

This integration is experimental. Keep only a configurable interface path and do not assume that a panel is installed or available:

```text
<uxp-companion-path>/
```

After the integration has been verified in the target environment, load its `manifest.json` through Adobe UXP Developer Tool. A compatible panel should provide:

- an identity anchor plus local geometry workspace;
- frequency-separated low/high layers and a neutral dodge-and-burn layer;
- document inspection and clear status errors;
- modal Photoshop edits through `executeAsModal`;
- no direct overwrite of the source layer.

Treat the panel as a deterministic layer builder, not as the diagnosis engine. The adjustment map remains the authority for what should change.

## 6. Verification and delivery

Verify all of the following:

1. The real installed Photoshop app launched and the target document opened at the source dimensions.
2. UXP Developer Mode is enabled and the companion panel loads without console errors.
3. The identity anchor is hidden and protected; geometry and tone/texture remain separate.
4. Each modified layer has an inspectable mask when the edit is local.
5. At 100% zoom, there are no doubled lashes, bent edges, halo seams, waxy texture, or background drift.
6. A difference check shows zero change outside the union of approved masks, or any intentional exception is documented.
7. The PSD, rendered PNG/TIFF, comparison image, and manifest share the source dimensions and are readable.

Deliver `05_final_approved.psd`, `05_final_approved.png`, `06_comparison.png`, and `07_manifest.md`. Do not declare completion from a loaded plugin alone.
