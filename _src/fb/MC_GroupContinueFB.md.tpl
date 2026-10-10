## How it works

GroupContinue resumes a sequence that was interrupted – by {{fb MC_GroupInterruptFB}}, by an
error that switched the drives off, or by the robot itself. The interrupted motion goes on from
where it stopped, then the buffered motions follow.

- If nothing is interrupted, GroupContinue ends with `Done` at once.
- The robot must be on its path again (`InPrimaryPos` in the status word). If it was jogged away,
  bring it back with {{fb MC_ReturnToPrimaryFB}} first; otherwise the robot answers with an error.
- The robot must be enabled and, depending on `SyncReaction`, synchronized.
- In the manual operation modes (T1/T2 External) GroupContinue is not allowed; there motions are
  released with `HoldToRun` / `ManualStep` of {{fb MC_EnableRobotFB}}.

<!-- parameters -->

## Examples

### Structured Text

```iecst
GroupContinue(Execute := ContinueButton AND AxesGroup.State.StatusRobotArm.PrimarySequencePaused,
              AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_GroupContinueFB

client.execute(MC_GroupContinueFB())
```

## Notes

- After an error: {{fb MC_GroupResetFB}} → {{fb MC_EnableRobotFB}} → GroupContinue.

## See also

{{fb MC_GroupInterruptFB}} · {{fb MC_ReturnToPrimaryFB}} · [States](Concepts-States)
