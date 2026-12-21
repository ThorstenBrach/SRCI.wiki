## How it works

Reads the actual position of the robot as a command: the Cartesian position of the TCP
(`OutCmd.ActualCartesianPosition`) and the joint positions (`OutCmd.ActualJointPosition`) in one
answer. The robot does not move.

**When to use it.** Take a position once, e.g. to teach a point, to store where the robot stopped,
or to check a position before the next step. For a position in every cycle without a command use
{{fb MC_ReadActualPositionCyclicFB}}; for the speed of the TCP use {{fb MC_ReadActualTCPVelocityFB}}.

{{figure rd_position_update_modes}}

**ProcessingMode** decides when the robot takes the value (see
[Sequences](Concepts-Sequences#where-other-commands-go-processingmode)):

- `PARALLEL` (default, `SequenceFlag` `NO_SEQUENCE`): at once, also during a motion. `Done` and
  `Valid` come with the answer.
- `BUFFERED` (`SequenceFlag` `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE`): in the sequence, after the
  motions before it – the position where the previous motion ended.
- `CONTINUOUS`: the robot sends a new answer whenever the position changes; `Valid` stays TRUE
  and `Done` stays FALSE. A falling edge of `Execute` does **not** end it – the values keep
  updating. To end it, set `ProcessingMode` to `DEACTIVATE` and give a new rising edge of
  `Execute` on the same instance; the block then reports `Done`.
- Trigger modes (`ListenerID` > 0): the position is read when the trigger fires, e.g. at the
  moment a sensor switches; `InvocationCounter` and `OriginID` tell which trigger (see
  [Triggers](Concepts-Triggers)).

**Tool and frame.** `ToolNo` / `FrameNo` choose in which tool and coordinate system the Cartesian
position is given: `-1` = the ones the robot uses right now, `0` = flange / world (default),
`1..254` = stored tools / frames. During a motion "right now" means the tool and frame of the
running motion, at standstill those of the last motion. `ToolNoReturn` / `FrameNoReturn` tell which
ones were used. A number above the highest index of the robot ends with `ERR_TOOLNO_UNAVAILABLE` /
`ERR_FRAMENO_UNAVAILABLE`; the joint position does not depend on them.

<!-- parameters -->

## Examples

<!-- st ReadPos -->
ReadPos.ParCmd.ToolNo  := -1;          // current tool
ReadPos.ParCmd.FrameNo := 0;           // world coordinates
<!-- done -->
Current := ReadPos.OutCmd.ActualCartesianPosition;
<!-- /st -->

Continuous read for an HMI, ended with `DEACTIVATE`:

```iecst
// start
ReadPos.ProcessingMode := ProcessingMode.CONTINUOUS;
ReadPos.Execute        := TRUE;
IF ReadPos.Valid THEN
  HmiPosition := ReadPos.OutCmd.ActualCartesianPosition;   // follows the robot
END_IF

// stop: one cycle Execute := FALSE, then
ReadPos.ProcessingMode := ProcessingMode.DEACTIVATE;
ReadPos.Execute        := TRUE;                          // Done when the robot has ended the read
```

### Python

```python
from srci.fb import MC_ReadActualPositionFB
from srci.types import ProcessingMode

pos = client.execute(MC_ReadActualPositionFB()).OutCmd
tcp = pos.ActualCartesianPosition
print(f"X={tcp.X:.1f} Y={tcp.Y:.1f} Z={tcp.Z:.1f}  J1={pos.ActualJointPosition.J1:.1f}")

# continuous: values follow the robot until DEACTIVATE
rp = MC_ReadActualPositionFB()
client.start(rp, ProcessingMode=ProcessingMode.CONTINUOUS)
client.run_until(lambda: rp.Valid)
print(rp.OutCmd.ActualCartesianPosition.X)
client.execute(rp, ProcessingMode=ProcessingMode.DEACTIVATE)   # new rising edge ends it
```

### C++

```cpp
MC_ReadActualPositionFB pos;
client.execute(pos);
const auto& tcp = pos.OutCmd.ActualCartesianPosition;
std::printf("X=%.1f Y=%.1f Z=%.1f  J1=%.1f\n", tcp.X, tcp.Y, tcp.Z, pos.OutCmd.ActualJointPosition.J1);

// continuous: values follow the robot until DEACTIVATE
auto& rp = client.create<MC_ReadActualPositionFB>();
rp.ProcessingMode = ProcessingMode::CONTINUOUS;
client.start(rp);
client.run_until([&] { return rp.Valid; });
client.call([&] { std::printf("X = %.1f\n", rp.OutCmd.ActualCartesianPosition.X); });
client.call([&] {
    rp.Execute = false;
    rp.ProcessingMode = ProcessingMode::DEACTIVATE;
});
client.run();                                      // one cycle with Execute = false
client.execute(rp);                                // the new rising edge ends it
```

## See also

{{fb MC_ReadActualPositionCyclicFB}} · {{fb MC_ReadActualTCPVelocityFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames) · [Function block behavior](Concepts-FunctionBlockBehavior)
