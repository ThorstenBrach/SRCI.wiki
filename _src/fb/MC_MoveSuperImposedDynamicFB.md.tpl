## How it works

**Continuously superimposes an offset** while `Enable` is TRUE – each change of `Offset` is applied
at once (e.g. seam tracking). `OutCmd.OffsetReached` is TRUE when the current offset is reached.

- The running motion must allow it (`Manipulation` = TRUE in the motion block).
- `Offset` (X, Y, Z, Rx, Ry, Rz) in the tool or frame (`ReferenceType`).
- `VelocityDiffRate`, `AccelerationDiffRate`, … are added to the dynamics of the running motion (within
  the limits of the robot); -1 = default.
- `InterpolationMode`: linear or direct (point-to-point) movement to the offset.
- `Enable` FALSE (or an error) returns the robot to the original path.

<!-- parameters -->

## Examples

<!-- st Track -->
<!-- done -->
Track.ParCmd.Offset.Z := SeamCorrection;    // updated in every cycle
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveSuperImposedDynamicFB

dyn = MC_MoveSuperImposedDynamicFB()
client.enable(dyn)
for correction in corrections:          # e.g. from a sensor
    client.set(dyn.ParCmd.Offset, Z=correction)
client.disable(dyn)
```

## See also

{{fb MC_MoveSuperImposedFB}}
