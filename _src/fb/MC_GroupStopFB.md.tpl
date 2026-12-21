## How it works

GroupStop **aborts** everything in the active sequence: the robot brakes on its path, the running
motion and all buffered motions are discarded. They report `CommandAborted` and cannot be
continued.

**When to use it:** to cancel a program that shall not be completed – an abort button, a changed
order, a fault in the process – or to discard a paused sequence. If the motions shall be completed
later, use {{fb MC_GroupInterruptFB}} instead. The falling edge of `Execute` of a motion block does
not stop the robot (see [Function block behavior](Concepts-FunctionBlockBehavior#execute-shorter-than-the-command)).

{{figure interrupt_and_stop}}

**Behavior over time:**

- So that the robot reacts at once, the library raises the FastStop counter in the cyclic part of
  the telegram in the same cycle; the stop command itself follows.
- `Active` is TRUE while the robot brakes, `Done` when it stands still.
- `AbortedSequence` tells which sequence was stopped (primary or secondary). The other sequence is
  not touched.
- GroupStop has priority over {{fb MC_GroupInterruptFB}}: a stop during an interruption discards
  the interrupted motion. No {{fb MC_GroupContinueFB}} is needed afterwards – the next motion can
  be started directly (but see the note on some robot controllers below).
- All motion blocks of the discarded commands show `CommandAborted`; your sequence program should
  treat this as "not done" and go back to a defined step.

GroupStop is not a safety function. For a safe stop use the safety system of the robot cell.

<!-- parameters -->

## Examples

<!-- st GroupStop -->
<!-- /st -->

### Python

```python
from srci.fb import MC_GroupStopFB

client.execute(MC_GroupStopFB())
```

### C++

```cpp
client.execute<MC_GroupStopFB>();
```

## Notes

- Some robot controllers (e.g. JAKA) accept the next motion after GroupStop only after a
  {{fb MC_GroupResetFB}}.

## See also

{{fb MC_GroupInterruptFB}} · {{fb MC_GroupContinueFB}} · [States](Concepts-States)
