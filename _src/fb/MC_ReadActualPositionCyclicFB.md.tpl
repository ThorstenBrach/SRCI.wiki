## How it works

Delivers the actual robot position **in every cycle**, without sending a command. The robot puts
its position into the optional cyclic part of every telegram; this block copies it to `OutCmd`
while it is enabled. Use it for an HMI display, for monitoring zones on the PLC, or wherever a
command round trip would be too slow. For a single, exact reading in any tool and frame use
{{fb MC_ReadActualPositionFB}}.

{{figure rd_position_update_modes}}

**Configure before connecting.** The robot only sends what was chosen in the configuration of the
{{fb MC_RobotTaskFB}} before the connection is set up: `ParCfg.Rob.OptionalCyclic.UseCartesianPosition`,
`UseJointPosition` and the `…Ext` variants for the external axes E2…E6. An `…Ext` option without its
basic option switches the basic one on automatically. Each enabled data block makes the telegram
longer – configure only what you need.

**What the block delivers.** `ParCmd.ReadCartesianPosition`, `ReadCartesianPositionExt`,
`ReadJointPosition` and `ReadJointPositionExt` choose the values (start values: Cartesian and
joint position TRUE, the external axes FALSE). Asking for data that are not configured ends with `ERR_INVALID_PAR_CMD`.
`OutCmd.Reading…` tell which values are valid. The values are available in two forms:
`CartesianPosition` / `JointPosition` with all axes, and the parts `…Short` (without E2…E6) and
`…Ext` (E2…E6 only).

**Tool and frame.** `ToolNo` / `FrameNo` ask the robot to report the Cartesian position in this
tool and frame (`-1` = whatever the robot uses right now, `0` = flange / world). There is only one
such request per robot, so use one instance per axes group. After `Enable` or a change of
`ParCmd` the block is `Busy` until the robot reports the requested tool and frame; then
`Enabled` is TRUE and the values follow every cycle. `OutCmd.CoordinateSystem` shows the tool and
frame of the delivered position, `OutCmd.CurrentCoordinateSystem` those of the running motion.

**Disabling.** With `Enable` FALSE the outputs are cleared, but the robot keeps sending the data
until the RobotTask is initialized again. The block reports this once with the warning
`WARN_CYCLIC_DATA_DISABLED_STILL_ACTIVE` (16#7303) at the falling edge of `Enable`.

<!-- parameters -->

## Examples

<!-- st PosCyclic -->
PosCyclic.ParCmd.ReadCartesianPosition := TRUE;
PosCyclic.ParCmd.ToolNo                := -1;
PosCyclic.ParCmd.FrameNo               := -1;
<!-- done -->
Tcp := PosCyclic.OutCmd.CartesianPosition;   // new value in every cycle
<!-- /st -->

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
client.disable(pos)
```

### C++

```cpp
client.program().ParCfg.Rob.OptionalCyclic.UseCartesianPosition = true;  // before connecting
client.wait_initialized();

auto& pos = client.create<MC_ReadActualPositionCyclicFB>();
pos.ParCmd.ReadCartesianPosition = true;
pos.ParCmd.ToolNo = pos.ParCmd.FrameNo = -1;
client.enable(pos);
client.call([&] { std::printf("X = %.1f\n", pos.OutCmd.CartesianPosition.X); });  // new in every cycle
client.disable(pos);
```

## See also

{{fb MC_ReadActualPositionFB}} · {{fb MC_RobotTaskFB}} · [Architecture: the telegram](Concepts-Architecture#the-telegram) · [RobotTask and initialization](Concepts-RobotTask#configuration-parcfg)
