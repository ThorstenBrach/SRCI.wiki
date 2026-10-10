## How it works

Reads up to 8 **system parameters** of the robot controller at once – from the standardized list of
the specification (e.g. serial number, vendor, firmware, IP address) or, with `RCParameter` = TRUE,
from the vendor's own list.

- `ParameterID[i]` (0 = unused) and `SubParameterID[i]` (0 for parameters without sub-parameters, e.g.
  the 4 bytes of an IP address are sub-parameters).
- Result: `OutCmd.DataType[i]` tells the type (BOOL, BYTE, … REAL, CHAR, 4 CHAR) and `Data_i` holds
  the 4 raw bytes – decode them according to the type.
- `ProcessingMode` `CONTINUOUS` delivers new values when they change, until `DEACTIVATE`.

<!-- parameters -->

## Examples

<!-- st SysVar -->
SysVar.ParCmd.ParameterID[0] := MyParameterID;      // from the list of the specification
SysVar.ParCmd.SubParameterID[0] := 0;
<!-- done -->
RawValue := SysVar.OutCmd.Data_0;    // decode with SysVar.OutCmd.DataType[0]
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadSystemVariableFB

rd = MC_ReadSystemVariableFB()
rd.ParCmd.ParameterID[0] = my_parameter_id    # from the list of the specification
out = client.execute(rd).OutCmd
print(out.DataType[0], bytes(out.Data_0))
```

## See also

{{fb MC_WriteSystemVariableFB}} · {{fb MC_ReadRobotDataFB}}
