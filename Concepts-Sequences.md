# Sequences

## One motion after the other

The robot controller processes motion commands in a **sequence**: a queue in which exactly one
command is active at a time and the others wait their turn in the order they were sent
(first in, first out). A new motion block with `AbortingMode = BUFFER` is appended at the end;
with `ABORT` it replaces everything in the queue (see [Motion parameters](Concepts-MotionParameters)).

Read, write and I/O blocks usually do not enter the sequence: they are executed in parallel to the
motions as soon as they arrive.

## Primary and secondary sequence

Sometimes the robot has to do something else in the middle of a program – move away from an
obstacle, be jogged by hand, drive to a service position – **without losing** the motions that are
already queued. For this the robot has two sequences:

| | Primary sequence | Secondary sequence |
|---|---|---|
| Purpose | the normal program | temporary motions while the program is paused |
| Lifetime | always there | only while it is active; its commands are deleted when switching back |
| Typical commands | all motion blocks (default `SequenceFlag = PRIMARY_SEQUENCE`) | [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB), [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB), motions with `SequenceFlag = SECONDARY_SEQUENCE` |

Only one sequence is active at a time. While the secondary sequence is active, the primary one is
paused and keeps its queue untouched. A motion for the secondary sequence is only accepted while the
secondary sequence is active; otherwise the robot answers with an error.

```mermaid
sequenceDiagram
  participant U as Your program
  participant P as Primary sequence
  participant S as Secondary sequence
  U->>P: MoveLinear 1, MoveLinear 2 (buffered)
  Note over P: MoveLinear 1 active
  U->>P: GroupInterrupt
  Note over P: paused on the path, queue kept
  U->>S: GroupJog (secondary is used automatically)
  Note over S: robot moved away by hand
  U->>S: ReturnToPrimary
  Note over S: back on the path, InPrimaryPos = TRUE
  U->>P: GroupContinue
  Note over P: MoveLinear 1 finishes, then MoveLinear 2
```

## Switching

- **Automatically:** [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB) and [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) always run in the
  secondary sequence and switch back on their own when they are done. You only interrupt before
  and continue afterwards.
- **Explicitly:** [MC_SetSequenceFB](FunctionBlocks-General-MC_SetSequenceFB) switches to the secondary sequence (the primary one is
  interrupted) and back (all commands of the secondary sequence are deleted, the primary one stays
  interrupted until [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB)).

The status word shows which sequence is active and whether the robot is still on the path of the
primary sequence (`InPrimaryPos`), see [States](Concepts-States#status-word).

## ExecMode, AbortingMode and SequenceFlag

Each command carries an *execution mode* that tells the robot where to put it. For motion blocks
the library derives it from the inputs you set:

| `SequenceFlag` | `AbortingMode` | The command ... |
|---|---|---|
| `PRIMARY_SEQUENCE` (default) | `BUFFER` (default) | is appended to the primary sequence |
| `PRIMARY_SEQUENCE` | `ABORT` | replaces all commands of the primary sequence |
| `SECONDARY_SEQUENCE` | `BUFFER` | is appended to the secondary sequence |
| `SECONDARY_SEQUENCE` | `ABORT` | replaces all commands of the secondary sequence |

Blocks with `ProcessingMode` (reads, outputs, triggers) choose between *buffered* (in the
sequence, like a motion), *parallel* (at once, next to the motions), *continuous* (repeated until
deactivated) and the trigger variants.

## Rules

- Do not switch sequences while a motion block of the other sequence is still `Busy` and expected to
  finish – its commands are deleted or paused.
- After working in the secondary sequence, always bring the robot back with ReturnToPrimary before
  GroupContinue; GroupContinue refuses if the robot is not on its path.
- In the manual operation modes (T1/T2) GroupContinue is not allowed; the motion is released with
  HoldToRun of [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB).
