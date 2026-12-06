# Tool routing, implementation options, and sources

## Contents

1. Route selection
2. Landmark and warp tools
3. Perspective correction limitations
4. Commercial and generative baselines
5. Professional retouching basis
6. Source links

## 1. Route selection

| Need | Preferred route | Caveat |
|---|---|---|
| Fast visual preview | Generative image edit with isolated prompts | Can redraw identity and cannot guarantee pixel amounts |
| One-click commercial baseline | Official Meitu beauty route, only when explicitly requested | Treat as a separate baseline; do not expose or store credentials |
| Explainable local eye/jaw correction | Dense landmarks plus rigid MLS, or 68 points plus RBF warp | Requires masks, fixed anchors and visual QA |
| Exact optical lens correction | Lensfun/OpenCV with known camera calibration or lens profile | Does not correct near-camera facial perspective |
| Near-camera portrait normalization | Experimental generative preview or a new longer-distance reference | Mature open-source single-image recovery is not readily available |
| Skin/colour only | Local masks, corrective dodge-and-burn and restrained texture separation | Do not substitute global smoothing |

## 2. Landmark and warp tools

### Preferred explainable route

Use MediaPipe Face Landmarker when practical. Its dense landmarks and iris points support separate eyelid, iris, eye-corner and orbital anchors. MediaPipe is Apache-2.0; confirm the terms of any separately downloaded model asset.

Apply a local rigid moving-least-squares warp with fixed anchors around the outer orbital ring, hairline, ears, background and other regions that must not move. `imgwarp-opencv` is a compact MIT-licensed reference implementation.

### 68-point fallback

Use `scripts/measure_ibug68.py` to quantify a standard `.pts` file. PyChubby provides an MIT-licensed RBF-based facial warp and can be adapted for custom one-eye operations, but its built-in high-level operations are not a complete automatic asymmetry decision engine.

The Dlib library license and the landmark model/data license are separate. The commonly distributed 68-point predictor was trained on the iBUG 300-W dataset; verify its dataset terms before commercial use.

For either landmark route:

- correct only part of the detected asymmetry;
- keep eye corners and iris size fixed unless they are the measured problem;
- feather the warp outside the target region;
- keep background and hairline anchors fixed;
- inspect for doubled lashes, distorted catchlights and bent contours.

## 3. Perspective correction limitations

Do not confuse these research categories:

- Fried et al. 2016, LPUP 2019 and DisCO study near-camera portrait perspective, but complete, maintained, production-ready official pipelines are not readily available.
- The LPUP repository still indicates missing code components.
- The public DisCO repository exposes only part of the system and depends on a research-oriented 3D GAN stack.
- Megvii `Portraits_Correction` targets wide-angle portrait distortion, especially edge and group-photo conditions. Its training domain does not match a centred, face-filling selfie, and the repository lacks a clear license at the time of this reference.
- Lensfun and OpenCV camera calibration correct optical distortion with camera parameters; they do not infer the subject's 3D face or undo short camera distance.

Therefore, label any prompt-based portrait-distance correction as an experimental presentation variant. Do not claim to recover the subject's true face from one selfie.

## 4. Commercial and generative baselines

When the user explicitly requests Meitu, use the installed `meitu-beauty` skill and official API route. Never paste access keys into prompts, scripts, reports, source control, or the skill. Keep the Meitu result separate from diagnosis-led previews so the user can compare its automatic aesthetic assumptions.

When using image generation, load the `imagegen` skill and use the original file path as the image reference. Generate independent branches from the original; do not compound multiple full-frame generations unless the original remains an explicit identity anchor.

Avoid services such as WebMorph for private portraits unless the user explicitly consents to uploading the image.

## 5. Professional retouching basis

Use a plan before editing. Keep cleaning, corrective dodge-and-burn, optional texture separation, colour correction and structural contouring as distinct decisions.

Apply Liquify at the approved strength with low-pressure incremental passes. Pratik Naik's guide recommends comparison with the backdrop, reconstruction of excess, and caution with Face-Aware sliders. Treat these as workflow habits, not universal numeric beauty settings.

Preserve identity-bearing portrait texture across all subjects. Follow the requested finish without assuming flawless skin from gender or genre. Correct micro tonal irregularities without flattening the broad tonal transitions that communicate three-dimensional form.

Facial Reshaping Operator is useful conceptually for small, controllable landmark changes toward a nearby shape distribution. It does not retouch complexion and does not provide a universal attractiveness target. Its reported limitations and dataset context make it unsuitable as an unquestioned one-click beauty oracle.

## 6. Source links

Research and geometry:

- Facial Reshaping Operator: https://hubertshum.com/pbl_eswa2021beautification.htm
- Learning Perspective Undistortion of Portraits: https://arxiv.org/abs/1905.07515
- LPUP repository: https://github.com/bearjoy730/Learning-Perspective-Undistortion-of-Portraits
- Perspective-aware manipulation of portrait photos: https://pixl.cs.princeton.edu/pubs/fried_2016_pmo/
- DisCO: https://github.com/lightChaserX/DisCO
- Portraits Correction: https://github.com/megvii-research/Portraits_Correction
- Selfie nasal perspective model: https://www.ohadf.com/papers/WardWardFriedPaskhover_JAMA2018.pdf

Open-source components:

- MediaPipe: https://github.com/google-ai-edge/mediapipe
- rigid MLS reference: https://github.com/cxcxcxcx/imgwarp-opencv
- PyChubby: https://github.com/jankrepl/pychubby
- Lensfun: https://github.com/lensfun/lensfun

Retouching practice:

- Pratik Naik retouching guide: https://theportraitmasters.com/wp-content/uploads/2019/11/Pratiks-Retouching-Guide-PDF-download.pdf
- Retouching portraits: https://retouchingacademy.com/retouching-male-portraits/
- Micro-transition dodge and burn: https://retouchingacademy.com/dodge-burn-working-with-micro-transitions/
- Adobe frequency separation: https://www.adobe.com/products/photoshop/frequency-separation.html
- Adobe Face-Aware Liquify: https://helpx.adobe.com/in_hi/photoshop/how-to/face-aware-liquify.html
