# States

Three independent state machines describe where the robot stands:

| State machine | Question it answers | Where you read it |
|---|---|---|
| **Interface** (RI, robot interpreter) | Is the connection set up, are the data in step? | outputs `Initialized` / `Synchronized` of the RobotTask, `TelegramState` in the telegram |
| **Power** of the robot arm (RA) | Are the drives on? | `UserData.Enabled` |
| **Sequence** of the robot arm (RA) | Is the robot idle, working or paused? | `UserData.Idle`, `Executing`, `Interrupted` |

The robot sends them in every telegram; the RobotTask copies them into `UserData` and
`AxesGroup.State` (e.g. `AxesGroup.State.StatusRobotArm`). A change always flows in one direction:
the interface influences the robot arm, the robot arm influences the commands.

![robot_states](images/figures/robot_states.svg)

## Interface state (RI)

The interface state tells whether the PLC and the robot have a valid connection.

| State | Meaning |
|---|---|
| `NOT_INITIALIZED` | no valid connection. The robot cannot be enabled. |
| `INITIALIZED` | the connection is up; commands are accepted. |
| `SYNCHRONIZED` | in addition, the selected data (tools, frames, ...) are the same on both sides. |

The PLC sees the interface state in two ways:

- the outputs `Initialized` and `Synchronized` of [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) (also in `UserData`), and
- the `TelegramState` that the robot writes into the header of every telegram. It is more detailed
  during the start-up and after an error:

| `TelegramState` | Meaning | The RobotTask then sends |
|---|---|---|
| `READY_FOR_INITIALIZATION` | not initialized; the robot waits for a new connection | `INITIALIZE` |
| `READY_TO_RESUME` | not initialized, but the robot still holds commands of the earlier connection | `RESUME` |
| `INITIALIZED` | connection set up | `NONE` |
| `ERROR_161_…` … `ERROR_173_…` (`16#A1` … `16#AD`) | interface error found by the robot, e.g. `16#A5` LifeSign of the PLC missing, `16#A3` telegram length wrong | `RESET` |
| `UNDEFINED` | nothing received yet | – |

```mermaid
stateDiagram-v2
  direction LR
  [*] --> READY_FOR_INITIALIZATION
  READY_FOR_INITIALIZATION --> INITIALIZED: Control INITIALIZE
  READY_TO_RESUME --> INITIALIZED: Control RESUME
  INITIALIZED --> ERROR: LifeSign lost / telegram error
  ERROR --> READY_FOR_INITIALIZATION: Control RESET
  INITIALIZED --> READY_FOR_INITIALIZATION: Control RESET
```

