## How it works

MC_RobotTaskFB connects the PLC (or the Python or C++ program) with one robot and keeps the connection
alive. It is **not** a command to the robot: in every cycle it reads the telegram from the robot,
distributes the responses to the blocks of the same `AxesGroup`, collects their new commands and
parameter updates, and writes the next telegram. On the way it supervises the LifeSign of the robot
and keeps tools, frames, loads and the other configuration data in step with the robot controller.
Without a running RobotTask no other block can send anything.

**Over time:**

- At the rising edge of `Enable` the block reads `ParCfg` and starts the start-up sequence; `Busy`
  is TRUE. Changes of `ParCfg` take effect only at the next rising edge.
- `Initialized` becomes TRUE when the connection is set up and the robot data are read – from now
  on all other blocks can send commands. The supported functions and the data of the robot are then
  in `AxesGroup.State.RobotData`.
- `Synchronized` becomes TRUE when the selected data are the same on both sides. Blocks that need
  the data in step (for example {{fb MC_EnableRobotFB}} with a synchronization after the start-up)
  are refused before that – wait for it.
- `Enable` FALSE ends the connection; all open commands are dropped.
- If the robot's LifeSign stops for longer than `ParCfg.Com.LifeSignTimeOut`, the block reports
  `ERR_LIFESIGN_TIMEOUT_0x80A5` (`16#80A5`) and resets `Initialized` and `Synchronized`. Other
  connection errors: `16#80A8` (telegram sequence timeout), `16#80A7` (interface reset by the robot),
  `16#80A2` (initialization lost) and the robot's own codes `16#A1` … `16#AD`
  (see [RobotTask](Concepts-RobotTask#when-the-connection-is-lost)).

**The in-out parameters:**

- `RobotInData` / `RobotOutData` are the I/O areas of the robot on the fieldbus. Their size must fit
  `ParCfg.Com.TelegramLengthRobToPlc` / `TelegramLengthPlcToRob`.
- `ToolData`, `FrameData`, `LoadData`, `WorkAreas`, `SWLimits`, `DefaultDynamics`,
  `ReferenceDynamics` are the PLC copies of the robot data. Which of them are compared, and in which
  direction, is set in `ParCfg.Plc.Parameter.SynchronizationModes`.
- `UserData` holds the cyclic state of the robot (operation mode, positions, status bits).
- `MessageLog` receives the messages of the robot, `SystemLog` the log of the library.

The complete start-up sequence, the configuration in `ParCfg` and the synchronization are described
in [RobotTask and initialization](Concepts-RobotTask).

{{figure synchronization}}

> [!IMPORTANT]
> Call MC_RobotTaskFB in **every cycle**, in the same task as the command blocks and **after**
> them. Set `ParCfg.Plc.CycleTime` to the cycle time of this task.

**Pitfalls:**

- The default `LifeSignTimeOut` of 50 ms is too short for many robots, especially behind a bridge or
  a slow fieldbus; 300 – 500 ms are common.
- If the robot has more tools, frames or loads than the PLC arrays can hold, the synchronization
  reports an error. Size the arrays with the library parameters `TOOL_MAX`, `FRAME_MAX`, `LOAD_MAX`.

<!-- parameters -->

## Examples

### Structured Text

The complete declaration of the data the RobotTask needs is in
[Getting started: TwinCAT](GettingStarted-TwinCAT#3-declare-the-robot). The in-out parameters
(`UserData` … `AxesGroup`) must all be connected.

```iecst
// configuration, once before Enable
RobotTask.ParCfg.Plc.CycleTime              := T#4MS;      // = cycle time of this task
RobotTask.ParCfg.Com.LifeSignTimeOut        := T#500MS;
RobotTask.ParCfg.Rob.Parameter.MessageLevel := MessageLevel.WARNING;

// ... call all command blocks of this robot first ...

RobotTask(Enable            := TRUE,
          RobotName         := 'Robot1',
          SystemTime        := SysTime,              // current date and time
          RobotInData       := RobotIn,              // linked to the robot module of the fieldbus
          RobotOutData      := RobotOut,
          UserData          := UserData,
          ToolData          := ToolData,
          FrameData         := FrameData,
          LoadData          := LoadData,
          WorkAreas         := WorkAreas,
          SWLimits          := SWLimits,
          DefaultDynamics   := DefaultDynamics,
          ReferenceDynamics := ReferenceDynamics,
          SystemLog         := SystemLog,
          MessageLog        := MessageLog,
          AxesGroup         := AxesGroup);
```

### Python

```python
from srci.api import SrciClient
from srci.transport import TcpTransport

client = SrciClient(TcpTransport("192.168.2.10", 5000, 256, 256))
client.program.ParCfg.Com.LifeSignTimeOut = 500     # [ms], before the first wait
client.wait_initialized(timeout=15.0)              # runs MC_RobotTaskFB cyclically in the background
task = client.program.robot_task                   # the MC_RobotTaskFB instance
print(task.Initialized, task.Synchronized)
```

### C++

```cpp
TcpTransport transport("192.168.2.10", 5000, 256, 256);
SrciClient client(transport);
client.program().ParCfg.Com.LifeSignTimeOut = 500;   // [ms], before the first wait
client.wait_initialized(15.0);                       // runs MC_RobotTaskFB cyclically in the background
client.call([&] {
    const auto& task = client.program().robot_task;  // the MC_RobotTaskFB instance
    std::printf("%d %d\n", task.Initialized, task.Synchronized);
});
```

## Notes

- One RobotTask and one `AxesGroup` per robot.
- `AxesGroupID` selects the robot when several robots share one telegram; leave it at 0 for one
  robot per connection. Valid are 0..15; other values are refused with `16#80AA`.
- A second RobotTask on the same `AxesGroup` or the same telegram buffers is refused
  (`ERR_AXESGROUP_INVALID` / `ERR_PERIPHERY_INVALID`).
- If the connection is lost (e.g. `16#80A5`, `16#80A8`), reset `Enable` and set it again.

## See also

[RobotTask and initialization](Concepts-RobotTask) · [Architecture](Concepts-Architecture) ·
[States](Concepts-States) · {{fb MC_ReadRobotDataFB}} · {{fb MC_ExchangeConfigurationFB}}
