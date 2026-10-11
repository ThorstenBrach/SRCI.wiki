## How it works

Switches the robot controller between the **external operation modes** `AUTO_EXT`, `T1_EXT` and
`T2_EXT` (see [Operation modes](Concepts-OperationModes)).

- Works only if the robot itself is set to external operation (e.g. key switch). Local modes can only
  be chosen on the robot.
- Between `AUTO_EXT` and `T2_EXT` the robot changes only via `T1_EXT`.
- Leaving automatic mode stops the robot; enable it again afterwards.
- Set `OperationMode` – the start value is not one of the allowed modes.
- The current mode is shown in the status word.

<!-- parameters -->

## Examples

<!-- st OpMode -->
OpMode.ParCmd.OperationMode := OperationMode.T1_EXT;
<!-- /st -->

### Python

```python
from srci.fb import MC_SetOperationModeFB
from srci.types import OperationMode

mode = MC_SetOperationModeFB()
mode.ParCmd.OperationMode = OperationMode.AUTO_EXT
client.execute(mode)
```

## See also

[Operation modes](Concepts-OperationModes) · {{fb MC_EnableRobotFB}}
