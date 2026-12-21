## How it works

GroupInterrupt **pauses** the active sequence: the robot brakes on its path and waits. Nothing is
deleted – the interrupted motion and all buffered motions are kept on the robot controller, and
{{fb MC_GroupContinueFB}} resumes them exactly where the robot stopped.

**When to use it:** an operator pause button, a light curtain or door request that is handled by
the PLC program (on top of the safety system, not instead of it), a part check in the middle of a
path, or to correct the position by hand: interrupt, jog away and back, continue. If the motions
shall not be completed, use {{fb MC_GroupStopFB}}. To only slow the robot down, use
{{fb MC_ChangeSpeedOverrideFB}}.

{{figure interrupt_and_stop}}

**Behavior over time:**

- So that the robot reacts at once, the library signals the request in the cyclic part of the
  telegram in the same cycle; the command itself follows.
- `Active` is TRUE while the robot brakes, `Done` when it stands.
- The interrupted motion block shows `CommandInterrupted` instead of `Active`; its `Busy` stays
  TRUE.
- Motions started during the interruption are buffered; they run after GroupContinue.
- While the primary sequence is interrupted, the robot can be moved in the secondary sequence:
  jogged with {{fb MC_GroupJogFB}} and brought back to its path with {{fb MC_ReturnToPrimaryFB}}
  before it continues (see [Sequences](Concepts-Sequences#step-by-step-pause-jog-return-continue)
  and the animation on {{fb MC_GroupContinueFB}}).
- {{fb MC_GroupStopFB}} during an interruption discards the paused motions.

GroupInterrupt is not a safety function. For a safe stop use the safety system of the robot cell.

<!-- parameters -->

## Examples

<!-- st Interrupt -->
<!-- /st -->

### Python

```python
from srci.fb import MC_GroupContinueFB, MC_GroupInterruptFB

client.execute(MC_GroupInterruptFB())    # robot pauses on its path
# ... e.g. jog away and back with GroupJog / ReturnToPrimary ...
client.execute(MC_GroupContinueFB())     # the motion is completed
```

### C++

```cpp
client.execute<MC_GroupInterruptFB>();   // robot pauses on its path
// ... e.g. jog away and back with GroupJog / ReturnToPrimary ...
client.execute<MC_GroupContinueFB>();    // the motion is completed
```

## See also

{{fb MC_GroupContinueFB}} · {{fb MC_GroupStopFB}} · [Sequences](Concepts-Sequences) · [States](Concepts-States)
