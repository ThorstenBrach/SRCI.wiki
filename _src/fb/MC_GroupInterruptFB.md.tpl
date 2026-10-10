## How it works

GroupInterrupt **pauses** the active sequence: the robot brakes on its path and waits. Nothing is
deleted – the interrupted motion and all buffered motions are kept, and
{{fb MC_GroupContinueFB}} resumes them.

- `Active` is TRUE while the robot brakes, `Done` when it stands.
- The interrupted motion block shows `CommandInterrupted` instead of `Active`; `Busy` stays TRUE.
- Motions started during the interruption are buffered; they run after GroupContinue.
- While the primary sequence is interrupted, the robot can be jogged ({{fb MC_GroupJogFB}}) and
  brought back to its path ({{fb MC_ReturnToPrimaryFB}}) before it continues.
- {{fb MC_GroupStopFB}} during an interruption discards the paused motions.

{{figure interrupt_and_stop}}

<!-- parameters -->

## Examples

### Structured Text

```iecst
GroupInterrupt(Execute := PauseButton,    AxesGroup := AxesGroup);
GroupContinue (Execute := ContinueButton, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_GroupContinueFB, MC_GroupInterruptFB

client.execute(MC_GroupInterruptFB())    # robot pauses on its path
# ... e.g. jog away and back with GroupJog / ReturnToPrimary ...
client.execute(MC_GroupContinueFB())     # the motion is completed
```

## See also

{{fb MC_GroupContinueFB}} · {{fb MC_GroupStopFB}} · [Sequences](Concepts-Sequences) · [States](Concepts-States)
