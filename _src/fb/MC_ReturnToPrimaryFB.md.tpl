## How it works

Brings the robot back to the path of the interrupted primary sequence after it was moved away in
the secondary sequence (e.g. with {{fb MC_GroupJogFB}}). Then {{fb MC_GroupContinueFB}} can resume.

- The robot moves only **while `Enable` is TRUE**. Reset `Enable` to stop: the robot stops and the
  block shows `CommandAborted` for one cycle, then all outputs are FALSE. Set `Enable` again to go
  on.
  Parameter changes take effect at the next rising edge of `Enable`. `Done` is set when the robot
  has arrived.
- `ReturnMode` chooses the target: the point where the sequence was interrupted, or the end point
  of the interrupted motion.
- `TrajectoryMode` must be set: *linear* or *PTP*. The default *INVALID* is rejected.
- `ToolNo` / `FrameNo` must be the ones of the interrupted motion (`OutCmd.PrimaryPosToolNo` /
  `PrimaryPosFrameNo` tell which).
- `DistanceLimit` > 0 [mm] is required: the robot refuses to return if it is farther away – a
  protection against unexpected long moves.
- If tool, frame or load data were changed in the meantime, the robot refuses to return.
  `AllowDifferences` overrides this check. Use it only if you know that the path is still
  correct: with different data the robot can arrive at a different place.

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

## See also

{{fb MC_GroupJogFB}} · {{fb MC_GroupInterruptFB}} · [Sequences](Concepts-Sequences)
