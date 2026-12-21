## How it works

While `Enable` is TRUE, the robot **limits the force and torque** it applies at the TCP during its
motions. The motions stay position controlled, but when the tool meets an obstacle the force does not
rise above `ForceLimit` – useful to protect parts and tools when pressing, joining or placing with
contact, or to approach a surface without a hard collision.

{{figure calc_force_limit_control}}

At the limit the robot keeps pressing towards its target with the limit force and goes on when the
obstacle gives way – the limit itself causes no error and no abort (details depend on the robot
controller). If the robot must **stop or react** when the limit is reached, combine it with a
trigger: watch the force with {{fb MC_SetTriggerLimitFB}} (`FORCE`) and let
{{fb MC_ReactAtTriggerFB}} stop the robot. To *hold* a force instead of limiting it use
{{fb MC_ForceControlFB}}.

Main parameters:

- `ForceLimit[0..5]` [N] / [Nm]: limit for the force in X, Y, Z and the torque around X, Y, Z;
  **0 = this direction is not limited**. The directions refer to the tool (`ReferenceType` `TOOL`,
  `ToolNo`) or to a frame (`FRAME`, `FrameNo`).
- Sensor: `ConnectionMode` `RC_CONNECTED` (sensor on the robot controller, default) or
  `PLC_CONNECTED` (the PLC sends the measured values in `SensorValue`). `SensorFrame`, `FixedSensor`
  and `CalibrationData` describe the sensor as for {{fb MC_ForceControlFB}}.
- `EmitterID` ≠ 0 connects the block to the trigger system: actions with this `ListenerID` are
  started (> 0) or stopped (< 0). Check in the robot documentation at which moment your robot fires
  it. `OutCmd.FollowID` identifies the block as trigger source.

Behaviour: an Enable block (see [Function block behavior](Concepts-FunctionBlockBehavior)).
`Enabled` follows `OutCmd.ForceStatus.ForceLimitEnabled`; `Valid` is TRUE while the status is
current. Changed limits are sent while enabled and confirmed with `ParameterAccepted`.
`OutCmd.ForceStatus.SpecifiedForceLimitReached` is TRUE while the force is at the limit.

Points to watch:

- A motion that is held at an obstacle may not reach its target and then does not end with `Done` –
  watch `SpecifiedForceLimitReached` in the PLC and decide what to do (e.g. stop with
  {{fb MC_GroupStopFB}}).
- Not possible together with an active force control, force limit, hard-stop search, soft switch,
  collision detection or free drive.
- Not every robot can limit forces, and the accuracy depends on the sensor – see the vendor pages.

<!-- parameters -->

## Examples

<!-- st Limit -->
Limit.ParCmd.ForceLimit[2] := 50.0;          // max. 50 N in Z
<!-- done -->
AtLimit := Limit.OutCmd.ForceStatus.SpecifiedForceLimitReached;
<!-- /st -->

### Python

```python
from srci.fb import MC_ForceLimitFB

lim = MC_ForceLimitFB()
lim.ParCmd.ForceLimit[2] = 50.0
client.enable(lim)
# ... motions ...
at_limit = lim.OutCmd.ForceStatus.SpecifiedForceLimitReached
client.disable(lim)
```

### C++

```cpp
auto& lim = client.create<MC_ForceLimitFB>();
lim.ParCmd.ForceLimit[2] = 50.0F;
client.enable(lim);
// ... motions ...
bool at_limit = false;
client.call([&] { at_limit = lim.OutCmd.ForceStatus.SpecifiedForceLimitReached; });
client.disable(lim);
```

## See also

{{fb MC_ForceControlFB}} · {{fb MC_SetTriggerLimitFB}} · {{fb MC_ReactAtTriggerFB}}
