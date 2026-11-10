# RobotTask and initialization

[MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) is the heart of the library. It owns the
connection to one robot: it writes and reads the telegrams, supervises the LifeSign, sends the
commands of all other blocks, distributes the responses and keeps tools, frames and loads in step
with the robot controller. Without a running RobotTask no other block works; they end with
`ERR_COMMANDS_NOT_ENABLED`.

## Rules for the PLC program

- Call `MC_RobotTaskFB` **in every cycle**, in the same task as all command blocks of this robot.
- Call it **after** the command blocks, so that a command started in this cycle is written to the
  fieldbus in the same cycle.
- Connect `RobotInData` / `RobotOutData` to the I/O area of the robot on the fieldbus (at least
  64 bytes each, usually 256).
- Pass the same `AxesGroup` variable to the RobotTask and to every block of this robot.
- Set `ParCfg.Plc.CycleTime` to the cycle time of the task; it is used to supervise the LifeSign.

```iecst
// 1. all command blocks of this robot
MoveLin(AxesGroup := AxesGroup);

// 2. the RobotTask, last
RobotTask(Enable            := TRUE,
          SystemTime        := SysTime,
          RobotInData       := RobotIn,          // I/O area of the robot on the fieldbus
          RobotOutData      := RobotOut,
          UserData          := UserData,          // the data kept in step with the robot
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

The declarations of these variables are shown in
[Getting started: TwinCAT](GettingStarted-TwinCAT#3-declare-the-robot).

In Python the [`SrciClient`](GettingStarted-Python) or a `RobotProgram` does this for you: it
calls all added blocks and then the RobotTask in a fixed cycle (default 10 ms).

## Configuration: ParCfg

The configuration is read at the rising edge of `Enable`. Changes take effect after the next
initialization (`Enable` FALSE → TRUE).

| Member | Meaning | Default |
|---|---|---|
| `Com.TelegramLengthPlcToRob` / `RobToPlc` | size of the telegram in each direction [bytes]; must fit the fieldbus module | 256 |
| `Com.LifeSignTimeOut` | the connection counts as lost when the LifeSign of the other side does not change for this time | `T#50MS` |
| `Com.TwoSequences` | split the acyclic part into two sequences (more throughput, both sides must support it) | FALSE |
| `Plc.CycleTime` | cycle time of the PLC task | `T#10MS` |
| `Plc.Parameter.SynchronizationModes` | which data (tools, frames, loads, work areas, SW limits, dynamics) are kept in step, and in which direction – see below | |
| `Plc.OptionalCyclic`, `Rob.OptionalCyclic` | which optional cyclic data each side sends (positions, forces, currents, subprogram data) | all off |
| `Rob.Parameter.MessageLevel` | lowest severity of the messages the robot sends (`DEBUG`, `INFO`, `WARNING`, `ERROR`) | `WARNING` |
| `Rob.Parameter.SyncReaction` | what the robot does when the data are no longer in step | |
| `Rob.Parameter.DelayTime`, `WaitForNrOfCmd`, `WaitAtBlendingZone`, ... | behaviour of the motion buffer of the robot | |

> [!TIP]
> Some robots need a longer `LifeSignTimeOut` than the default 50 ms, especially behind a PLC
> bridge or with a slow fieldbus cycle (JAKA: at least 300 ms, 500 ms recommended).

## The start-up sequence

```mermaid
sequenceDiagram
  participant P as RobotTask (PLC / Python)
  participant R as Robot controller
  Note over P: rising edge of Enable: Busy
  P->>R: telegram: Control = INITIALIZE
  R-->>P: TelegramState = INITIALIZED
  Note over P,R: versions compared, LifeSign supervised from now on
  P->>R: ReadMessages (stays active)
  P->>R: ExchangeConfiguration (stays active)
  P->>R: ReadRobotData
  R-->>P: manufacturer, axes, supported functions ...
  Note over P: Initialized = TRUE – commands are possible
  P->>R: read / write tools, frames, loads ... (SynchronizationModes)
  Note over P: Synchronized = TRUE
```

1. **Handshake.** The RobotTask looks at the state the robot reports and sends `INITIALIZE`,
   `RESUME` (the robot still knows the last connection) or first acknowledges a pending
   connection error. When the robot reports `INITIALIZED`, the SRCI major versions are compared.
   If the robot is still `INITIALIZED` from an earlier connection (for example after a restart of
   the PLC only), the RobotTask first resets the interface (`RESET`) and then starts normally.
2. **Messages.** [ReadMessages](FunctionBlocks-Read-MC_ReadMessagesFB) is started and stays
   active; from now on all messages of the robot arrive in `AxesGroup.MessageLog`.
3. **Configuration.** [ExchangeConfiguration](FunctionBlocks-Additional-MC_ExchangeConfigurationFB)
   transfers the parameters of `ParCfg.Rob.Parameter` and stays active for the synchronization.
4. **Robot data.** [ReadRobotData](FunctionBlocks-Read-MC_ReadRobotDataFB) reads manufacturer,
   firmware, used axes and units and the list of supported functions into
   `AxesGroup.State.RobotData`. Then `Initialized` becomes TRUE: from now on all other blocks
   can send commands.
