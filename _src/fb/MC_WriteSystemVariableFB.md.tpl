## How it works

Writes up to 8 **system parameters** of the robot controller with one command – settings of the
controller itself, not of a motion (for example a configuration value of the robot or of its
interface). Which parameters exist, and what they mean, comes from a parameter list:

- `RCParameter` FALSE (default): the standardized parameter list of the interface.
- `RCParameter` TRUE: the manufacturer's own list – see the robot documentation.

**Each entry `i`** (0 … 7) consists of `ParameterID[i]` (1 … 65535; 0 = entry not used),
`SubParameterID[i]` (0 for parameters without sub parameters), **`DataType[i]`** and the value as 4
raw bytes in `Data_i` (`Data_0` … `Data_7`). The block does not convert values: put the bytes of the
value into `Data_i` yourself, in the byte order and length that `DataType[i]` and the robot expect.

- Set `DataType[i]` for every entry you use – the start value `TYPE_BOOL` is rarely right.
- Read the parameter first with {{fb MC_ReadSystemVariableFB}}; it shows the data type and the
  current value in the same layout.
- Some parameters are only writable for a certain user level; log in first with
  {{fb MC_UserLoginFB}}.

How an entry is addressed and how its four bytes are decoded:

{{figure fc_system_variable}}

**Result:** `Done` means the robot accepted the values. Read-only parameters and invalid values are
refused by the robot (`Error`). `RestartRequested` (output of the block and in `OutCmd`) TRUE: the
change only takes effect after a restart of the robot controller ({{fb MC_RestartControllerFB}});
the status word shows it as well (`UserData.RestartRequested`).

**When it is written** (`ProcessingMode`, `SequenceFlag`): `PARALLEL` (default, with
`NO_SEQUENCE`) at once; `BUFFERED` / `ABORTING` with a sequence after the motions before it;
`CONTINUOUS` and the trigger modes as described in
[Sequences](Concepts-Sequences#where-other-commands-go-processingmode) and
[Triggers](Concepts-Triggers).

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

### C++

```cpp
MC_WriteSystemVariableFB wr;
wr.ParCmd.ParameterID[0] = my_parameter;
wr.ParCmd.DataType[0] = DataType::TYPE_UINT;
const UDINT value = 1234;       // byte order: see the vendor documentation
for (int i = 0; i < 4; ++i) wr.ParCmd.Data_0[i] = static_cast<BYTE>(value >> (8 * i));
if (client.execute(wr).OutCmd.RestartRequested) {
    std::printf("restart the robot controller to apply\n");
}
```

## See also

{{fb MC_ReadSystemVariableFB}} · {{fb MC_UserLoginFB}} · {{fb MC_RestartControllerFB}}
