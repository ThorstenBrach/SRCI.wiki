## How it works

Sets one **analog output** of the robot controller – for example the set value of a dispensing
pump, a proportional valve or a welding power source wired to the robot. `ParCmd.Index` (1 … 32)
selects the output, `ParCmd.Value` is the new value and `ParCmd.Unit` says whether it is meant in
volt (`VOLT`) or ampere (`AMPERE`). The value must lie in the range of the output; the robot refuses
values outside it. To write several outputs, use one block per output. To read an output back, use
{{fb MC_ReadAnalogOutputFB}}.

The robot controller sits between the PLC and the signals: inputs come from the device, outputs go
to it, and the PLC reads both through the robot.

{{figure fc_robot_io}}

**When the output changes** (`ProcessingMode`, `SequenceFlag`):

- `PARALLEL` (default, with `NO_SEQUENCE`): at once, also while the robot moves.
- `BUFFERED` / `ABORTING` with `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE`: in the sequence, after the
  motions before it – e.g. start the pump when the robot has reached the start of the seam.
- `CONTINUOUS`: the output follows `Value`, `Index` and `Unit` while the command runs
  (`ParameterAccepted` confirms each change) until the block is executed with `DEACTIVATE`. Useful
  when the PLC adapts the value during the motion.
- `TRIGGER_ONCE`, `TRIGGER_MULTIPLE`, `TRIGGER_CONTINUOUS` with `ListenerID` > 0: when a trigger fires,
  e.g. the dispensing rate set exactly at a point of the path – see [Triggers](Concepts-Triggers).

The block refuses an `Index` outside 1 … 32, a `Value` that is not a valid number, an unknown
`Unit`, and a `SequenceFlag` or `ListenerID` that does not fit the mode. `HighPriority` puts the
command at the front of its buffer.

<!-- parameters -->

## Examples

<!-- st Aout -->
Aout.ParCmd.Index := 1;
Aout.ParCmd.Value := 4.5;
Aout.ParCmd.Unit := UnitType.VOLT;
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteAnalogOutputFB
from srci.types import UnitType

aout = MC_WriteAnalogOutputFB()
aout.ParCmd.Index, aout.ParCmd.Value, aout.ParCmd.Unit = 1, 4.5, UnitType.VOLT
client.execute(aout)
```

### C++

```cpp
MC_WriteAnalogOutputFB aout;
aout.ParCmd.Index = 1;
aout.ParCmd.Value = 4.5F;
aout.ParCmd.Unit = UnitType::VOLT;
client.execute(aout);
```

## See also

{{fb MC_ReadAnalogOutputFB}} · {{fb MC_ReadAnalogInputFB}} · [Triggers](Concepts-Triggers)
