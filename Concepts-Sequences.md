# Sequences

> [!NOTE]
> This page is about the **motion sequences** of the robot. The *two telegram sequences* of the
> transport layer are something else; see
> [RobotTask: two telegram sequences](Concepts-RobotTask#two-telegram-sequences).

## One motion after the other

The robot controller processes motion commands in a **sequence**: a queue in which exactly one
command is active at a time and the others wait their turn in the order they were sent
(first in, first out). A new motion block with `AbortingMode = BUFFER` is appended at the end;
with `ABORT` it replaces everything in the queue (see [Motion parameters](Concepts-MotionParameters)).

Why a queue on the robot? Because the robot can only **blend** from one motion into the next if it
already knows the next one. Send the following motion while the current one is still running – the
queue keeps it ready. The robot parameters `DelayTime` and `WaitForNrOfCmd` (in `ParCfg.Rob`) make
the robot wait a little before it starts an empty queue, so that the PLC has time to send the next
motions (see [RobotTask](Concepts-RobotTask#configuration-parcfg)).

To have several motions in the queue at the same time, use **one block instance per motion**. A new
rising edge of `Execute` on an instance that is still `Busy` is ignored (by design: one command,
one answer).

Read, write and I/O blocks usually do not enter the sequence: they run in parallel to the motions
as soon as they arrive. They can be put into the sequence on purpose (see
[ProcessingMode](#where-other-commands-go-processingmode)).

## Primary and secondary sequence

Sometimes the robot has to do something else in the middle of a program – move away from an
obstacle, be jogged by hand, drive to a service position – **without losing** the motions that are
already queued. For this the robot has two sequences:

| | Primary sequence | Secondary sequence |
|---|---|---|
| Purpose | the normal program | temporary motions while the program is paused |
| Lifetime | always there | only while it is active; its commands are deleted when switching back |
| Typical commands | all motion blocks (default `SequenceFlag = PRIMARY_SEQUENCE`) | [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB), motions with `SequenceFlag = SECONDARY_SEQUENCE` |

Only one sequence is active at a time. While the secondary sequence is active, the primary one is
paused and keeps its queue untouched. A motion for the secondary sequence is only accepted while the
secondary sequence is active; otherwise the robot answers with `ERR_SECONDARY_SEQUENCE_NOT_ACTIVE`
(`16#8F16`).

![secondary_sequence](images/figures/secondary_sequence.svg)

## Switching

- **Automatically:** [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB) runs in the secondary sequence by itself, and
  [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) brings the robot back to the path of the primary sequence. You only
  interrupt before and continue afterwards.
- **Explicitly:** [MC_SetSequenceFB](FunctionBlocks-General-MC_SetSequenceFB) switches to the secondary sequence (the primary one is
  interrupted) and back (all commands of the secondary sequence are deleted, the primary one stays
  interrupted until [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB)).

While a subprogram started with [MC_CallSubprogramFB](FunctionBlocks-Additional-MC_CallSubprogramFB) runs in the sequence, SetSequence and
GroupJog are refused (`ERR_CMD_NOT_POSSIBLE_DURING_CALL_SUB_PROGRAM`, `16#8F21`) – unless
`ParCfg.Rob.Parameter.AllowSecSeqWhileSubprogram` allows it.

The status word shows which sequence is active and whether the robot is still on the path of the
primary sequence (`InPrimaryPos`), see [States](Concepts-States#status-word) and
[below](#watching-the-sequences).

## ExecMode, AbortingMode and SequenceFlag

Each command carries an **execution mode** (`ExecutionMode`) in its header. It tells the robot
where to put the command. You rarely set it yourself: the library derives it from the inputs that
fit the block.

![cc_command_routing](images/figures/cc_command_routing.svg)

| `ExecutionMode` | The robot ... |
|---|---|
| `SEQUENCE_PRIMARY` | appends the command to the primary sequence and runs it once |
| `SEQUENCE_ABORT_OTHERS_PRIMARY` | empties the primary sequence (the running command too), then runs this one |
| `SEQUENCE_SECONDARY` | appends the command to the secondary sequence |
| `SEQUENCE_ABORT_OTHERS_SECONDARY` | empties the secondary sequence, then runs this one |
| `PARALLEL` | runs the command at once, next to the motions – or, with a `ListenerID`, when a trigger fires |
| `CONTINUOUS` | runs the command at once and again and again until it is ended |
| `TRIGGER_MULTIPLE` | keeps the command and runs it every time its trigger fires |
| `STOP_PARALLEL_CONTINUOUS_TRIGGER` | ends a continuous or waiting command (`DEACTIVATE`) |

How the library chooses it:

| Block family | Inputs | Result |
|---|---|---|
| Motion blocks (`MC_Move…`, approach/depart, spline, search hard stop, …) | `AbortingMode` and `SequenceFlag` | table below |
| Blocks with `ProcessingMode` (reads, outputs, registers, triggers, subprograms, …) | `ProcessingMode` and `SequenceFlag` | see [ProcessingMode](#where-other-commands-go-processingmode) |
| All other blocks (enable, reset, interrupt, stop, jog, data blocks, …) | the `ExecMode` input; its default fits the block (e.g. `PARALLEL` for GroupStop, `SEQUENCE_SECONDARY` for GroupJog) | leave the default |

For motion blocks:

| `SequenceFlag` | `AbortingMode` | `ExecutionMode` | The command ... |
|---|---|---|---|
| `PRIMARY_SEQUENCE` (default) | `BUFFER` (default) | `SEQUENCE_PRIMARY` | is appended to the primary sequence |
| `PRIMARY_SEQUENCE` | `ABORT` | `SEQUENCE_ABORT_OTHERS_PRIMARY` | replaces all commands of the primary sequence |
| `SECONDARY_SEQUENCE` | `BUFFER` | `SEQUENCE_SECONDARY` | is appended to the secondary sequence |
| `SECONDARY_SEQUENCE` | `ABORT` | `SEQUENCE_ABORT_OTHERS_SECONDARY` | replaces all commands of the secondary sequence |

A motion with `SequenceFlag = NO_SEQUENCE` is refused by the block (`ERR_SEQFLAG_NOT_ALLOWED`,
`16#8616`): a motion always needs a sequence. The commands that `ABORT` removes end with
`CommandAborted`.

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
  `DistanceLimit` (`ERR_LIMIT_EXCEEDED_RETURN_POS`, `16#8C07`), or if tool, frame or load data were
  changed meanwhile or `ToolNo` / `FrameNo` differ from the interrupted motion (`16#8C22` …
  `16#8C27`).
- **GroupContinue** is only accepted when the robot is back on its path
  (`ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_IN_PRIMARY_POS`, `16#8C02`, otherwise). The interrupted motion
  finishes, the buffered ones follow.

GroupJog and ReturnToPrimary need an interrupted or idle robot (`16#8F13` otherwise) and an empty
secondary sequence (`16#8F17`). While one of them is active, no other command can be put into the
secondary sequence (`16#8F15`).

> [!NOTE]
> Robots differ in details. Some refuse GroupContinue in the manual modes T1/T2
> (`ERR_CONTINUE_NOT_POSSIBLE_BY_MANUAL_MODE`, `16#8C10`); then the motion is released with
> HoldToRun of [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB). On some robots ReturnToPrimary works only when GroupJog
> switched to the secondary sequence itself, not after an own SetSequence. The vendor pages under
> *Robot vendors* list what is known.

## Where other commands go: ProcessingMode

Read, write, I/O, trigger and some additional blocks have a `ProcessingMode` input that decides where
and how often the command runs. Together with `SequenceFlag` it gives the execution mode:

| `ProcessingMode` | The command ... | `SequenceFlag` | `ExecutionMode` |
|---|---|---|---|
| `BUFFERED` | waits in the sequence like a motion and runs once when the commands before it are done | `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE` | `SEQUENCE_PRIMARY` / `…_SECONDARY` |
| `ABORTING` | as `BUFFERED`, but first empties the sequence | `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE` | `SEQUENCE_ABORT_OTHERS_…` |
| `PARALLEL` | runs once at once, next to the motions | `NO_SEQUENCE` | `PARALLEL` |
| `CONTINUOUS` | runs at once and repeats until it is deactivated; `Valid` stays TRUE | `NO_SEQUENCE` | `CONTINUOUS` |
| `DEACTIVATE` | ends a running `CONTINUOUS` or trigger command of this block (see below) | as the command it ends | `STOP_PARALLEL_CONTINUOUS_TRIGGER` |
| `TRIGGER_BUFFERED` | waits in the sequence; runs once when its trigger fires | `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE` | `SEQUENCE_…` |
| `TRIGGER_ABORTING` | as `TRIGGER_BUFFERED`, but first empties the sequence | `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE` | `SEQUENCE_ABORT_OTHERS_…` |
| `TRIGGER_ONCE` | waits next to the motions; runs once when its trigger fires | `NO_SEQUENCE` | `PARALLEL` |
| `TRIGGER_CONTINUOUS` | waits; when its trigger fires it starts and repeats until it is ended | `NO_SEQUENCE` | `CONTINUOUS` |
| `TRIGGER_MULTIPLE` | waits; runs every time its trigger fires, until it is deactivated | `NO_SEQUENCE` | `TRIGGER_MULTIPLE` |

The trigger modes are explained on [Triggers](Concepts-Triggers). The library checks the
combination before it sends anything:

- `SequenceFlag` must fit the mode (`ERR_SEQFLAG_INVALID_IN_PROC_MODE`, `16#8625`).
- A trigger mode needs `ListenerID` > 0 (`16#8626`); the other modes need `ListenerID` = 0
  (`16#8605`).
- Not every block offers every mode (`ERR_PROCESSINGMODE_NOT_ALLOWED`, `16#8603`). Typical sets:

| Blocks | Modes |
|---|---|
| reads: inputs, outputs, registers, system variables, position, TCP velocity, force | `BUFFERED`, `ABORTING`, `PARALLEL`, `CONTINUOUS`, `DEACTIVATE`, `TRIGGER_ONCE`, `TRIGGER_CONTINUOUS`, `TRIGGER_MULTIPLE` |
| writes: digital and analog outputs, integers, reals | the same set |
| trigger functions and [MC_ReactAtTriggerFB](FunctionBlocks-Trigger-MC_ReactAtTriggerFB) | `TRIGGER_ONCE`, `TRIGGER_MULTIPLE`, `DEACTIVATE` |
| [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) | `TRIGGER_ONCE`, `TRIGGER_BUFFERED`, `TRIGGER_ABORTING` |
| [MC_WaitForTriggerFB](FunctionBlocks-Trigger-MC_WaitForTriggerFB) | `TRIGGER_BUFFERED`, `TRIGGER_ABORTING`, `DEACTIVATE` |

The parameter table of each block lists its modes and defaults.

Examples:

| Task | Block and mode |
|---|---|
| switch a valve exactly after the robot has reached the position | [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) `BUFFERED` between the two motions |
| read a register while the robot moves | [MC_ReadIntegersFB](FunctionBlocks-Read-MC_ReadIntegersFB) `PARALLEL` |
| show the current position on an HMI | [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB) `CONTINUOUS` (or the optional cyclic position, see [RobotTask](Concepts-RobotTask#optional-cyclic-data-and-the-telegram-number)) |
| read a value at the moment a sensor switches | a read block with `TRIGGER_ONCE` and a trigger function |

### Ending a continuous or waiting command: DEACTIVATE

A `CONTINUOUS` or trigger command stays active on the robot – a falling edge of `Execute` does
**not** end it. To end it, set `ProcessingMode` of the **same instance** to `DEACTIVATE` and give a
new rising edge of `Execute`. The library sends the same command again with the execution mode
`STOP_PARALLEL_CONTINUOUS_TRIGGER`; the robot ends it, and the block reports `Done`.

```iecst
// show the position on the HMI while the page is open
CASE HmiRead OF
  0:  IF HmiPageOpen THEN
        ReadPos.ProcessingMode := ProcessingMode.CONTINUOUS;
        ReadPos.SequenceFlag   := SequenceFlag.NO_SEQUENCE;
        ReadPos.Execute        := TRUE;           // Valid stays TRUE, OutCmd follows the robot
        HmiRead := 10;
      END_IF

  10: IF NOT HmiPageOpen THEN
        ReadPos.Execute := FALSE;                 // one cycle FALSE ...
        HmiRead := 20;
      END_IF

  20: ReadPos.ProcessingMode := ProcessingMode.DEACTIVATE;
      ReadPos.Execute        := TRUE;             // ... then the new rising edge ends the read
      HmiRead := 30;

  30: IF ReadPos.Done OR ReadPos.Error THEN
        ReadPos.Execute := FALSE;
        HmiRead := 0;
      END_IF
END_CASE
```

```python
from srci.fb import MC_ReadActualPositionFB
from srci.types import ProcessingMode

rp = MC_ReadActualPositionFB()
client.start(rp, ProcessingMode=ProcessingMode.CONTINUOUS)        # values follow the robot
...
client.execute(rp, ProcessingMode=ProcessingMode.DEACTIVATE)      # new rising edge ends it
```

```cpp
auto& rp = client.create<MC_ReadActualPositionFB>();
rp.ProcessingMode = ProcessingMode::CONTINUOUS;
client.start(rp);                                                 // values follow the robot
// ...
client.call([&] {
    rp.Execute = false;                                           // falling edge ...
    rp.ProcessingMode = ProcessingMode::DEACTIVATE;
});
client.run(1);
client.execute(rp);                                               // ... new rising edge ends it
```

### Changing ProcessingMode while a command runs

`ProcessingMode` and `SequenceFlag` belong to the command as the robot received it. Changing them
on the block while the command runs does not change the running command; the block tells you so:

| Situation | The block reports | What happens |
|---|---|---|
| A `CONTINUOUS` command runs and you change `ProcessingMode` or `SequenceFlag` | info `16#6650` (once) | the command keeps running unchanged |
| A continuous or trigger command runs, you changed `ProcessingMode` / `SequenceFlag` and give a new rising edge | warning `16#7606` | nothing is sent: deactivate first |
| A trigger command runs, you changed other parameters (`ParCmd`) and give a new rising edge | warning `16#7607` | nothing is sent: deactivate first |
| A new rising edge without a change | info `16#6651` (continuous) / `16#6652` (trigger) | the command stays bound to this instance, nothing is sent |
| A command that runs **once** (also a motion with a `SequenceFlag`) and you change `ProcessingMode` or `SequenceFlag` | error `ERR_PROCSEQFLAG_CHANGED` (`16#8609`) | the block ends with `Error`; the robot still executes the command it already received |

The rule behind it: **change these inputs only while the block is not `Busy`**, and end a
continuous or trigger command with `DEACTIVATE` before you start it with other settings.
Continuous and trigger commands keep their entry in the command register until they end – many of
them at the same time fill it (see [Function block behavior](Concepts-FunctionBlockBehavior)).

## Watching the sequences

These bits of the status word (also in `UserData`) tell the program where the robot is:

| Bit | TRUE when ... |
|---|---|
| `Executing` / `Interrupted` / `Idle` | state of the active sequence (`RaSequenceState`) |
| `PrimarySequencePaused` | the commands of the primary sequence are not processed at the moment – interrupted, or the secondary sequence is active |
| `SecondarySequenceActive` | the secondary sequence is active (SetSequence, GroupJog) |
| `InPrimaryPos` | the robot stands on the path of the primary sequence: where it left it, or at the end point of the interrupted motion. It becomes TRUE again when a new motion is buffered into an empty primary sequence |

A simple check before GroupContinue: `UserData.Interrupted AND UserData.InPrimaryPos`.

## Rules

- Do not switch sequences while a motion block of the other sequence is still `Busy` and expected to
  finish – its commands are deleted or paused.
- After working in the secondary sequence, always bring the robot back with ReturnToPrimary (or an
  own motion to the interruption point) before GroupContinue; GroupContinue refuses if the robot is
  not on its path.
- GroupStop empties the active sequence; after GroupStop there is nothing to continue. The other
  sequence is not touched (`AbortedSequence` tells which one was stopped).
- Only one GroupJog and one ReturnToPrimary can be active at a time
  (`ERR_CMD_ONLY_ONE_INSTANCE_ALLOWED`, `16#8F12`), and both need the secondary sequence free of
  other commands.
- A command with `BUFFERED` in the sequence waits for the motions before it. Use it when the order
  matters; use `PARALLEL` when it must not wait.
- Keep the queue short: a few motions ahead are enough for blending.
