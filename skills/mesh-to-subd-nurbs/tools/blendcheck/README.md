# blendcheck

Checks a `.blend` file the way SolidCraft's **Import Blender Forms** reads it, without building SolidCraft.

It is a standalone copy of SolidCraft's Blender Forms reader (`crates/io/src/blend.rs`, `blend/dna.rs`, `blend/mesh.rs`,
`blend/mesh/shapes.rs`). Small stand-ins in `src/main.rs` replace the kernel helpers it calls, and the cage validation is ported from
`feature-forms`. The Mirror modifier is not supported in this copy.

```sh
cargo build
./target/debug/blendcheck my_cage.blend
```

It prints every Form it would import (points, faces by size, edge and vertex creases, subdivision level, bounds in mm) or the exact
error SolidCraft would show. The first version of the hood cage was refused here ("all-quad control cage" required), which is how we
found that SolidCraft needs a cage with no triangles.

The copied reader code is from SolidCraft, © 2026 SolidCraft contributors, used under the MIT license (SolidCraft is dual-licensed
MIT / Apache-2.0). The copy may lag behind SolidCraft's current reader.
