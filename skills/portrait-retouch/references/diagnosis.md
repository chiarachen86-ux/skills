# Diagnosis and adjustment rules

## Contents

1. Evidence hierarchy
2. Capture before anatomy
3. Geometry measurements
4. Portrait tone and texture
5. Engineering guardrails
6. Diagnosis template

## 1. Evidence hierarchy

Use three confidence levels:

- **Measured:** Supported by reliable landmarks or pixel measurements on the supplied image.
- **Visually supported:** Repeatedly visible at more than one zoom level, but not measured.
- **Ambiguous:** Plausibly caused by pose, expression, lighting, occlusion, perspective, or landmark error. Do not reshape by default.

Phrase conclusions as properties of the photograph. Say “the image-left eye is more open in this frame,” not “the subject permanently has a defective eye.”

## 2. Capture before anatomy

### Near-camera perspective

Treat a face-filling smartphone portrait as likely to contain near-camera perspective, especially when the nose and middle face dominate while the ears and outer contour recede. Do not infer true nose width, midface length, cheek projection, or chin projection from that image alone.

Near-camera perspective is not the same as optical radial distortion:

- Perspective comes from camera-to-subject distance and depth differences across the face.
- Radial distortion comes from the lens and requires calibration or a lens profile for reliable correction.

Do not use Lensfun or a generic OpenCV undistortion pass to claim that near-camera facial perspective has been corrected.

When metadata and 3D shape are unknown, treat generative “portrait-distance normalization” as an experimental presentation variant, not recovery of the true face. Prefer a second reference photographed around 1.2–1.6 metres away when the user can provide one.

### Pose and expression

Check whether eye opening, brow height, mouth corners, jaw radii, and nostril visibility follow a small head rotation, tilt, blink, or uneven muscle activation. Preserve differences that track pose unless the user specifically wants a presentation correction.

### Lighting

Do not reshape a shadow. Test whether a broad dark region follows the known light direction or creates legitimate three-dimensional form. Correct small patchy transitions separately from structural shadows.

## 3. Geometry measurements

### Coordinate language

Always start with image-side labels:

- `image-left` means the left side of the displayed image;
- `image-right` means the right side of the displayed image.

Add the subject-side label in parentheses when needed. Never use bare “left eye” in an executable prompt.

### Eyes

Measure or estimate separately:

- horizontal corner-to-corner width;
- vertical aperture from the two central upper/lower lid pairs;
- visible aperture polygon area;
- height-to-width ratio;
- canthal-axis angle;
- iris size and centre when dense landmarks are available.

Identify whether the difference is width, vertical opening, eyelid arc, tilt, iris scale, gaze, or a mixture. Do not “enlarge the smaller eye” as a single operation.

Default correction:

- correct about 35–55% of a measured vertical-aperture difference;
- move both sides toward a midpoint when both can be edited safely;
- lock inner and outer corners, iris and pupil scale, gaze, eye spacing, and the outer orbital area;
- preserve a small residual asymmetry;
- do not create a new eyelid crease or copy one eye onto the other.

### Face contour and jaw

Compare paired contour radii around a robust centreline. Distinguish nearly symmetric outer endpoints from a local lower-cheek or jaw discontinuity.

Default correction:

- move paired local points 40–60% toward their midpoint;
- preserve combined width and mandibular mass unless global width is independently supported;
- use large, smooth influence fields with fixed anchors at the hairline, ears, neck, and background;
- do not convert local balancing into global slimming.

### Nose, mouth, and chin

Check centre alignment, paired widths, corner height, and relation to the pose. Default changes to zero when perspective, pose, or lighting remains a plausible explanation.

Do not automatically narrow the nose, widen the mouth, increase smile, lengthen the chin, or square the jaw. These are template choices, not diagnoses.

### Brows

Compare brow-to-eye distance on each side rather than absolute image height. An absolute height difference that follows head tilt does not justify levelling the brows.

## 4. Portrait tone and texture

Do not infer a gendered beauty formula from the subject's appearance. Match the finish to the user's request and default to preserving:

- pores and fine skin texture;
- facial hair density and follicles when present;
- makeup edges, colours, and intentional skin finish when present;
- stable moles, scars, laugh lines, and identity marks;
- natural orbital depth and brow-ridge shadows;
- existing jaw mass and cheek volume.

Classify marks before removal:

- remove only clearly temporary raised blemishes or user-confirmed distractions;
- preserve stable marks by default;
- do not erase under-eye anatomy, nasolabial structure, or forehead texture.

Use two distinct tone passes:

1. **Corrective dodge and burn:** Even small patchy transitions without changing three-dimensional form.
2. **Structural dodge and burn:** Very lightly clarify existing brow, cheek, nose-side, jaw, and chin planes under the original light direction.

Use frequency separation only to isolate residual colour/tone from texture. It does not perform retouching by itself and must not become wholesale blur.

## 5. Engineering guardrails

These are identity-safety workflow defaults for unspecified requests, not universal scientific beauty rules. When the user explicitly requests a stronger change, isolate it, record the approved strength, and preserve all untargeted anchors:

- keep mean landmark displacement below about 1% of face width;
- keep local maximum displacement below about 2% without explicit approval;
- default eye spacing, iris size, nose width, mouth width, chin length, and full face width to unchanged;
- correct asymmetry partially, not completely;
- reduce a requested edit when it conflicts with identity or scene anchors;
- use original-resolution inspection to distinguish texture from colour or compression artefacts.

Generative editors do not guarantee numerical pixel movement. Treat numbers in prompts as directional bounds. Use deterministic local warps when exactness matters.

An app's `20/100` reshape slider is not a literal 20% reduction in landmark distance. If the user supplies a large number, record whether it means a UI slider, pixel displacement, landmark ratio, or an informal strength request. Keep subjective requested reshaping in a separate comparison branch and do not present it as an anatomical need.

## 6. Diagnosis template

```text
Source limitations:
- [perspective / pose / lighting / expression / metadata]

Identity anchors:
- [features that must stay fixed]

Adjustment map:
1. Observation:
   Likely cause:
   Operation:
   Strength or upper bound:
   Locked anchors:
   Confidence:

Unsupported changes held at zero:
- [nose / mouth / chin / forehead / global width as applicable]

Preview plan:
- capture-only:
- geometry-only:
- tone-and-texture-only:
```
