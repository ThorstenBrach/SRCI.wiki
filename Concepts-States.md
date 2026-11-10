# States

Three independent state machines describe where the robot stands. They are read from the robot in
every cycle and shown in `AxesGroup.State` (e.g. `StatusRobotArm`). A change always flows in one
direction: the interface (RI) influences the robot arm (RA), the robot arm influences the
commands.

![robot_states](images/figures/robot_states.svg)

## Interface state (RI)

```mermaid
stateDiagram-v2
  direction LR
  [*] --> NOT_INITIALIZED
  NOT_INITIALIZED --> INITIALIZED: connection set up
  INITIALIZED --> SYNCHRONIZED: data in step
  SYNCHRONIZED --> INITIALIZED: data changed
  INITIALIZED --> NOT_INITIALIZED: LifeSign lost / telegram error
  SYNCHRONIZED --> NOT_INITIALIZED: LifeSign lost / telegram error
```

| State | Meaning |
|---|---|
| `NOT_INITIALIZED` | no valid connection. The robot cannot be enabled. |
| `INITIALIZED` | the connection is up; commands are accepted. The robot sets the speed override to 5 %. |
| `SYNCHRONIZED` | in addition, the selected data (tools, frames, ...) are the same on both sides. |

## Power state of the robot arm (RA)

| State | Meaning |
|---|---|
| `NOT_ENABLED` | drives off. Read and write commands work, motions do not. |
| `ENABLED` | drives on, the robot can move. Set with [EnableRobot](FunctionBlocks-General-MC_EnableRobotFB). |

An error that switches the drives off (collision, safety stop, change of the operation mode) brings
the robot back to `NOT_ENABLED`. Then acknowledge with
[GroupReset](FunctionBlocks-General-MC_GroupResetFB) and enable again.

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

While a sequence is interrupted the robot can be jogged
([GroupJog](FunctionBlocks-BasicMove-MC_GroupJogFB)) and brought back to the path
([ReturnToPrimary](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB)), see [Sequences](Concepts-Sequences).

![interrupt_and_stop](images/figures/interrupt_and_stop.svg)

## How the state machines depend on each other

| Interface state | Effect on the robot arm |
|---|---|
| `SYNCHRONIZED` | everything works |
| `INITIALIZED` (data out of step) | depends on `SyncReaction` (see [RobotTask](Concepts-RobotTask#synchronization-of-data)) |
| `NOT_INITIALIZED` | the drives are switched off; a running sequence is interrupted |

An error that switches the drives off interrupts the sequence: the running block reports
`CommandInterrupted`, not `Error`. After GroupReset, EnableRobot and GroupContinue the motion goes on.

## Status word

The status word of the robot arm arrives in every telegram (`AxesGroup.State.StatusRobotArm`).
Among others it tells whether the robot is moving, blending, accelerating or decelerating, whether
the primary sequence is paused or the robot is still on its path (`InPrimaryPos`), whether the
secondary sequence is active, whether an error is pending, the operation mode and the power and
sequence state. See [RaStatusWord](Structures-RaStatusWord) for all bits.
