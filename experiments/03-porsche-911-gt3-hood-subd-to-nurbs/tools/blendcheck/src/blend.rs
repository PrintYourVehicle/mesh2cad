use crate::{IoError, Result};
use crate::solidcraft_feature_forms::Cage;
use std::io::Read;
mod dna;
mod mesh;
pub const MAX_BLEND_BYTES: usize = 256 << 20;
const SUBSURF_USE_CREASE: u64 = 1 << 4;
#[derive(Clone, Debug)]
pub struct Object { pub name: String, pub cage: Cage, pub levels: usize }
#[derive(Clone, Debug, Default)]
pub struct Import { pub objects: Vec<Object>, pub rejected: Vec<String> }
fn bad(message: impl Into<String>) -> IoError {
    IoError::Invalid(format!("Blender: {}", message.into()))
}

fn expanded(bytes: &[u8]) -> Result<Vec<u8>> {
    if bytes.len() > MAX_BLEND_BYTES {
        return Err(bad("file exceeds 256 MiB"));
    }
    let mut out = Vec::new();
    if bytes.starts_with(&[0x1f, 0x8b]) {
        flate2::read::MultiGzDecoder::new(bytes).take(MAX_BLEND_BYTES as u64 + 1).read_to_end(&mut out).map_err(|e| bad(e.to_string()))?;
    } else if bytes.starts_with(&[0x28, 0xb5, 0x2f, 0xfd]) {
        let mut remaining = bytes;
        let mut frames = 0;
        while !remaining.is_empty() {
            frames += 1;
            if frames > 100_000 {
                return Err(bad("too many compression frames"));
            }
            let before = remaining.len();
            if remaining.len() >= 8 {
                let magic = u32::from_le_bytes(remaining[..4].try_into().map_err(|_| bad("compression header"))?);
                if (0x184d2a50..=0x184d2a5f).contains(&magic) {
                    let len = u32::from_le_bytes(remaining[4..8].try_into().map_err(|_| bad("compression skip length"))?) as usize;
                    remaining = remaining
                        .get(8usize.checked_add(len).ok_or_else(|| bad("compression skip overflow"))?..)
                        .ok_or_else(|| bad("truncated compression skip frame"))?;
                    continue;
                }
            }
            let mut decoder =
                ruzstd::decoding::StreamingDecoder::new_with_max_window_size(remaining, MAX_BLEND_BYTES as u64).map_err(|e| bad(e.to_string()))?;
            let budget = MAX_BLEND_BYTES.saturating_sub(out.len()) as u64 + 1;
            decoder.by_ref().take(budget).read_to_end(&mut out).map_err(|e| bad(e.to_string()))?;
            if out.len() > MAX_BLEND_BYTES {
                return Err(bad("expanded file exceeds 256 MiB"));
            }
            remaining = decoder.into_inner();
            if remaining.len() >= before {
                return Err(bad("compression decoder made no progress"));
            }
        }
    } else {
        return Ok(bytes.to_vec());
    }
    if out.len() > MAX_BLEND_BYTES {
        return Err(bad("expanded file exceeds 256 MiB"));
    }
    Ok(out)
}

/// Read all supported mesh objects as independent editable Forms. Unsupported
/// modifiers are explicit rejections, so their evaluated appearance is not lost
/// without notice. Loading a file never executes its scripts.
pub fn read(bytes: &[u8]) -> Result<Import> {
    let bytes = expanded(bytes)?;
    let file = dna::File::read(&bytes)?;
    mesh::read(&file)
}

