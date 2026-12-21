## How it works

Switches the robot controller between the **external operation modes** `AUTO_EXT`, `T1_EXT` and
`T2_EXT` (see [Operation modes](Concepts-OperationModes)). The operation mode decides how the robot
may move: at full speed in the production mode, or with reduced speed and enabling switch in the
manual modes for setting up and testing.

**When to use it:** when the PLC (or an HMI connected to it) chooses the mode, for example a
selector switch "automatic / set-up" on the machine panel. Where the mode is chosen on the robot
itself, you only read it from the status word (`UserData.OperationMode`) and do not need this block.

{{figure fa_operation_modes}}

The block can only switch between the three external modes on the right; the local modes on the
left are chosen on the robot.

**What to know:**

- Set `ParCmd.OperationMode`. Only the three external modes are accepted; the start value and the
  local modes (`T1_LOCAL`, `T2_LOCAL`, `AUTO`) are refused by the block. Local modes can only be
  chosen on the robot.
- It works only if the robot is set to external operation (for example with its key switch). A key
  switch on the robot always has priority.
- Changing the mode switches the drives off and interrupts the running motion. Enable the robot
  again with {{fb MC_EnableRobotFB}} and, in the manual modes, release the motions with `HoldToRun`.
- Some robots change between `AUTO_EXT` and `T2_EXT` only via `T1_EXT`; switch in two steps if the
  direct change is refused.
- Not every robot offers the manual external modes or this command (Optional profile); check the
  vendor pages.
- `Done` means the robot accepted the request. The current mode is shown in the status word.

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

### C++

```cpp
MC_SetOperationModeFB mode;
mode.ParCmd.OperationMode = OperationMode::AUTO_EXT;
client.execute(mode);
```

## See also

[Operation modes](Concepts-OperationModes) · {{fb MC_EnableRobotFB}} · [States](Concepts-States)
