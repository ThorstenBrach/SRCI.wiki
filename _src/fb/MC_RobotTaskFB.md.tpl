## How it works

MC_RobotTaskFB connects the PLC (or the Python program) with one robot and keeps the connection
alive. It is **not** a command to the robot: it builds and reads the telegrams in every cycle,
sends the commands of all other blocks of the same `AxesGroup`, distributes the responses and
keeps tools, frames, loads and other data in step with the robot controller.

- `Enable` TRUE starts the connection. `Initialized` becomes TRUE when the connection is set up
  and the robot data are read – from then on all other blocks can send commands.
- `Synchronized` becomes TRUE when the selected data are the same on both sides.
- `Enable` FALSE ends the connection; all open commands are dropped.
- `RobotInData` / `RobotOutData` are the I/O areas of the robot on the fieldbus.
- `ToolData`, `FrameData`, `LoadData`, `WorkAreas`, `SWLimits`, `DefaultDynamics`,
  `ReferenceDynamics` are the data that are synchronized (see `ParCfg.Plc.Parameter.SynchronizationModes`).
- `MessageLog` and `SystemLog` receive the messages of the robot and the log of the library.

The complete start-up sequence, the configuration in `ParCfg` and the synchronization are
described in [RobotTask and initialization](Concepts-RobotTask).

> [!IMPORTANT]
> Call MC_RobotTaskFB in **every cycle**, in the same task as the command blocks and **after**
> them. Set `ParCfg.Plc.CycleTime` to the cycle time of this task.

<!-- parameters -->

## Examples

### Structured Text

```iecst
VAR_GLOBAL
  AxesGroup : AxesGroup;
  RobotIn   AT %I* : ARRAY[0..255] OF BYTE;   // linked to the robot module of the fieldbus
  RobotOut  AT %Q* : ARRAY[0..255] OF BYTE;
END_VAR

VAR
  RobotTask : MC_RobotTaskFB;
  ParCfg    : RobotTaskParCfg;
END_VAR

ParCfg.Plc.CycleTime          := T#4MS;      // = cycle time of this task
ParCfg.Com.LifeSignTimeOut    := T#200MS;
ParCfg.Rob.Parameter.MessageLevel := MessageLevel.WARNING;

// ... call all command blocks of this robot first ...

RobotTask(Enable       := TRUE,
          ParCfg       := ParCfg,
          RobotInData  := RobotIn,
          RobotOutData := RobotOut,
          AxesGroup    := AxesGroup);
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

## Notes

- One RobotTask and one `AxesGroup` per robot.
- `AxesGroupID` selects the robot when several robots share one telegram; leave it at 0 for one
  robot per connection.
- If the connection is lost (`ERR_CONNECTION_LOST`), reset `Enable` and set it again.

## See also

[RobotTask and initialization](Concepts-RobotTask) · [Architecture](Concepts-Architecture) ·
[States](Concepts-States) · {{fb MC_ReadRobotDataFB}} · {{fb MC_ExchangeConfigurationFB}}
