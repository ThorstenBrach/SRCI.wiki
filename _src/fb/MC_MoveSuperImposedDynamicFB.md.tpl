## How it works

MoveSuperImposedDynamic **continuously superimposes an offset** on the running motion: while
`Enable` is TRUE, every change of `ParCmd.Offset` is sent to the robot controller and the robot
follows it on top of its programmed path. The PLC can update the offset in every cycle, e.g. from a
distance sensor.

{{figure bm_superimposed}}

**When to use it:** seam tracking during welding or gluing, following a surface at a constant
distance, compensating a drift that is measured all the time. For a single correction use
{{fb MC_MoveSuperImposedFB}}.

**Conditions:** the running motion must allow it – `Manipulation` = TRUE in its ParCmd (e.g.
{{fb MC_MoveLinearAbsoluteFB}}).

**Important parameters:**

- `Offset` (X, Y, Z [mm], Rx, Ry, Rz [°]) and `ReferenceType`: *TOOL* – in the coordinate system of
  tool `ToolNo` (`FrameNo` is ignored), *FRAME* – in the frame `FrameNo`. For seam tracking the
  tool coordinate system is usually the natural choice: "left/right of the seam" and "distance to
  the surface" do not change with the direction of the path.
- `VelocityDiffRate`, `AccelerationDiffRate`, `DecelerationDiffRate`, `JerkDiffRate` [%] limit how
  fast the robot follows an offset change (within the limits of the robot). `VelocityDiffRate`
  ≤ 0 uses the speed of the superimposed motion. The start value of the other three is 0, which
  means the internal minimum, although the field documentation names "< 0 = default" – set -1 for
  the default of the robot, or a value that is fast enough for your sensor signal.
- `InterpolationMode`: *Linear_interpolation* (default) or *Direct_interpolation* (point-to-point)
  for the movement to the new offset.

**Behavior over time:** rising edge of `Enable` – the block checks the parameters and sends the
command; `Enabled` while it works. Each change of `ParCmd` is sent and confirmed with
`ParameterAccepted`. `OutCmd.OffsetReached` is TRUE when the robot has reached the current offset,
`Progress` shows how much of the last change is done. `Enable` FALSE (or an error) ends the
superimposition and the robot returns to the original path.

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

### C++

```cpp
auto& dyn = client.create<MC_MoveSuperImposedDynamicFB>();
client.enable(dyn);
for (const REAL correction : corrections) {     // e.g. from a sensor
    client.call([&] { dyn.ParCmd.Offset.Z = correction; });
}
client.disable(dyn);
```

## See also

{{fb MC_MoveSuperImposedFB}} · [Motion parameters](Concepts-MotionParameters)
