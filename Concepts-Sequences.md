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

![secondary_sequence](images/figures/secondary_sequence.svg)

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

## Step by step: pause, jog, return, continue

The typical use of the secondary sequence: the operator pauses the program, moves the robot by
hand (e.g. to remove a part), and the program goes on where it stopped.

```iecst
CASE Service OF
  0:  IF ServiceRequest THEN
        Interrupt.Execute := TRUE;                 // MC_GroupInterruptFB
        Service := 10;
      END_IF

  10: IF Interrupt.Done THEN                       // robot stands on its path, queue kept
        Interrupt.Execute := FALSE;
        Jog.Enable := TRUE;                        // MC_GroupJogFB, secondary sequence
        Service := 20;
      END_IF

  20: // the operator jogs with the direction bits of Jog.ParCmd.Control
      IF ServiceDone THEN
        Jog.Enable := FALSE;
        Return.ParCmd.TrajectoryMode := TrajectoryMode.LINEAR_MOVEMENT;
        Return.ParCmd.DistanceLimit  := 500.0;     // [mm] refuse if farther away
        Return.ParCmd.ToolNo         := 1;          // tool and frame of the interrupted motion
        Return.ParCmd.FrameNo        := 0;
        Return.Enable := TRUE;                     // MC_ReturnToPrimaryFB, moves while TRUE
        Service := 30;
      END_IF

  30: IF Return.Done THEN                          // back on the path: InPrimaryPos
        Return.Enable := FALSE;
        Continue.Execute := TRUE;                  // MC_GroupContinueFB
        Service := 40;
      END_IF

  40: IF Continue.Done THEN                        // the primary sequence runs again
        Continue.Execute := FALSE;
        Service := 0;
      END_IF
END_CASE
```

- **GroupInterrupt** stops the robot on its path; the active motion shows `CommandInterrupted`,
  the waiting ones stay `CommandBuffered`. Nothing is lost.
- **GroupJog** runs in the secondary sequence by itself. The robot leaves the path, the status
  bit `InPrimaryPos` becomes FALSE.
- **ReturnToPrimary** moves back to the point where the robot left the path (`ReturnMode`
  *interruption point*) or to the end of the interrupted motion. It moves only while `Enable` is
  TRUE – an operator can hold a button for it. It refuses if the robot is farther away than
  `DistanceLimit`, or if tool, frame or load data were changed meanwhile.
- **GroupContinue** is only accepted when the robot is back on its path. The interrupted motion
  finishes, the buffered ones follow.

> [!NOTE]
> Robots differ in details. Some refuse GroupContinue in the manual modes T1/T2 (`16#8C10`); then
> the motion is released with HoldToRun of [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB). On some robots ReturnToPrimary
> works only when GroupJog switched to the secondary sequence itself, not after an own
> SetSequence. The vendor pages under *Robot vendors* list what is known.

## Where other commands go: ProcessingMode

Read, write, I/O and trigger blocks have a `ProcessingMode` that decides where the command runs:

| ProcessingMode | The command ... | Example |
|---|---|---|
| *buffered* | waits in the sequence like a motion and runs when the motions before it are done | switch a valve exactly after the robot has reached the position |
| *parallel* | runs at once, next to the motions | read a register while the robot moves |
| *continuous* | runs at once and repeats until it is set to *deactivate*; `Valid` stays TRUE | show the current position on an HMI |
| *trigger once / multiple* | waits for a trigger (`ListenerID`) and runs when it fires | read a value at the moment a sensor switches |

`SequenceFlag` must fit: buffered commands need a sequence (`PRIMARY_SEQUENCE` or
`SECONDARY_SEQUENCE`), parallel and continuous commands `NO_SEQUENCE`. Not every block offers
every mode – the parameter table of the block lists them.

## Rules

- Do not switch sequences while a motion block of the other sequence is still `Busy` and expected to
  finish – its commands are deleted or paused.
- After working in the secondary sequence, always bring the robot back with ReturnToPrimary before
  GroupContinue; GroupContinue refuses if the robot is not on its path.
- GroupStop empties the active sequence; after GroupStop there is nothing to continue.
- Only one GroupJog and one ReturnToPrimary can be active at a time (`16#8F12`), and both need the
  secondary sequence free of other commands.
