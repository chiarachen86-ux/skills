# Prompt construction and staged tests

## Contents

1. Prompt grammar
2. Shared identity block
3. Capture-only template
4. Geometry-only template
5. Tone-and-texture template
6. Final composite template
7. User-preference override template
8. Output and comparison contract

## 1. Prompt grammar

Build every edit instruction from six fields:

```text
OBSERVATION → CAUSE/UNCERTAINTY → LOCAL OPERATION → AMOUNT → LOCKED ANCHORS → PROHIBITIONS
```

Bad:

```text
Make the person more attractive, perfectly symmetrical and cinematic.
```

Good:

```text
In this frame, the image-left eye has a larger vertical aperture while horizontal widths are similar. Reduce only image-left vertical aperture and increase only image-right vertical aperture halfway toward their measured midpoint. Preserve both eye corners, iris size, gaze, eye spacing and natural residual asymmetry.
```

Use one prompt per isolated preview. Do not ask a generative model to simulate an entire Photoshop layer stack in a diagnostic preview.

## 2. Shared identity block

Include this block in every generative edit:

```text
Edit the supplied portrait of the same person. Treat the original as the strict identity, expression, gaze, pose, crop, face-width, hairline, hairstyle, hair volume, facial hair or makeup when present, clothing and background anchor. Change only the module named below. Do not redesign unrequested facial features. If the requested local change would cause identity drift, background distortion or compensating changes elsewhere, reduce the local change instead.
```

Add source-specific anchors such as moles, scars, nose marks, earrings, glasses, or room geometry.

## 3. Capture-only template

```text
[SHARED IDENTITY BLOCK]

MODULE: capture presentation only.

Observed capture issue:
[Describe likely near-camera perspective, head pose, optical distortion, lighting or crop. State the confidence and missing metadata.]

Operation:
[Apply one capture correction at the user's requested strength. For uncertain near-camera perspective, request a clearly labelled portrait-distance presentation variant, not recovery of true anatomy.]

Keep fixed:
All local feature shapes, eye asymmetry, nose identity, mouth, chin, overall face width, expression, texture and background.

Do not beautify, slim, symmetrize, reshape individual features, invent hidden ears, change the camera angle dramatically or reframe the portrait.
```

## 4. Geometry-only template

```text
[SHARED IDENTITY BLOCK]

MODULE: measured local facial geometry only. Do not retouch skin, colour or lighting.

Eye observation:
- image-left (subject's [side]): [width, vertical aperture, area, shape, confidence]
- image-right (subject's [side]): [width, vertical aperture, area, shape, confidence]

Eye operation:
[State separate horizontal and vertical operations. Move only 35–55% toward the midpoint by default.]

Eye anchors:
Preserve inner and outer corners, iris and pupil size, gaze, eye spacing, eyelid type, catchlights, orbital contour and a small residual asymmetry.

Contour observation:
[State whether outer face width is already balanced and identify only the local paired contour difference.]

Contour operation:
[Move paired local points 40–60% toward the midpoint while preserving combined width and jaw mass.]

Locked at zero unless independently supported:
global face width, forehead height, cheekbone width, nose width/height, mouth width, smile, lip thickness, chin length/projection and jaw redesign.

No V-line, pointed chin, hollow cheeks, generic square jaw, perfect symmetry, enlarged eyes, new eyelid crease or face replacement.
```

## 5. Tone-and-texture template

```text
[SHARED IDENTITY BLOCK]

MODULE: light, colour and texture only. Do not move any facial landmark or contour.

Corrective tone:
[List small patchy dark/light transitions. Reduce only the irregular component while preserving structural shadows and under-eye anatomy.]

Structural tone:
Very lightly clarify only the subject's existing brow, cheek, nose-side, jaw and chin planes under the original lighting direction. Do not paint new anatomy.

Colour:
[Correct localized colour inconsistency without whitening or changing the overall scene ambience.]

Texture:
Remove only clearly temporary raised blemishes. Preserve pores, follicles, stubble, stable moles/scars, fine lines and identity marks. Use frequency-separation logic only for residual mismatch; do not blur globally.

No geometry change, makeup, eyeliner, lipstick, eyebrow redesign, waxy skin, pore erasure, beauty glow, HDR or global oversharpening.
```

## 6. Final composite template

Start again from the original image and include only the changes the user approved:

```text
[SHARED IDENTITY BLOCK]

Create the final retouch at the user's requested strength using only these approved operations:

Capture:
- [approved operation and strength]

Local geometry:
- [approved eye operation]
- [approved contour operation]

Tone and texture:
- [approved corrective tone]
- [approved colour and texture]

Explicitly unchanged:
- [all rejected or unsupported features]

Match the approved previews without increasing their strength. Preserve the original scene and identity. When operations conflict, prioritize identity and reduce the edit.
```

## 7. User-preference override template

Use this only when the user explicitly requests a reshape that the diagnosis does not independently support:

```text
[SHARED IDENTITY BLOCK]

MODULE: subjective user-preference experiment only.

Requested direction:
- [requested nose, face-width, jaw, mouth, chin or other change]

Interpretation:
- [state whether the number is a UI slider, landmark percentage, pixel amount or informal strength]

Apply only this preference within the agreed strength. Do not compensate by moving other features. Preserve all identity and scene anchors. Keep this version separate from the evidence-led diagnosis previews and do not imply that the change corrects a defect.
```

## 8. Output and comparison contract

Use predictable names:

```text
00_original.ext
01_capture_only.png
02_geometry_only.png
03_tone_texture_only.png
04_user_preference_only.png   # only when explicitly requested
05_final_approved.png
06_comparison.png
07_manifest.md
```

Return a comparison table:

| Version | Only intended change | Side effects found | Recommendation |
|---|---|---|---|
| Capture | ... | ... | ... |
| Geometry | ... | ... | ... |
| Tone/texture | ... | ... | ... |

Do not collapse distinct previews into a single “best” score. Ask the user to compare recognizable trade-offs when more than one direction remains valid.
