## How it works

Delivers the robot position **in every cycle**, without sending a command. The robot puts its
position into the cyclic part of every telegram; this block makes it available in `OutCmd`.

- The robot only sends the position if it was configured **before the connection is set up**:
  `ParCfg.Rob.OptionalCyclic.UseCartesianPosition` / `UseJointPosition` (and the `…Ext` variants
  for external axes) of the {{fb MC_RobotTaskFB}}. Asking for data that is not configured ends with
  an error.
- `ParCmd.ReadCartesianPosition` / `ReadJointPosition` choose what the block delivers (both FALSE
  by default – set at least one).
- `ToolNo` / `FrameNo` choose tool and frame of the Cartesian position; `-1` = whatever the robot
  uses right now. The values are only updated while the robot reports the requested tool and
  frame; `OutCmd.CoordinateSystem` shows which ones the position refers to,
  `OutCmd.CurrentCoordinateSystem` which ones the running motion uses.
- `OutCmd.Reading…` tell which values are valid.

Each enabled data block makes the telegram longer. Configure only what you need.

For a single, exact reading with any tool and frame use {{fb MC_ReadActualPositionFB}}.

<!-- parameters -->

## Examples

### Structured Text

```iecst
// before the RobotTask is enabled:
RobotTask.ParCfg.Rob.OptionalCyclic.UseCartesianPosition := TRUE;

PosCyclic.ParCmd.ReadCartesianPosition := TRUE;
PosCyclic.ParCmd.ToolNo  := -1;
PosCyclic.ParCmd.FrameNo := -1;
PosCyclic(Enable := RobotTask.Initialized, AxesGroup := AxesGroup);
Tcp := PosCyclic.OutCmd.CartesianPosition;
```

### Python

```python
from srci.fb import MC_ReadActualPositionCyclicFB

client.program.ParCfg.Rob.OptionalCyclic.UseCartesianPosition = True   # before connecting
client.wait_initialized()

pos = MC_ReadActualPositionCyclicFB()
pos.ParCmd.ReadCartesianPosition = True
pos.ParCmd.ToolNo = pos.ParCmd.FrameNo = -1
client.enable(pos)
print(pos.OutCmd.CartesianPosition.X)          # updated in every cycle from now on
```

## See also

{{fb MC_ReadActualPositionFB}} · [Architecture: the telegram](Concepts-Architecture#the-telegram)
