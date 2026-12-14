use super::*;
pub(super) fn apply(_object: View<'_, '_>, _modifier: View<'_, '_>, _cage: Cage) -> Result<Cage> { Err(bad("checker: Mirror modifier not supported here")) }
