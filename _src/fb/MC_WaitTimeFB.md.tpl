## How it works

Inserts a **pause** of `ParCmd.WaitTime` [ms] into the sequence: the robot finishes the motions
before it, waits, and then goes on with the next command in the buffer. The PLC does not need to
time the pause itself, and the motions behind it stay buffered.

- `OutCmd.ElapsedTime` counts up while waiting.
- While the sequence is interrupted ({{fb MC_GroupInterruptFB}}, HoldToRun released) the time stops
  and continues with the sequence.
- With `AbortingMode = ABORT` the pause replaces everything in the buffer.

<!-- parameters -->

## Examples

### Structured Text

```iecst
Wait.ParCmd.WaitTime := 500;        // ms, e.g. let the gripper close
Wait(Execute := Step = 20, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_MoveLinearAbsoluteFB, MC_WaitTimeFB

client.start(move_to_pick)     # motion blocks prepared before
wait = MC_WaitTimeFB()
wait.ParCmd.WaitTime = 500
client.start(wait)              # buffered behind the motion
client.start(move_away)
client.wait_done(move_away, timeout=60.0)
```

## See also

[Sequences](Concepts-Sequences) · {{fb MC_WaitForTriggerFB}}
