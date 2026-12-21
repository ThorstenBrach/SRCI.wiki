## How it works

**Switches the collision detection of the robot on (`ActivateMonitoring` = TRUE) or off and sets
how sensitive it is.** Typically the robot controller compares the motor torques with the torques
expected from its model; a larger difference counts as a collision. On a collision the robot stops, reports
an error and sets `CollisionDetected` in the [user data](Concepts-UserData); after the
acknowledgement ({{fb MC_GroupResetFB}}) the motion can be continued.

**When to use:** protect tool, part and robot against crashes during commissioning and in
operation. Switch it off or make it less sensitive for phases with intended contact – pressing a
part into a fixture, inserting a pin – and switch it back on afterwards. For contact with a defined
force use {{fb MC_ForceLimitFB}} or {{fb MC_ForceControlFB}} instead.

**Parameters:**

- `ReactionMode`: `STANDING_STILL` (stop where the collision happened) or `REVERSED_MOVEMENT` (move
  back along the path to relieve the contact).
- `ThresholdMode`: `AUTOMATIC` – the robot uses its own thresholds, scaled by `Sensitivity` (all axes)
  or `SensitivityAxis[0..6]` (per axis); `MANUAL` – thresholds per axis in `LimitAxis[0..6]`, unit
  chosen with `UnitLimitAxis` (0 = %, 1 = Nm, 2 = mA).
- `Sensitivity` / `SensitivityAxis` [%], 0 … 200: 100 = default of the robot vendor, above = more
  sensitive, below = less, 0 = no detection. **Set them** – the start value in the library is 0.

**Over time:** an Execute block; `Done` when the robot has switched the detection. Where the switch
happens is chosen with the block inputs `ProcessingMode` and `SequenceFlag`:

- `PARALLEL` (default) with `NO_SEQUENCE`: at once.
- `BUFFERED` / `ABORTING` with `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE`: at its place in the
  sequence – exactly between two motions, e.g. off before the press-in motion and on again after
  it. Other combinations are refused with an error.

The figure shows this use: the detection is switched off in the sequence before the press-in motion
and on again after it, so the intended contact does not stop the robot.

{{figure fbb_collision_press_in}}

`ParCmd.ProcessingMode` and `ParCmd.SequenceFlag` are only checked for valid values; what counts are
the block inputs of the same name.

**Pitfalls:** not possible together with an active force control, force limit, hard-stop search,
soft switch or free drive. Too high a sensitivity leads to false stops at fast accelerations or with
a wrong load – set the tool and load data correctly first. The current state is also in
`AxesGroup.State.ConfigurationData.CollisionDetectionEnabled`.

<!-- parameters -->

## Examples

<!-- st Coll -->
Coll.ProcessingMode := ProcessingMode.BUFFERED;           // switch between two motions
Coll.SequenceFlag := SequenceFlag.PRIMARY_SEQUENCE;
Coll.ParCmd.ActivateMonitoring := TRUE;
Coll.ParCmd.Sensitivity := 100.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_CollisionDetectionFB

coll = MC_CollisionDetectionFB()
coll.ParCmd.ActivateMonitoring = True
coll.ParCmd.Sensitivity = 100.0
client.execute(coll)                     # PARALLEL: at once
```

### C++

```cpp
MC_CollisionDetectionFB coll;
coll.ParCmd.ActivateMonitoring = true;
coll.ParCmd.Sensitivity = 100.0F;
client.execute(coll);                    // PARALLEL: at once
```

## See also

{{fb MC_ForceLimitFB}} · {{fb MC_GroupResetFB}} · [Diagnostics](Concepts-Diagnostics) · [User data](Concepts-UserData)
