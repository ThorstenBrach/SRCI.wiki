## How it works

Reads the current value of one **analog output** of the robot controller – the counterpart of
{{fb MC_WriteAnalogOutputFB}}. `ParCmd.Index` (1 … 32, must be set) selects the output,
`OutCmd.Value` returns the value with its `Unit` (`VOLT` or `AMPERE`).

- Useful to check what the robot program or a trigger action has written, or to show the value
  on an HMI.
- With `ListenerID` > 0 the read waits for a trigger and then reports `InvocationCounter` and
  `OriginID` (see [Triggers](Concepts-Triggers)).

<!-- parameters -->

## Examples

<!-- st Aout -->
Aout.ParCmd.Index := 1;
<!-- done -->
ActualSetpoint := Aout.OutCmd.Value;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadAnalogOutputFB

aout = MC_ReadAnalogOutputFB()
aout.ParCmd.Index = 1
out = client.execute(aout).OutCmd
print(out.Value, out.Unit.name)
```

## See also

{{fb MC_WriteAnalogOutputFB}} · {{fb MC_ReadAnalogInputFB}}
