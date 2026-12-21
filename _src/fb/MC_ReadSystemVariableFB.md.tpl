## How it works

Reads up to 8 **system parameters** of the robot controller with one command – values that are
not covered by an own block, e.g. serial number, vendor, firmware version or IP address. The
parameters are addressed by number:

- `RCParameter` = FALSE (default): numbers of the standardized parameter list of the
  specification; TRUE: numbers of the vendor's own list (see the robot documentation).
- `ParameterID[i]` – the parameter number; 0 = entry not used.
- `SubParameterID[i]` – the element of a parameter that consists of several values (e.g. the four
  bytes of an IP address are sub-parameters); 0 for parameters without sub-parameters.

**Result.** For every entry `OutCmd.DataType[i]` tells the data type of the value (a code of the
type list of the specification, the values of {{type DataType}}: 1 = BOOL … 11 = REAL, 12 = CHAR,
13 = CHAR_ARRAY) and `Data_0` … `Data_7`
hold its 4 raw bytes. Decode them according to the type, e.g. convert the bytes of a `REAL` or
join the characters of a text.

How an entry is addressed and how its four bytes are decoded:

{{figure fc_system_variable}}

**ProcessingMode** (see [Sequences](Concepts-Sequences#where-other-commands-go-processingmode)):

- `PARALLEL` (default): once, at once.
- `BUFFERED` (with `SequenceFlag` `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE`): after the commands
  before it in the sequence.
- `CONTINUOUS`: a new answer whenever a value changes; `Valid` stays TRUE until `ProcessingMode`
  `DEACTIVATE` and a new rising edge of `Execute` end it.
- Trigger modes with `ListenerID` > 0: read when the trigger fires (see [Triggers](Concepts-Triggers)).

**When to use it.** Service screens and logging of controller data, or vendor-specific settings
that the standard blocks do not cover. For the fixed robot data (manufacturer, serial numbers,
supported functions) {{fb MC_ReadRobotDataFB}} is simpler; to change a parameter use
{{fb MC_WriteSystemVariableFB}}. Which parameters a robot offers differs – check the robot
documentation and the vendor pages.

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

### C++

```cpp
MC_ReadSystemVariableFB rd;
rd.ParCmd.ParameterID[0] = my_parameter_id;    // from the list of the specification
const auto& out = client.execute(rd).OutCmd;
std::printf("type %d, first byte %02X\n", int(out.DataType[0]), out.Data_0[0]);
```

## See also

{{fb MC_WriteSystemVariableFB}} · {{fb MC_ReadRobotDataFB}}
