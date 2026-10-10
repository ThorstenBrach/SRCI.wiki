## How it works

Writes up to 8 **system parameters** of the robot controller (standardized list, or vendor list with
`RCParameter` = TRUE).

- For each entry: `ParameterID[i]`, `SubParameterID[i]`, **`DataType[i]`** (the start value
  `TYPE_BOOL` is rarely right – set it) and the 4 raw bytes in `Data_i`.
- `Done` means the robot accepted the values. `RestartRequested` TRUE: the change only takes effect
  after a restart of the robot controller (the status word shows it as well).
- Read-only parameters and invalid values are refused by the robot.

<!-- parameters -->

## Examples

<!-- st SysWr -->
SysWr.ParCmd.ParameterID[0] := MyParameter;
SysWr.ParCmd.DataType[0] := DataType.TYPE_UINT;
SysWr.ParCmd.Data_0 := NewValueBytes;
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteSystemVariableFB
from srci.types import DataType

wr = MC_WriteSystemVariableFB()
wr.ParCmd.ParameterID[0] = my_parameter
wr.ParCmd.DataType[0] = DataType.TYPE_UINT
wr.ParCmd.Data_0 = list((1234).to_bytes(4, "little"))   # byte order: see the vendor documentation
if client.execute(wr).OutCmd.RestartRequested:
    print("restart the robot controller to apply")
```

## See also

{{fb MC_ReadSystemVariableFB}}
