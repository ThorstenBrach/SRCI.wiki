## How it works

ReturnToPrimary **brings the robot back to the path** of the interrupted primary sequence after it
was moved away in the secondary sequence, e.g. with {{fb MC_GroupJogFB}}. When it has arrived, the
robot is "in primary position" again (`InPrimaryPos` in the status word) and
{{fb MC_GroupContinueFB}} can resume the sequence. Without this step GroupContinue is refused.

**Typical use:** a part sits badly, the operator interrupts with {{fb MC_GroupInterruptFB}}, jogs
the gripper free and corrects the part, then the PLC returns the robot with ReturnToPrimary and
continues. See [Sequences](Concepts-Sequences#step-by-step-pause-jog-return-continue).

{{figure bm_return_modes}}

**Where to?** `ReturnMode` chooses the target: *INTERRUPT_POSITION* (default) – the point where the
sequence was interrupted, the interrupted motion then continues from there; *END_POSITION* – the
end point of the interrupted motion.

**Important parameters:**

- `TrajectoryMode` must be set: *LINEAR_MOVEMENT* (straight line back) or *PTP_MOVEMENT* (joint
  motion). The start value *INVALID* is refused by the block with an error. A robot controller has
  to support at least one of the two.
- `ToolNo` / `FrameNo` must be the ones of the interrupted motion. `OutCmd.PrimaryPosToolNo` /
  `PrimaryPosFrameNo` tell which ones the robot controller expects.
- `DistanceLimit` [mm]: with a value > 0 the robot controller refuses to return if the robot is
  farther away from the target – a protection against unexpected long moves after jogging. 0
  (start value) means no limit; set a limit that fits your cell.
- If tool, frame or load data were changed in the meantime, the robot refuses to return.
  `AllowDifferences` switches this check off. Use it only if you know that the path is still
  correct: with different data the robot can arrive at a different place.
- Speed: rates in %, negative (default) = default of the robot, or `MoveTime`.

**Behavior over time:** ReturnToPrimary is an **Enable** block. The robot moves only while
`Enable` is TRUE (hold-to-run from an HMI button is possible). Reset `Enable` to stop: the robot
stops and the block shows `CommandAborted` for one cycle, then all outputs are FALSE; set `Enable`
again to go on. Parameter changes take effect at the next rising edge of `Enable`. `Done` is set
when the robot has arrived; `OutCmd.Progress` and `OutCmd.RemainingDistance` show the way left.

<!-- parameters -->

## Examples

<!-- st Return -->
Return.ParCmd.ReturnMode     := ReturnMode.INTERRUPT_POSITION;
Return.ParCmd.TrajectoryMode := TrajectoryMode.LINEAR_MOVEMENT;
Return.ParCmd.DistanceLimit  := 200.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_GroupContinueFB, MC_ReturnToPrimaryFB
from srci.types import TrajectoryMode

ret = MC_ReturnToPrimaryFB()
ret.ParCmd.TrajectoryMode = TrajectoryMode.LINEAR_MOVEMENT
ret.ParCmd.DistanceLimit = 200.0
client.enable(ret)
client.run_until(lambda: ret.Done, timeout=30.0)
client.disable(ret)

client.execute(MC_GroupContinueFB())
```

### C++

```cpp
auto& ret = client.create<MC_ReturnToPrimaryFB>();
ret.ParCmd.TrajectoryMode = TrajectoryMode::LINEAR_MOVEMENT;
ret.ParCmd.DistanceLimit = 200.0F;
client.enable(ret);
client.run_until([&] { return ret.Done; }, 30.0);
client.disable(ret);

client.execute<MC_GroupContinueFB>();
```

## See also

{{fb MC_GroupJogFB}} · {{fb MC_GroupInterruptFB}} · {{fb MC_GroupContinueFB}} · [Sequences](Concepts-Sequences)
