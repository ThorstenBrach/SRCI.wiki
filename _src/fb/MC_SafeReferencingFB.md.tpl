## How it works

Runs the **safe referencing** of the robot: the robot moves to a safe reference position and the
safety controller checks there that the measured position of the axes is correct (with a sensor
or a confirmation of the user). Many safety controllers ask for it after a restart or at fixed
intervals; until it is done, safe functions may be limited.

- `ParCmd.JointPosition`: the reference position to move to, usually read with
  {{fb MC_ReadSafeReferencePositionFB}}.
- `MaximumDistance` [mm] > 0 refuses the motion if the TCP is farther away than this – a protection
  against unexpected long moves; `0` means the robot must already stand there; `< 0` (default)
  no limit.
- Speed and `ToolNo` as for a motion: `VelocityRate`, `AccelerationRate` … [%] < 0 (default) use
  the default dynamics of the robot; `MoveTime` > 0 sets the duration of the move instead of the
  speed. The command is buffered like a motion (`AbortingMode` default `BUFFER`, `SequenceFlag`).
- `OutCmd.Status` tells how far the referencing is:

| Status | Meaning | What to do |
|---|---|---|
| 0 | not started | – |
| 1 | in progress | wait |
| 2 | completed for all required positions | done |
| 3 | another position needs to be referenced | run the block again with the next position |
| 4 | the user has to confirm something | confirm at the robot, then go on |

With several reference positions, execute the block once per position until `Status` = 2.

The figure shows this with two reference positions, read before with
{{fb MC_ReadSafeReferencePositionFB}}:

{{figure fbb_safe_referencing}}

<!-- parameters -->

## Examples

<!-- st SafeRef -->
SafeRef.ParCmd.JointPosition   := RefPos[RefIndex];
SafeRef.ParCmd.MaximumDistance := 200.0;      // refuse if more than 200 mm away
SafeRef.ParCmd.VelocityRate    := 20.0;
<!-- done -->
CASE SafeRef.OutCmd.Status OF
  2: Referenced := TRUE;
  3: RefIndex   := RefIndex + 1;              // next position, execute again
END_CASE
<!-- /st -->

> [!CAUTION]
> The robot moves. Check the reference position and the way to it before the first run, and use
> a low speed.

### Python

```python
from srci.fb import MC_SafeReferencingFB

for position in positions:                    # from MC_ReadSafeReferencePositionFB
    ref = MC_SafeReferencingFB()
    ref.ParCmd.JointPosition = position
    ref.ParCmd.MaximumDistance = 200.0
    ref.ParCmd.VelocityRate = 20.0
    status = client.execute(ref, timeout=120.0).OutCmd.Status
    if status == 2:
        break
```

### C++

```cpp
for (const auto& position : positions) {      // from MC_ReadSafeReferencePositionFB
    MC_SafeReferencingFB ref;
    ref.ParCmd.JointPosition = position;
    ref.ParCmd.MaximumDistance = 200.0F;
    ref.ParCmd.VelocityRate = 20.0F;
    if (int(client.execute(ref, 120.0).OutCmd.Status) == 2) break;
}
```

## See also

{{fb MC_ReadSafeReferencePositionFB}} · {{fb MC_BrakeTestFB}} · [Operation modes and safety](Concepts-OperationModes)
