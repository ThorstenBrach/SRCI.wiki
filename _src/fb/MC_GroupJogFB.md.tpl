## How it works

GroupJog **moves the robot by hand** from the PLC, e.g. with buttons on an HMI or an operator
panel: while `Enable` is TRUE and a direction bit in `ParCmd.Control` is set, the robot moves in
that direction; when the bit is reset, it stops. Use it for setting up, teaching positions or moving
the robot away from a fault. For a programmed motion use the Move blocks instead.

**What a bit moves** depends on `ParCmd.Mode`:

- *JOG_AXES*: each pair of bits turns one joint (`X_J1_…` = joint 1 … `Rz_J6_…` = joint 6,
  `E1_…`…`E6_…` = external axes, only in this mode).
- *JOG_FRAME*: the TCP of tool `ToolNo` moves along or turns around the axes X, Y, Z, Rx, Ry, Rz of
  the frame `FrameNo` (0 = world coordinate system).
- *JOG_TOOL*: the TCP moves along or turns around the axes of the tool `ToolNo` itself – useful to
  move "forward" in the direction the gripper points.

{{figure bm_jog_modes}}

Several bits may be set at once (several axes together). The positive and the negative bit of the
same axis at the same time is an error.

**Continuous or incremental:** with `IncrementalTranslation` [mm] and `IncrementalRotation` [°]
= 0 (default) the robot moves as long as the bit is TRUE. With a value > 0 a rising edge of a bit
moves exactly this distance; `OutCmd.DistanceReached` reports the end of the step. Keep the bit
TRUE until then – resetting it earlier stops the step before the distance is reached.

{{figure bm_jog_incremental}}

**Speed:** `Override` [%] (0 … 100) limits the jog speed – in the manual operation modes relative to
the monitored speed, in Automatic External relative to the reference velocity. It is independent of
{{fb MC_ChangeSpeedOverrideFB}}. Its start value is **5 %** (the field documentation names 10 %);
set it explicitly.

**Behavior over time:** `Enabled` is TRUE while jogging is possible, `OutCmd.MotionActive` while
the robot actually moves. Changes of `ParCmd` (bits, mode, increments) are sent while the block is
enabled; `ParameterAccepted` confirms them. If the robot controller aborts the jog (info
`16#6C14` / `16#6C15`), the block reports `CommandAborted`. An invalid parameter while jogging (e.g.
a `ToolNo` that does not exist) ends with `Error` at once, and the robot stops.

Jogging runs in the **secondary sequence**. A running motion must be paused first – otherwise
GroupJog answers with an error. The typical pattern:

{{fb MC_GroupInterruptFB}} → GroupJog → {{fb MC_ReturnToPrimaryFB}} → {{fb MC_GroupContinueFB}}

<!-- parameters -->

## Examples

<!-- st Jog -->
Jog.ParCmd.Mode     := JogMode.JOG_FRAME;
Jog.ParCmd.Override := 10;
<!-- done -->
Jog.ParCmd.Control.X_J1_Pos := JogXPlusButton;    // moves while the button is pressed
Jog.ParCmd.Control.X_J1_Neg := JogXMinusButton;
<!-- /st -->

### Python

```python
from srci.fb import MC_GroupJogFB
from srci.types import JogMode

jog = MC_GroupJogFB()
jog.ParCmd.Mode = JogMode.JOG_TOOL
jog.ParCmd.IncrementalTranslation = 10.0      # 10 mm per step
client.enable(jog)

client.set(jog.ParCmd.Control, Z_J3_Pos=True)  # one step in +Z of the tool
client.run_until(lambda: jog.OutCmd.DistanceReached, timeout=10.0)
client.set(jog.ParCmd.Control, Z_J3_Pos=False)

client.disable(jog)
```

### C++

```cpp
auto& jog = client.create<MC_GroupJogFB>();
jog.ParCmd.Mode = JogMode::JOG_TOOL;
jog.ParCmd.IncrementalTranslation = 10.0F;                  // 10 mm per step
client.enable(jog);

client.call([&] { jog.ParCmd.Control.Z_J3_Pos = true; });   // one step in +Z of the tool
client.run_until([&] { return jog.OutCmd.DistanceReached; }, 10.0);
client.call([&] { jog.ParCmd.Control.Z_J3_Pos = false; });

client.disable(jog);
```

## Notes

- In T1 the robot limits the TCP speed to 250 mm/s anyway.

## See also

{{fb MC_ReturnToPrimaryFB}} · {{fb MC_GroupInterruptFB}} · [Sequences](Concepts-Sequences#step-by-step-pause-jog-return-continue)