5. **Synchronization.** Tools, frames, loads, work areas, SW limits and dynamics are compared
   with the robot and copied in the configured direction. When all selected data are in step,
   `Synchronized` becomes TRUE.

Each step has a time limit of 5 s; if it expires, the RobotTask reports `Error` with the reason.

## Synchronization of data

Tools, frames and loads exist twice: in the arrays `ToolData`, `FrameData`, `LoadData` of the PLC
and in the robot controller. `Plc.Parameter.SynchronizationModes` defines per data type and per
phase which side wins:

| Value | Meaning |
|---|---|
| `NO_SYNCHRONIZATION` | not compared |
| `CLIENT_TO_SERVER` | the PLC values are written to the robot |
| `SERVER_TO_CLIENT` | the robot values are read into the PLC |
| `AUTOMATIC` | after start-up only: the side that changed last wins |

Index `[DURING_START_UP]` applies while connecting, `[AFTER_START_UP]` while running. `AUTOMATIC`
during the start-up, or an undefined mode, is not used: the RobotTask reports a warning for this
data set and does not compare it; it does not stop with an error. If the robot
has more entries than the PLC array, the RobotTask reports an error – make the arrays large enough
(library parameters `TOOL_MAX`, `FRAME_MAX`, `LOAD_MAX`).

![synchronization](images/figures/synchronization.svg)

### Which data are synchronized

| Data set | PLC side (input of the RobotTask) | Mode in `SynchronizationModes` | Flag while it runs |
|---|---|---|---|
| tools | `ToolData[0..TOOL_MAX-1]` | `.Tool[...]` | `ToolDataSynchronizing` |
| frames | `FrameData[0..FRAME_MAX-1]` | `.Frame[...]` | `FrameDataSynchronizing` |
| loads | `LoadData[0..LOAD_MAX-1]` | `.Load[...]` | `LoadDataSynchronizing` |
| work areas | `WorkAreas[...]` | `.WorkAreas[...]` | `WorkAreaDataSynchronizing` |
| software limits | `SWLimits` | `.SWLimits[...]` | `SWLimitsSynchronizing` |
| default dynamics | `DefaultDynamics` | `.DefaultDynamics[...]` | `DefaultDynamicsSynchronizing` |
| reference dynamics | `ReferenceDynamics` | `.ReferenceDynamics[...]` | `ReferenceDynamicsSynchronizing` |

The flags are in `UserData`; `Synchronized` becomes TRUE when no data set is synchronizing any
more and none is out of step.

### Choosing the modes

| Your situation | During start-up | After start-up |
|---|---|---|
| The PLC program is the master of the data (recipes, tool data from a database) | `CLIENT_TO_SERVER` | `CLIENT_TO_SERVER` |
| The data are taught at the robot; the PLC only uses them | `SERVER_TO_CLIENT` | `SERVER_TO_CLIENT` |
| Data are changed on both sides during operation | `SERVER_TO_CLIENT` or `CLIENT_TO_SERVER` | `AUTOMATIC` |
| A data set is not used at all | `NO_SYNCHRONIZATION` | `NO_SYNCHRONIZATION` |

- Writing with [MC_WriteToolDataFB](FunctionBlocks-Write-MC_WriteToolDataFB), [MC_WriteFrameDataFB](FunctionBlocks-Write-MC_WriteFrameDataFB), [MC_WriteLoadDataFB](FunctionBlocks-Write-MC_WriteLoadDataFB)
  changes the robot and the PLC copy at the same time; the data stay in step.
- If the robot refuses a value (e.g. a load above the payload), the PLC copy is **not** changed and
  the message of the write command tells why.
- `AUTOMATIC` decides by the time stamp of each entry which side changed last. It is not allowed
  during the start-up, because at that moment neither side knows what the other one did meanwhile.

`Rob.Parameter.SyncReaction` tells the robot what to do while data are not in step:
`NO_REACTION`, `NO_AUTOMATIC_DISABLE` (the robot can only be enabled when in step),
`INTERRUPT_WHEN_SEQUENCE_IS_EMPTY` or `IMMEDIATE_INTERRUPT`.

## When the connection is lost

If the LifeSign of the robot stops for longer than `LifeSignTimeOut`, the RobotTask resets
`Initialized` and `Synchronized`, reports `ERR_CONNECTION_LOST` and all running blocks end with an
error. The robot stops on its side as well. To connect again, reset `Enable` and set it again
(the Python client does this when you create a new client).

## Python

```python
from srci.api import SrciClient
from srci.transport import TcpTransport
from srci.types import MessageLevel, SyncMode

client = SrciClient(TcpTransport("192.168.2.10", 5000, 256, 256))
cfg = client.program.ParCfg                     # before the first wait: configure
cfg.Com.LifeSignTimeOut = 500                   # [ms]
cfg.Plc.Parameter.SynchronizationModes.Tool[0] = SyncMode.NO_SYNCHRONIZATION
cfg.Rob.Parameter.MessageLevel = MessageLevel.WARNING

client.wait_initialized(timeout=15.0)           # starts the cycle, waits for Initialized
print(client.program.axes_group.State.RobotData.RCManufacturer)
```
