# For agents working in this repository

Goal: turn vehicle meshes from games and scans into clean CAD and printable parts, one numbered experiment at a time.

**Start here**
1. New car, or several panels of one: follow [`skills/full-car-rebuild/SKILL.md`](skills/full-car-rebuild/SKILL.md). It lists the stages, the check after each one, and which script does what.
2. One part, such as a hood: follow [`skills/mesh-to-subd-nurbs/SKILL.md`](skills/mesh-to-subd-nurbs/SKILL.md).
3. A surface that has to become printable: follow [`skills/print-ready-thickening/SKILL.md`](skills/print-ready-thickening/SKILL.md).
4. Read the newest experiment's README, above all what went wrong and what is still open. Newest full car: [experiment 08](experiments/08-peel-p50-full-car/README.md), with parts meant to be built. For large panels with shut lines and character lines, also read [experiment 07](experiments/07-lamborghini-miura-p400-full-car/README.md).
5. Parts that must fit together, a chassis, print pieces or a buck: [`buildable.md`](skills/full-car-rebuild/references/buildable.md).

**Rules**
- Millimetres at real size; +x = the car's left, −y = front, z up. (The GT3 hood files are older and use y up.)
- Don't change finished experiments. Start a new numbered folder and say what is different.
- Report what is not good as plainly as what is, with numbers and pictures.
- General tools go into `skills/*/scripts/`; scripts for one car stay in its experiment.
- Files over 50 MB go into the release, not into git.
- Meshes from games belong to their owners: see [NOTICE.md](NOTICE.md).
