## How it works

Exchanges the configuration between PLC and robot. {{fb MC_RobotTaskFB}} starts it during the
initialization and keeps it enabled; you normally **do not call it yourself** – set the values in
`ParCfg.Rob.Parameter` of the RobotTask instead.

Sent to the robot:

- behavior of the motion buffer: `DelayTime`, `WaitForNrOfCmd`, `WaitAtBlendingZone`,
  `AllowDynamicBlending`, `AllowSecSeqWhileSubprogram`
- `LifeSignTimeOut`, logging level, `SyncDelay`, `SyncReaction` and which data are synchronized

Received from the robot (in `OutCmd`, copied to `AxesGroup.State.ConfigurationData`):

- size of the command register (`LengthACR`) and the highest tool, frame, load and work area
  numbers the robot offers
- change counters of tools, frames, loads and work areas – the RobotTask uses them to notice
  changes made on the robot side
- state information: working hours, brake test required, step mode, path accuracy mode,
  singularity avoidance, collision detection

Because the block stays enabled, a change of the parameters during operation is sent again;
`ParameterAccepted` confirms it.

<!-- parameters -->

## Examples

The RobotTask runs this block itself; the result is in the axes group:

```iecst
ToolsOnRobot := AxesGroup.State.ConfigurationData.HighestToolIndex;
AcrEntries   := AxesGroup.State.ConfigurationData.LengthACR;
```

### Python

```python
cfg = client.program.axes_group.State.ConfigurationData
print("tools on the robot:", cfg.HighestToolIndex, " ACR entries:", cfg.LengthACR)
```

## See also

{{fb MC_RobotTaskFB}} · [RobotTask and initialization](Concepts-RobotTask)
