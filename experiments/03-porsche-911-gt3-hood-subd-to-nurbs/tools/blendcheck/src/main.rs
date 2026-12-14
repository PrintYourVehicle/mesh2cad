// Standalone copy of SolidCraft's Blender Forms reader (crates/io/src/blend*), with tiny shims for the kernel
// helpers it calls, so a .blend can be checked exactly as SolidCraft's "Import Blender Forms" parses it.
mod blend;
#[derive(Debug)]
pub enum IoError { Invalid(String) }
impl std::fmt::Display for IoError { fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result { match self { IoError::Invalid(s) => write!(f, "{s}") } } }
pub type Result<T> = std::result::Result<T, IoError>;
pub mod cad_geom { pub mod det { pub trait DetMath { fn det_sin_cos(self) -> (f64, f64); } impl DetMath for f64 { fn det_sin_cos(self) -> (f64, f64) { self.sin_cos() } } } }
pub mod solidcraft_kernel {
    pub mod api {
        #[derive(Clone, Copy, Debug, PartialEq)] pub struct Vec3 { pub x: f64, pub y: f64, pub z: f64 }
        impl Vec3 { pub const ZERO: Vec3 = Vec3 { x: 0.0, y: 0.0, z: 0.0 }; pub fn new(x: f64, y: f64, z: f64) -> Self { Vec3 { x, y, z } } pub fn is_finite(&self) -> bool { self.x.is_finite() && self.y.is_finite() && self.z.is_finite() } }
    }
    pub mod affine {
        pub type Matrix = [[f64; 4]; 4];
        pub fn then(a: &Matrix, b: &Matrix) -> Result<Matrix, ()> { let mut m = [[0.0; 4]; 4]; for i in 0..4 { for j in 0..4 { for k in 0..4 { m[i][j] += a[i][k] * b[k][j]; } } } Ok(m) }
    }
    pub mod services {
        pub mod mesh_edit {
            use super::super::api::Vec3;
            pub fn reverses_winding(m: &[[f64; 4]; 4], minimum: f64) -> Option<bool> {
                let (x, y, z) = (m[0], m[1], m[2]);
                let det = x[0] * (y[1] * z[2] - y[2] * z[1]) - x[1] * (y[0] * z[2] - y[2] * z[0]) + x[2] * (y[0] * z[1] - y[1] * z[0]);
                (det.is_finite() && det.abs() >= minimum).then_some(det < 0.0)
            }
            pub fn deform(base: Vec3, key: Vec3, reference: Vec3, weight: f64) -> Option<Vec3> {
                let v = Vec3::new(base.x + (key.x - reference.x) * weight, base.y + (key.y - reference.y) * weight, base.z + (key.z - reference.z) * weight); v.is_finite().then_some(v)
            }
            pub fn placed_point(m: &[[f64; 4]; 4], p: Vec3, unit: f64) -> Option<Vec3> {
                let q = [p.x * m[0][0] + p.y * m[1][0] + p.z * m[2][0] + m[3][0], p.x * m[0][1] + p.y * m[1][1] + p.z * m[2][1] + m[3][1], p.x * m[0][2] + p.y * m[1][2] + p.z * m[2][2] + m[3][2]];
                let v = Vec3::new(q[0] * unit, q[1] * unit, q[2] * unit); v.is_finite().then_some(v)
            }
        }
        pub mod mesh_edit_deform {}
        pub mod form_curves {
            use super::super::api::Vec3;
            pub fn segment_direction(v: Vec3) -> Option<Vec3> { let n = (v.x * v.x + v.y * v.y + v.z * v.z).sqrt(); (n > 1e-12).then(|| Vec3::new(v.x / n, v.y / n, v.z / n)) }
        }
    }
}
pub mod solidcraft_feature_forms {
    use crate::solidcraft_kernel::api::Vec3;
    use std::collections::{BTreeMap, BTreeSet};
    pub const MAX_POINTS: usize = 40_000; pub const MAX_FACES: usize = 30_000;
    #[derive(Clone, Debug, PartialEq)] pub struct EdgeCrease { pub edge: [usize; 2], pub sharpness: f64 }
    #[derive(Clone, Debug, PartialEq)] pub struct VertexCrease { pub vertex: usize, pub sharpness: f64 }
    #[derive(Clone, Debug, Default, PartialEq)] pub struct Cage { pub points: Vec<Vec3>, pub faces: Vec<Vec<usize>>, pub edge_creases: Vec<EdgeCrease>, pub vertex_creases: Vec<VertexCrease> }
    fn key(a: usize, b: usize) -> (usize, usize) { (a.min(b), a.max(b)) }
    impl Cage {
        // port of feature-forms Cage::validate / topology()
        pub fn validate(&self) -> Result<(), String> {
            if self.points.len() > MAX_POINTS || self.faces.len() > MAX_FACES { return Err("editable cage budget exceeded".into()); }
            if self.points.iter().any(|p| !p.is_finite() || p.x.abs().max(p.y.abs()).max(p.z.abs()) > 100_000.0) { return Err("coordinates must be finite and within 100000 mm".into()); }
            struct E { faces: Vec<usize>, forward: bool, a: usize, b: usize }
            let mut edges: Vec<E> = vec![]; let mut lookup = BTreeMap::new(); let mut incident = vec![Vec::new(); self.points.len()]; let mut unique = BTreeSet::new();
            for (fi, face) in self.faces.iter().enumerate() {
                if !(3..=32).contains(&face.len()) { return Err("faces require 3..32 distinct vertices".into()); }
                let mut s = face.clone(); s.sort_unstable();
                if s.windows(2).any(|w| w[0] == w[1]) || !unique.insert(s) { return Err("repeated vertex or duplicate face".into()); }
                for &v in face { if v >= self.points.len() { return Err("invalid vertex".into()); } incident[v].push(fi); if incident[v].len() > 64 { return Err("vertex valence exceeds 64".into()); } }
                for i in 0..face.len() { let (a, b) = (face[i], face[(i + 1) % face.len()]); let k = key(a, b);
                    if let Some(&ei) = lookup.get(&k) { let e: &mut E = &mut edges[ei]; if e.faces.len() != 1 || e.forward == (a < b) { return Err("nonmanifold edge or inconsistent winding".into()); } e.faces.push(fi); }
                    else { lookup.insert(k, edges.len()); edges.push(E { faces: vec![fi], forward: a < b, a: k.0, b: k.1 }); } }
            }
            let mut vedges = vec![Vec::new(); self.points.len()];
            for (ei, e) in edges.iter().enumerate() { vedges[e.a].push(ei); vedges[e.b].push(ei); }
            for (v, faces) in incident.iter().enumerate() {
                let es = &vedges[v]; let bnd = es.iter().filter(|&&i| edges[i].faces.len() == 1).count();
                if faces.is_empty() || !matches!(bnd, 0 | 2) { return Err(format!("unused or nonmanifold vertex {v}")); }
                let mut reached = BTreeSet::new(); let mut pending = vec![faces[0]];
                while let Some(f) = pending.pop() { if !reached.insert(f) { continue; } for &ei in es { if edges[ei].faces.contains(&f) { pending.extend(edges[ei].faces.iter().copied().filter(|n| !reached.contains(n))); } } }
                if reached.len() != faces.len() { return Err(format!("disconnected vertex fan at {v}")); }
            }
            let mut seen = BTreeSet::new();
            for c in &self.edge_creases { if !c.sharpness.is_finite() || !(0.0..=10.0).contains(&c.sharpness) || !lookup.contains_key(&key(c.edge[0], c.edge[1])) || !seen.insert(key(c.edge[0], c.edge[1])) { return Err("invalid or duplicate edge crease".into()); } }
            let mut seen = BTreeSet::new();
            for c in &self.vertex_creases { if !c.sharpness.is_finite() || !(0.0..=10.0).contains(&c.sharpness) || c.vertex >= self.points.len() || !seen.insert(c.vertex) { return Err("invalid or duplicate vertex crease".into()); } }
            Ok(())
        }
    }
}
fn main() {
    let path = std::env::args().nth(1).expect("path");
    let bytes = std::fs::read(&path).expect("read");
    match blend::read(&bytes) {
        Err(e) => { println!("SOLIDCRAFT IMPORT ERROR: {e}"); std::process::exit(2) }
        Ok(imp) => {
            for o in &imp.objects {
                let c = &o.cage; let (mut lo, mut hi) = ([f64::MAX; 3], [f64::MIN; 3]);
                for p in &c.points { for (k, v) in [p.x, p.y, p.z].iter().enumerate() { lo[k] = lo[k].min(*v); hi[k] = hi[k].max(*v); } }
                let mut sizes = std::collections::BTreeMap::new(); for f in &c.faces { *sizes.entry(f.len()).or_insert(0) += 1; }
                println!("FORM '{}': {} points, faces by size {:?}, {} edge creases (sharpness {:?}), {} vertex creases, subdivision level {}, bounds mm {:.1?} .. {:.1?}",
                    o.name, c.points.len(), sizes, c.edge_creases.len(), c.edge_creases.first().map(|x| x.sharpness), c.vertex_creases.len(), o.levels, lo, hi);
                println!("  first point {:?}", c.points.first());
            }
            for r in &imp.rejected { println!("REJECTED: {r}"); }
        }
    }
}