`INITIALIZED` and `SYNCHRONIZED` are both "initialized" in the telegram; `Synchronized` is decided
by the synchronization of the data (see
[RobotTask](Concepts-RobotTask#synchronization-of-data)). The handshake itself is described in
[The start-up sequence](Concepts-RobotTask#the-start-up-sequence).

## Power state of the robot arm (RA)

| State | Meaning |
|---|---|
| `NOT_ENABLED` | drives off. Read and write commands work, motions do not. |
| `ENABLED` | drives on, the robot can move. Set with [EnableRobot](FunctionBlocks-General-MC_EnableRobotFB). |

The power state is bit 7 of the status word (`UserData.Enabled`). The robot can only be enabled
while the interface is initialized – and, depending on `SyncReaction`, synchronized.

An error that switches the drives off (collision, safety stop, change of the operation mode) brings
the robot back to `NOT_ENABLED`. `UserData.ErrorPending` then shows that the error must be
acknowledged: first [GroupReset](FunctionBlocks-General-MC_GroupResetFB), then enable again.

## Sequence state of the robot arm (RA)

```mermaid
stateDiagram-v2
  direction LR
  [*] --> IDLE
  IDLE --> EXECUTING: motion command
  EXECUTING --> IDLE: buffer empty / GroupStop
  EXECUTING --> INTERRUPTED: GroupInterrupt / error / HoldToRun released
  INTERRUPTED --> EXECUTING: GroupContinue
  INTERRUPTED --> IDLE: GroupStop
```

| State | Meaning |
|---|---|
| `IDLE` | nothing to do; a new motion starts immediately |
| `EXECUTING` | the robot processes a command of the active sequence |
| `INTERRUPTED` | the sequence is paused and waits for [GroupContinue](FunctionBlocks-BasicMove-MC_GroupContinueFB); the interrupted block shows `CommandInterrupted` |

What leads to `INTERRUPTED`:

- [MC_GroupInterruptFB](FunctionBlocks-BasicMove-MC_GroupInterruptFB),
- an error that switches the drives off during a motion,
- in the manual modes: releasing HoldToRun of [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB),
- the step mode of EnableRobot (`StepMode`): the robot pauses after each motion,
- the robot itself, e.g. by its `SyncReaction` while the data are not in step.

While a sequence is interrupted the robot can be jogged
([GroupJog](FunctionBlocks-BasicMove-MC_GroupJogFB)) and brought back to the path
([ReturnToPrimary](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB)), see [Sequences](Concepts-Sequences).

![interrupt_and_stop](images/figures/interrupt_and_stop.svg)

## How the state machines depend on each other

| Interface state | Effect on the robot arm |
|---|---|
| `SYNCHRONIZED` | everything works |
| `INITIALIZED` (data out of step) | depends on `SyncReaction` (see [RobotTask](Concepts-RobotTask#synchronization-of-data)): enabling or continuing can be refused, the sequence can be interrupted |
| `NOT_INITIALIZED` | the robot stops; the drives are switched off and a running sequence is interrupted. How exactly depends on the robot |

An error that switches the drives off interrupts the sequence: the running block reports
`CommandInterrupted`, not `Error`. After GroupReset, EnableRobot and GroupContinue the motion goes on.

The speed override (`UserData.ActualOverride`) is part of the cyclic data, not of a state machine.
Its value after the initialization depends on the robot; set it with
[MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB) before the first motion.

## Status word

The status word of the robot arm arrives in every telegram (`AxesGroup.State.StatusRobotArm`, type
[RaStatusWord](Structures-RaStatusWord)). The RobotTask copies its bits into `UserData` as well. You
do not need a command to read them – they are always current.

| Bit | Member | `UserData` | TRUE when ... |
|---|---|---|---|
| 0 | `IsMoving` | `IsMoving` | the axes really move (not only planned) |
| 1 | `PrimarySequencePaused` | `PrimarySequencePaused` | the commands of the primary sequence are not processed: interrupted, or the secondary sequence is active |
| 2 | `InPrimaryPos` | `InPrimaryPos` | the robot is on the path of the primary sequence (see [Sequences](Concepts-Sequences#watching-the-sequences)) |
| 3 | `SecondarySequenceActive` | `SecondarySequenceActive` | the secondary sequence is active |
| 4 | `IsBlending` | `IsBlending` | the robot blends from one motion into the next |
| 5 | `ErrorPending` | `ErrorPending` | an error must be acknowledged with GroupReset |
| 6 | `RestartInProgress` | `RestartInProgress` | the robot controller restarts |
| 7 | `Enabled` | `Enabled` | power state: drives on |
| 8–9 | `RaSequenceState` | `Idle`, `Executing`, `Interrupted` | sequence state |
| 10–12 | `OperationMode` | `OperationMode` | `T1_LOCAL`, `T2_LOCAL`, `AUTO`, `AUTO_EXT`, `T1_EXT`, `T2_EXT` – see [Operation modes](Concepts-OperationModes) |
| 13 | `CollisionDetected` | `CollisionDetected` | the collision detection found a collision |
| 14 | `RestartRequested` | `RestartRequested` | the robot asks for a restart (after WriteSystemVariable or WriteRobotSWLimits) |
| 15 | `Accelerating` | `Accelerating` | the robot accelerates |
| 16 | `Decelerating` | `Decelerating` | the robot brakes |
| 17 | `ConstantVelocity` | `ConstantVelocity` | the robot moves at constant velocity |

Bits 15–17 are optional; whether the robot supplies them is reported at the start-up
(`UserData.AcceleratingSupported`, `DeceleratingSupported`, `ConstantVelocitySupported`). The
structure also has the member `CollisionDetectedEnabled`; it is not part of the status word and
stays FALSE.

![cc_status_bits](images/figures/cc_status_bits.svg)

### Reading the states in the program

```iecst
// ready for the next automatic cycle?
RobotReady := RobotTask.Initialized
          AND UserData.Enabled
          AND NOT UserData.ErrorPending
          AND UserData.OperationMode = OperationMode.AUTO_EXT;

// may the program continue after a pause?
CanContinue := UserData.Interrupted AND UserData.InPrimaryPos;

// robot stands still (e.g. before a door is released by the PLC program - not a safety function)
RobotStill := NOT UserData.IsMoving;
```

```python
ud = client.program.user_data
ready = (client.program.robot_task.Initialized and ud.Enabled
         and not ud.ErrorPending and ud.OperationMode == OperationMode.AUTO_EXT)
print(ud.Idle, ud.Executing, ud.Interrupted, ud.InPrimaryPos, ud.ActualOverride)
```

(`from srci.types import OperationMode`.)

```cpp
client.call([&] {
    const auto& ud = client.program().user_data;
    const bool ready = client.program().robot_task.Initialized && ud.Enabled && !ud.ErrorPending &&
                       ud.OperationMode == OperationMode::AUTO_EXT;
    std::printf("ready %d, idle %d, executing %d, interrupted %d, override %.0f %%\n",
                ready, ud.Idle, ud.Executing, ud.Interrupted, double(ud.ActualOverride));
});
```

## Typical mistakes

| Symptom | Cause |
|---|---|
| EnableRobot is refused although the RobotTask is initialized | data not in step and `SyncReaction` forbids enabling (`16#8C06`), or a pending error – GroupReset first |
| GroupContinue is refused | the robot is not on its path (`InPrimaryPos` FALSE, `16#8C02`), not enabled (`16#8C01`), or in a manual mode (`16#8C10`) |
| the program waits for ever for `Done` of a motion | the sequence is `INTERRUPTED` (HoldToRun released, step mode, error) – watch `UserData.Interrupted` |
| `IsMoving` is FALSE, but the motion block is `Active` | the robot waits, e.g. `DelayTime` at the start of an empty queue, or HoldToRun is not pressed |
| `Accelerating` / `Decelerating` never change | the robot does not support these bits (`…Supported` FALSE) |
