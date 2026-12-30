# Notice: third-party assets and trademarks

mesh2cad's own work (the source code, scripts, agent skill, documentation, and the images and plots we produced) is licensed under the
GNU General Public License v3.0 or later. See [LICENSE](LICENSE).

**Not covered by that license:**
- `experiments/*/input/` and `assets/`: the source vehicle meshes, and the cleaned, scaled and remeshed versions made from them, come from
  third-party assets (extracted from video games). They remain the property of their respective rights holders. They are included only so
  the experiments can be reproduced and built on, for research and personal use.
- The design of the vehicles themselves, and the derived CAD/mesh outputs to the extent they reproduce that design, may be protected by the
  manufacturer's design rights.
- "Porsche", "911" and "GT3" are trademarks of Dr. Ing. h.c. F. Porsche AG. "Lamborghini" and "Miura" are trademarks of Automobili
  Lamborghini S.p.A. "Peel" and "P50" belong to their respective owners. This project is not affiliated with, endorsed by or sponsored by these companies or by any game publisher. Names are used only to identify the part being studied.

If you are a rights holder and want an asset removed, please open an issue.

**Third-party code:** `experiments/03-porsche-911-gt3-hood-subd-to-nurbs/tools/blendcheck/` and `skills/mesh-to-subd-nurbs/tools/blendcheck/` contain a copy of SolidCraft's Blender
reader (© 2026 SolidCraft contributors, MIT license). `experiments/02-lamborghini-miura-p400-body-panels/scripts/thicken/thicken_core.py`
(also copied to `skills/print-ready-thickening/scripts/`) is a reference implementation shared by a community member, with small additions.
