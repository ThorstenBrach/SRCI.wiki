## How it works

While `Enable` is TRUE, the robot **controls a force and torque at the TCP**: it corrects the
position of the running motion – or of the standing robot – so that the measured force reaches the
value you set. Typical tasks are pressing with a defined force, grinding and polishing along a
surface, inserting a part with compliance, or finding a contact softly. A force/torque sensor is
needed.

{{figure calc_force_limit_control}}

The difference to {{fb MC_ForceLimitFB}}: a force limit only caps the force of a position-controlled
motion; force control actively **holds** a force. To read the force without controlling it use
{{fb MC_ReadActualForceFB}}.

Main parameters:

- `TargetValue[0..5]` [N] / [Nm]: the force in X, Y, Z and the torque around X, Y, Z, in the tool
  (`ReferenceType` = `TOOL`, with `ToolNo`) or in a frame (`FRAME`, with `FrameNo`).
- `CompliantAxes`: bit 0 … 5 = X, Y, Z, Rx, Ry, Rz – the directions in which the robot may give way.
  Every direction with a force must be set here (e.g. `2#0000_0100` for Z).
- Limits: `MaxVelocity` [%] of the compliant motion (0 = limit of the robot controller),
  `MaxDeviation[0..5]` [mm] / [°] how far the robot may move away from the path (0 = no limit),
  `TargetWindow` – the tolerance for "force reached".
- Sensor: `ConnectionMode` `RC_SENSOR_ALGORITHM` (sensor and control in the robot controller,
  default), `PLC_SENSOR_RC_ALGORITHM` (the PLC sends the measured values in `SensorValue`, which needs
  the optional cyclic force data) or `PLC_SENSOR_ALGORITHM` (the control itself runs in the PLC).
  `SensorFrame` and `FixedSensor` describe where the sensor is; `CalibrationData` is the number of
  the load data used for the gravity compensation of the sensor.
- On a fault: `ErrorReaction` – `ABORT_AND_MOVE` (default: abort the motion, clear the buffered
  motions and move by `ErrorVector` in `ErrorReferenceType` / `ErrorToolNo` / `ErrorFrameNo`),
  `ABORT` (the same without the move), or `NO_REACTION`.

Behaviour: an Enable block (see [Function block behavior](Concepts-FunctionBlockBehavior)).
`Enabled` follows `OutCmd.ForceStatus.ForceControlEnabled`; `Valid` is TRUE while the status is
current. Changed parameters are sent while enabled – e.g. to ramp the force – and confirmed with
`ParameterAccepted`. `OutCmd.ForceStatus` shows `ApplyingForce`, `SpecifiedForceTorqueReached` and
`MaxDeviationReached`.

Points to watch:

- The motions that the force control may correct need `Manipulation` = TRUE.
- With the default `ErrorReaction` and an `ErrorVector` of zeros the robot aborts but does not
  move away – set a retreat vector if the tool must leave the part.
- Not possible together with an active force control, force limit, hard-stop search, soft switch,
  collision detection or free drive.
- Which sensor modes a robot supports differs – see the vendor pages.

<!-- parameters -->

## Examples

<!-- st Force -->
Force.ParCmd.TargetValue[2] := 20.0;         // 20 N in Z of the tool
Force.ParCmd.CompliantAxes := 2#0000_0100;
<!-- done -->
Reached := Force.OutCmd.ForceStatus.SpecifiedForceTorqueReached;
<!-- /st -->

### Python

```python
from srci.fb import MC_ForceControlFB

force = MC_ForceControlFB()
force.ParCmd.TargetValue[2] = 20.0            # 20 N along Z of the tool
force.ParCmd.CompliantAxes = 0b000100
client.enable(force)
# ... motion with Manipulation = True ...
client.disable(force)
```

### C++

```cpp
auto& force = client.create<MC_ForceControlFB>();
force.ParCmd.TargetValue[2] = 20.0F;          // 20 N along Z of the tool
force.ParCmd.CompliantAxes = 0b000100;
client.enable(force);
// ... motion with Manipulation = true ...
client.disable(force);
```

## See also

{{fb MC_ForceLimitFB}} · {{fb MC_ReadActualForceFB}}
