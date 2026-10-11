## How it works

Reads one **analog input** of the robot controller: `ParCmd.Index` (1 … 32, must be set) selects it,
`OutCmd.Value` returns the scaled value with its `Unit` (`VOLT` or `AMPERE`).

- `ProcessingMode` `CONTINUOUS`: new values whenever the input changes, until `DEACTIVATE`. Also
  usable as trigger action.

<!-- parameters -->

## Examples

<!-- st Ain -->
Ain.ParCmd.Index := 1;
<!-- done -->
Pressure := Ain.OutCmd.Value;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadAnalogInputFB

ain = MC_ReadAnalogInputFB()
ain.ParCmd.Index = 1
out = client.execute(ain).OutCmd
print(out.Value, out.Unit.name)
```

## See also

{{fb MC_WriteAnalogOutputFB}} · {{fb MC_SetTriggerRegisterFB}}
