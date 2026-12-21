## How it works

Reads the current state of **digital outputs of the robot controller**, byte by byte: up to 5
bytes (40 outputs) with one command. `ParCmd.Index[i]` selects a byte (1 = outputs 1 … 8, as
numbered by the robot), `OutCmd.Values[i]` returns its 8 outputs as a `BYTE` (bit 0 = first output
of the byte). Leave unused entries at 0.

**When to use it.** Check what the robot program, a trigger action or a buffered
{{fb MC_WriteDigitalOutputsFB}} has switched, e.g. whether the gripper valve is really on, or show
the outputs on an HMI. To read the inputs use {{fb MC_ReadDigitalInputsFB}}.

The figure also shows the numbering: `Index[i]` = 1 is the byte of the outputs 1 … 8, bit 0 of
`Values[i]` is output 1.

{{figure fc_robot_io}}

**ProcessingMode** (see [Sequences](Concepts-Sequences#where-other-commands-go-processingmode)):

- `PARALLEL` (default, `SequenceFlag` `NO_SEQUENCE`): at once, also during a motion.
- `BUFFERED` (`SequenceFlag` `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE`): after the commands before
  it in the sequence – the state after a buffered write. `CommandBuffered` is TRUE while it waits.
- `CONTINUOUS`: a new answer whenever an output changes; `Valid` stays TRUE until `ProcessingMode`
  `DEACTIVATE` and a new rising edge of `Execute` end it.
- Trigger modes with `ListenerID` > 0: read when the trigger fires (see [Triggers](Concepts-Triggers)).

Which outputs exist depends on the robot and its I/O configuration – check the robot
documentation.

<!-- parameters -->

## Examples

<!-- st Dout -->
Dout.ParCmd.Index[0] := 1;
<!-- done -->
GripperClosed := Dout.OutCmd.Values[0].0;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadDigitalOutputsFB

block = MC_ReadDigitalOutputsFB()
block.ParCmd.Index[0] = 1
block.ParCmd.Index[1] = 2
values = client.execute(block).OutCmd.Values
print(f"byte 1: {values[0]:08b}")
```

### C++

```cpp
MC_ReadDigitalOutputsFB block;
block.ParCmd.Index[0] = 1;
block.ParCmd.Index[1] = 2;
const auto& values = client.execute(block).OutCmd.Values;
std::printf("byte 1: %02X\n", values[0]);
```

## See also

{{fb MC_WriteDigitalOutputsFB}} · {{fb MC_ReadDigitalInputsFB}} · {{fb MC_ReadAnalogOutputFB}}
