## How it works

Writes one **analog output** of the robot controller: `Index` (1 … 32), `Value` and `Unit` (`VOLT`
or `AMPERE`).

- `ProcessingMode` `CONTINUOUS`: the output follows `Value`, `Index` and `Unit` while the block runs
  (`ParameterAccepted` confirms each change), until `DEACTIVATE`. Also usable as trigger action, e.g. a
  dispensing rate set at a point of the path.
- `HighPriority` puts the command at the front of its buffer (not for buffered/aborting).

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

## See also

{{fb MC_ReadAnalogInputFB}} · [Triggers](Concepts-Triggers)
