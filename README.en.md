# device-3d-replica

[中文](README.md) | English

A 3D reconstruction skill for coding agents. Use real-world references to build or refine a specific camera, lens, handheld console, or audio device, or to check an existing model’s shape, assembly, and movement.

## Modeling workflow

Start with photos, service manuals, and teardown videos of the same variant. Document how the body panels, internal parts, and drive mechanisms fit together, distinguishing confirmed details from estimates and unknowns. Check proportions and assembly with a rough model, refine it in Blender, then compare its appearance, disassembly, and reassembly with the real device.

The skill includes [modeling and validation tools](references/tools.md). For full GLB projects, the [workflow script](references/harness.md) saves checkpoints so you can resume from the affected stage when references or models change. Install modeling software separately.

## Demo

These screenshots come from **Break The Camera**, a project made using this approach. They show the Minolta TC-1 model assembled, in ordered disassembly, and fully exploded. They illustrate the presentation; they do not establish that every detail was measured or verified against the real device. The model and website are not included in this repository.

| Assembled model | Ordered disassembly |
| --- | --- |
| ![Minolta TC-1 assembled model](assets/tc1-assembled.jpg) | ![Minolta TC-1 ordered disassembly](assets/tc1-disassembled.jpg) |

![Minolta TC-1 exploded view](assets/tc1-exploded.jpg)


## What it helps with

- Find specifications, repair documents, teardown photos, and videos for the correct model and variant; record sources and gaps.
- Document dimensions, component ownership, assembly order, motion, and review views in a project specification.
- Match the model view to reference photos and check its outline, seams, component relationships, and moving parts.
- Design and check assembled, ordered disassembly, and fully exploded states for interactive exhibits.
- When a user spots an error, check adjacent and similar parts and record a repeatable check.

The method can be used with Blender, GLB, Three.js, and other workflows; the tools depend on the project. It is not intended for concept-only design or editing a single image.

## Setup and usage

Any coding agent that can read project files can follow [SKILL.md](SKILL.md). If your agent supports skill discovery, you can also install the entire folder in its preferred location and use its native invocation syntax.

For a portable setup, run this command from the project root and ask the agent to read the file directly.

```sh
git clone https://github.com/jacl2010/device-3d-replica-skill.git tools/device-3d-replica
```

```text
Read tools/device-3d-replica/SKILL.md and follow its workflow to recreate the camera
in the attachments. Use photos and teardowns of the same variant to assess the body
and internal parts. Then write the specification, build the model, and verify
disassembly and reassembly.
```

Adjust the path if you installed the skill elsewhere. Web research, image inspection, and script execution each require the corresponding tools and permissions.

## Contents

- [SKILL.md](SKILL.md) is the workflow entry point.
- [references/](references/) contains stage guides, the project specification template, and [checkpoint instructions](references/harness.md).
- [scripts/](scripts/) provides modeling, disassembly, and validation tools. See the [tool guide](references/tools.md) for dependencies.
- [agents/openai.yaml](agents/openai.yaml) contains optional OpenAI interface settings. Other agents can ignore it.

The comparison script requires Python 3. Match the framing in your renderer first, then run:

```sh
python3 tools/device-3d-replica/scripts/compare_views.py reference.jpg render.png compare.html
```

Open the generated page in a browser to compare and overlay the images. The script cannot determine a component's real structure or replace section and motion checks.

## Accuracy

Accuracy depends on the available references for the same variant, measurements, and checks performed. Record estimates and gaps in the project specification. Without complete measurements and tolerance checks, a model should not be described as identical to the real device.

## License

[MIT](LICENSE)
