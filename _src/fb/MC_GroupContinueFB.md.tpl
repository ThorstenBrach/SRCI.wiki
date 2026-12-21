## How it works

GroupContinue **resumes an interrupted sequence**. The robot completes the motion that was
interrupted from the point where it stopped, then the buffered motions follow in their order.
Nothing has to be sent again: the commands were kept on the robot controller during the pause.

**When to use it:** after {{fb MC_GroupInterruptFB}} (operator pause, door opened, part check),
after an error that switched the drives off (sequence {{fb MC_GroupResetFB}} →
{{fb MC_EnableRobotFB}} → GroupContinue), or after the robot interrupted the sequence by itself.
If the motions shall not be completed, use {{fb MC_GroupStopFB}} instead – after a stop no
GroupContinue is needed.

{{figure secondary_sequence}}

**Conditions** – otherwise the robot controller answers with an error:

- The robot must be on its path again (`InPrimaryPos` in the status word). If it was jogged away
  with {{fb MC_GroupJogFB}}, bring it back with {{fb MC_ReturnToPrimaryFB}} first, as the animation
  shows.
- The robot must be enabled and, depending on `SyncReaction`, synchronized. The block checks the
  synchronization once at the start of the command.
- In the manual operation modes (T1/T2 External) GroupContinue is not allowed; there motions are
  released with `HoldToRun` / `ManualStep` of {{fb MC_EnableRobotFB}}.

**Behavior over time:** GroupContinue is not put into the motion buffer; it ends with `Done` when
the robot controller has accepted it. The end of the motions is reported by the motion blocks
themselves: their `CommandInterrupted` goes back to `Active`, later they show `Done`. If nothing is
interrupted, GroupContinue ends with `Done` at once.

<!-- parameters -->

## Examples

<!-- st Continue -->
<!-- /st -->

### Python

```python
from srci.fb import MC_GroupContinueFB

client.execute(MC_GroupContinueFB())
```

### C++

```cpp
client.execute<MC_GroupContinueFB>();
```

## Notes

- After an error: {{fb MC_GroupResetFB}} → {{fb MC_EnableRobotFB}} → GroupContinue.

## See also

{{fb MC_GroupInterruptFB}} · {{fb MC_ReturnToPrimaryFB}} · [Sequences](Concepts-Sequences#step-by-step-pause-jog-return-continue) · [States](Concepts-States)
