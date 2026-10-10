## How it works

GroupStop **aborts** everything in the active sequence: the robot brakes on its path, the running
motion and all buffered motions are discarded. They report `CommandAborted` and cannot be
continued.

- `Active` is TRUE while the robot brakes, `Done` when it stands still.
- `AbortedSequence` tells which sequence was stopped (primary or secondary). The other sequence is
  not touched.
- To make the robot react at once, the library raises the FastStop counter in the cyclic part of
  the telegram in the same cycle; the stop command itself follows in the acyclic part.
- GroupStop has priority over {{fb MC_GroupInterruptFB}}: a stop during an interruption discards
  the interrupted motion. No {{fb MC_GroupContinueFB}} is needed afterwards – the next motion can
  be started directly.

{{figure interrupt_and_stop}}

GroupStop is not a safety function. For a safe stop use the safety system of the robot cell.

<!-- parameters -->

## Examples

### Structured Text

```iecst
GroupStop(Execute := StopButton, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_GroupStopFB

client.execute(MC_GroupStopFB())
```

## Notes

- Some robot controllers (e.g. JAKA) accept the next motion after GroupStop only after a
  {{fb MC_GroupResetFB}}.

## See also

{{fb MC_GroupInterruptFB}} · {{fb MC_GroupContinueFB}} · [States](Concepts-States)
