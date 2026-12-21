## How it works

Inserts a **pause** of `ParCmd.WaitTime` [ms] into the sequence: the robot finishes the motions
before it, waits, and then goes on with the next command in the buffer. The PLC does not need to
time the pause itself, and the motions behind it can already be sent – the robot keeps the order.
Typical uses: let a gripper close or a vacuum build up, give a process a dwell time, or wait for a
part to settle before measuring.

{{figure calc_wait_commands}}

A pause that ends on a signal instead of after a time is {{fb MC_WaitForTriggerFB}}. A pause that
should only stop the robot temporarily, with an unknown end, is {{fb MC_GroupInterruptFB}} /
{{fb MC_GroupContinueFB}}.

Behaviour over time (see [Function block behavior](Concepts-FunctionBlockBehavior)):

- `CommandBuffered` while the pause waits in the sequence, `Active` while it runs, `Done` when the
  time is over. `OutCmd.ElapsedTime` [ms] counts up while waiting.
- While the sequence is interrupted ({{fb MC_GroupInterruptFB}}, HoldToRun released)
  `CommandInterrupted` is TRUE and the time stops; it continues with the sequence.
- `AbortingMode` = `BUFFER` (default) appends the pause; `ABORT` replaces everything in the buffer
  with the pause. A stop of the sequence ends it with `CommandAborted`.
- `SequenceFlag`: `PRIMARY_SEQUENCE` (default) or `SECONDARY_SEQUENCE`.

Points to watch:

- A pause between two blended motions breaks the blending: the robot comes to a stand before the
  pause.
- The pause is measured by the robot controller; its resolution is that of the robot controller.

<!-- parameters -->

## Examples

<!-- st Wait -->
Wait.ParCmd.WaitTime := 500;        // ms, e.g. let the gripper close
<!-- /st -->

### Python

```python
from srci.fb import MC_WaitTimeFB

client.start(move_to_pick)     # motion blocks prepared before
wait = MC_WaitTimeFB()
wait.ParCmd.WaitTime = 500
client.start(wait)              # buffered behind the motion
client.start(move_away)
client.wait_done(move_away, timeout=60.0)
```

### C++

```cpp
client.start(move_to_pick);     // motion blocks prepared before
auto& wait = client.create<MC_WaitTimeFB>();
wait.ParCmd.WaitTime = 500;
client.start(wait);             // buffered behind the motion
client.start(move_away);
client.wait_done(move_away, 60.0);
```

## See also

[Sequences](Concepts-Sequences) · {{fb MC_WaitForTriggerFB}} · {{fb MC_GroupInterruptFB}}
