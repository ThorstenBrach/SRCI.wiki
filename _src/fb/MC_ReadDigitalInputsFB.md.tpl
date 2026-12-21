## How it works

Reads **digital inputs of the robot controller**, byte by byte: up to 5 bytes (40 inputs) with one
command. `ParCmd.Index[i]` selects a byte (1 = inputs 1 … 8, 2 = inputs 9 … 16, … as numbered by
the robot), `OutCmd.Values[i]` returns its 8 inputs as a `BYTE` (bit 0 = first input of the byte).
Leave unused entries at 0. Which inputs exist depends on the robot and its I/O configuration –
check the robot documentation.

**When to use it.** For sensors wired to the robot, e.g. a part-present switch in the gripper.
Signals wired to the PLC are read by the PLC directly. To read back the robot outputs use
{{fb MC_ReadDigitalOutputsFB}}; to set them {{fb MC_WriteDigitalOutputsFB}}.

**ProcessingMode** decides when the robot reads the inputs:

- `PARALLEL` (default, `SequenceFlag` `NO_SEQUENCE`): at once, also while the robot moves.
- `BUFFERED` (`SequenceFlag` `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE`): in the sequence, after the
  motions before it – e.g. check the gripper sensor exactly when the robot has reached the pick
  position. `CommandBuffered` is TRUE while the command waits.
- `CONTINUOUS`: a new answer whenever an input changes; `Valid` stays TRUE. End it with
  `ProcessingMode` `DEACTIVATE` and a new rising edge of `Execute`.
- Trigger modes with `ListenerID` > 0: read when the trigger fires (see
  [Triggers](Concepts-Triggers)).

{{figure rd_read_during_motion}}

A wrong combination of `ProcessingMode` and `SequenceFlag` ends with
`ERR_SEQFLAG_INVALID_IN_PROC_MODE`; a `ListenerID` without a trigger mode with
`ERR_LISTENERID_NOT_ALLOWED`.

<!-- parameters -->

## Examples

<!-- st Din -->
Din.ParCmd.Index[0] := 1;                          // byte 1
Din.ParCmd.Index[1] := 2;                          // byte 2
<!-- done -->
PartPresent := Din.OutCmd.Values[0].0;             // input 1 of byte 1
<!-- /st -->

Check the sensor after the robot has reached the pick position (buffered behind the motion):

```iecst
Din.ProcessingMode := ProcessingMode.BUFFERED;
Din.SequenceFlag   := SequenceFlag.PRIMARY_SEQUENCE;
Din.ParCmd.Index[0] := 1;
Din.Execute := TRUE;     // in the step after MoveToPick.Execute := TRUE
// Din.Done comes when the robot has finished MoveToPick and read the input
```

### Python

```python
from srci.fb import MC_ReadDigitalInputsFB

block = MC_ReadDigitalInputsFB()
block.ParCmd.Index[0] = 1
block.ParCmd.Index[1] = 2
values = client.execute(block).OutCmd.Values
print(f"byte 1: {values[0]:08b}, byte 2: {values[1]:08b}")
```

### C++

```cpp
MC_ReadDigitalInputsFB block;
block.ParCmd.Index[0] = 1;
block.ParCmd.Index[1] = 2;
const auto& values = client.execute(block).OutCmd.Values;
std::printf("byte 1: %02X, byte 2: %02X\n", values[0], values[1]);
```

## See also

{{fb MC_ReadDigitalOutputsFB}} · {{fb MC_WriteDigitalOutputsFB}} · {{fb MC_SetTriggerRegisterFB}} · [Sequences](Concepts-Sequences#where-other-commands-go-processingmode)
