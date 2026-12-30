# device-3d-replica

[中文](README.md) | English

An AI agent skill for recreating digital devices in 3D from real-world references. Use it to build or correct a specific camera, lens, handheld console, or audio device, or to check an existing model's shape, assembly, and movement.

The skill does not include modeling software or ready-made models. It gives an agent a way to work: research the device, assess what the evidence supports, write a project specification, build the model, and check the final result against the real object. Confirmed details, estimates, and unknowns are recorded separately.

## Demo

These screenshots come from **Break The Camera**, a project made using this approach. They show the Minolta TC-1 model assembled, in ordered disassembly, and fully exploded. They illustrate the presentation; they do not establish that every detail was measured or verified against the real device. The model and website are not included in this repository.

| Assembled model | Ordered disassembly |
| --- | --- |
| ![Minolta TC-1 assembled model](assets/tc1-assembled.jpg) | ![Minolta TC-1 ordered disassembly](assets/tc1-disassembled.jpg) |

![Minolta TC-1 exploded view](assets/tc1-exploded.jpg)

### Checking a viewfinder corner from a fixed angle

[Explore the Hasselblad XPan](https://jacl2010.github.io/Break-The-Camera/#xpan). Both images are model renders. A rear view alone made it hard to tell where the dark trim ended. An oblique view revealed exposed metal between the side panel and the eyepiece. The revised trim wraps around the corner while the eyepiece and flash sync socket remain separately removable.

| Before | After |
| --- | --- |
| ![Exposed corner between the side panel and eyepiece](assets/xpan-corner-before.jpg) | ![Trim wrapping from the sync socket to the eyepiece](assets/xpan-corner-after.jpg) |

Compare the silhouette from the same angle, then check the overall dimensions and the positions of other parts. For interactive models, run the full disassembly cycle twice, once with the accessory mounted and once with it detached. Check which state each cycle restores.

## What it helps with

- Find specifications, repair documents, teardown photos, and videos for the correct model and variant; record sources and gaps.
- Document dimensions, component ownership, assembly order, motion, and review views in a project specification.
- Match the model view to reference photos and check its outline, seams, component relationships, and moving parts.
- Design and check assembled, ordered disassembly, and fully exploded states for interactive exhibits.
- When a user spots an error, check adjacent and similar parts and record a repeatable check.

The method can be used with Blender, GLB, Three.js, and other workflows; the tools depend on the project. It is not intended for concept-only design or editing a single image.

## Install

For Codex, clone the repository into your personal skills directory:

```sh
git clone https://github.com/jacl2010/device-3d-replica-skill.git ~/.codex/skills/device-3d-replica
```

If that directory already exists, check its contents first to avoid overwriting anything. Start a new session after installation, mention `$device-3d-replica` in your request, and provide the device model, variant, desired views or states, and any references you have. For example:

```text
Use $device-3d-replica to recreate this camera. First find photos and teardown
references for the same variant, assess what can be reconstructed, and write
a project specification before modeling.
```

## Contents

- [`SKILL.md`](SKILL.md): research, specification, modeling, and review guidance.
- [`references/replica-spec.md`](references/replica-spec.md): project specification template.
- [`scripts/compare_views.py`](scripts/compare_views.py): helper for creating a local reference/render comparison page.
- [`agents/openai.yaml`](agents/openai.yaml): skill display metadata for Codex.

The comparison script requires Python 3. Match the framing in your renderer first, then run:

```sh
python3 scripts/compare_views.py reference.jpg render.png compare.html
```

Open the generated page in a browser to compare and overlay the images. The script cannot determine a component's real structure or replace section and motion checks.

## Accuracy

Accuracy depends on the available references for the same variant, measurements, and checks performed. Record estimates and gaps in the project specification. Without complete measurements and tolerance checks, a model should not be described as identical to the real device.

## License

[MIT](LICENSE)
