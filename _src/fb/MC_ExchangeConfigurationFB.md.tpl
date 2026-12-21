## How it works

Exchanges the configuration between PLC and robot. {{fb MC_RobotTaskFB}} starts it during the
initialization and keeps it enabled; you normally **do not call it yourself** – set the values in
`ParCfg.Rob.Parameter` of the RobotTask instead.

Sent to the robot:

- behavior of the motion buffer: `DelayTime` (wait time before the first motion of an empty buffer
  starts), `WaitForNrOfCmd` (how many motions the robot collects for blending), `WaitAtBlendingZone`,
  `AllowDynamicBlending`, `AllowSecSeqWhileSubprogram`
- `LifeSignTimeOut` [ms] (default 50, below 10 invalid), `LogLevel` of the server log, `SyncDelay`
  [ms], `SyncReaction` and which data are synchronized (`DataEnableSync`)

Received from the robot (in `OutCmd`, copied to `AxesGroup.State.ConfigurationData`):

- size of the command register (`LengthACR`) and the highest tool, frame, load and work area
  numbers the robot offers – blocks check their numbers against them (e.g. `WorkAreaNo`)
- change counters of tools, frames, loads and work areas – the RobotTask uses them to notice
  changes made on the robot side ([synchronization](Concepts-RobotTask))
- state information: working hours (`RAWorkingHours`, `RCWorkingHours`), `BrakeTestRequired`, step
  mode, path accuracy mode, singularity avoidance, collision detection, which dynamics status bits
  the robot supports, number of server log entries

The figure shows where the block runs in the start-up of the RobotTask (step 4-5):

{{figure cc_startup_handshake}}

The RobotTask fills the parameters **once**, in this start-up step, from the copy of `ParCfg` it
takes at the rising edge of its `Enable`. The block then stays enabled, but during operation only
the in-sync flags of the synchronization (`DataInSync`) are updated. A change of
`ParCfg.Rob.Parameter` therefore reaches the robot only after the RobotTask is disabled and enabled
again. A `LifeSignTimeOut` that is too short for the network and the PLC cycle leads to
communication errors – leave a margin of several cycles.

<!-- parameters -->

## Examples

The RobotTask runs this block itself; the result is in the axes group:

```iecst
ToolsOnRobot := AxesGroup.State.ConfigurationData.HighestToolIndex;
AcrEntries   := AxesGroup.State.ConfigurationData.LengthACR;
NeedBrakeTest := AxesGroup.State.ConfigurationData.BrakeTestRequired;
```

### Python

```python
cfg = client.program.axes_group.State.ConfigurationData
print("tools on the robot:", cfg.HighestToolIndex, " ACR entries:", cfg.LengthACR)
```

### C++

```cpp
const auto& cfg = client.program().axes_group.State.ConfigurationData;
std::printf("tools on the robot: %d  ACR entries: %d\n", int(cfg.HighestToolIndex), int(cfg.LengthACR));
```

## See also

{{fb MC_RobotTaskFB}} · [RobotTask and initialization](Concepts-RobotTask)
