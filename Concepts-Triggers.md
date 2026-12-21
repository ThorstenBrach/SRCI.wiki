# Triggers

A trigger lets the robot controller start a command **at the right moment by itself** – exactly
at a point of the path, when an input changes or when a force limit is reached – without the
delay of a round trip to the PLC.

## Why triggers

Without triggers the PLC watches a signal, decides and sends a command. Each step costs time: the
signal reaches the PLC with the next telegram, the program reacts in its next cycle, the command
travels back with the following telegram, and the robot executes it in its own cycle. That is
several cycles – at 1 m/s and 10 ms per cycle several millimetres per cycle. With a trigger the
PLC sends everything **in advance**, and the robot controller connects the event and the reaction
in its own cycle.

Typical uses:

| Task | Trigger function | Action |
|---|---|---|
| switch a glue valve at 30 % of the path, off 20 mm before the end | [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) | [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) |
| read the exact position when a probe switches | [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB) | [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB) |
| stop when a force or current limit is exceeded | [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB) | [MC_ReactAtTriggerFB](FunctionBlocks-Trigger-MC_ReactAtTriggerFB) |
| switch a warning lamp when a command of the robot fails | [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB) | [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) |
| wait in the sequence until a part sensor switches | [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB) | [MC_WaitForTriggerFB](FunctionBlocks-Trigger-MC_WaitForTriggerFB) |
| switch something exactly between two motions | [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) (`TRIGGER_BUFFERED`) | any action |

## Action and trigger function

| | Action | Trigger function |
|---|---|---|
| What | an ordinary command that waits to be triggered | a command that watches a condition and fires |
| ID | `ListenerID` > 0 | `EmitterID` ≠ 0 |
| Blocks | reads (inputs, outputs, registers, system variables, position, TCP velocity, force), writes (outputs, registers, system variables), [MC_ReactAtTriggerFB](FunctionBlocks-Trigger-MC_ReactAtTriggerFB), [MC_WaitForTriggerFB](FunctionBlocks-Trigger-MC_WaitForTriggerFB), [MC_CallSubprogramFB](FunctionBlocks-Additional-MC_CallSubprogramFB), [MC_StopSubprogramFB](FunctionBlocks-Additional-MC_StopSubprogramFB), [MC_MoveSuperImposedFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedFB), [MC_RedefineTrackingPosFB](FunctionBlocks-ConveyorTracking-MC_RedefineTrackingPosFB), and a few more | [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) (path distance, velocity, time), [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB) (I/O, registers), [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB) (current, force, following error, temperature), [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) (fired by the PLC or the sequence), [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB) (errors and messages); motion blocks (`EmitterID`: when the motion becomes active) |

When the condition of a trigger function is met, the robot executes every action whose
`ListenerID` equals the `EmitterID` of the trigger. One trigger can start several actions, and one
action can be started by several triggers. `ListenerID = 0` means "no trigger": the command runs
at once as usual.

## The IDs

The blocks are connected only by numbers; the library and the robot do not know any other link.

| Parameter | Values | Meaning |
|---|---|---|
| `ListenerID` | 0 … 127 | 0: no trigger. > 0: the command waits for a trigger with this ID |
| `EmitterID` | −127 … 127 | > 0: start the actions with `ListenerID` = this value. < 0: **stop** the actions with `ListenerID` = the absolute value. 0: nothing |

- **Arrays.** Motion blocks, [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) and [MC_StopSubprogramFB](FunctionBlocks-Additional-MC_StopSubprogramFB) have
  `EmitterID[0..3]`: one event can start or stop up to four groups of actions, e.g. `[0] = 8` (valve
  on) and `[1] = -9` (stop a continuous read). The other trigger functions have one `EmitterID`.
  Unused entries stay 0.
- **Chains.** Trigger functions have a `ListenerID` too. With `ListenerID` > 0 a trigger function
  starts to watch only when another trigger fires – e.g. a force limit that is only watched during
  one motion.
- **Plan the numbers** in your program, e.g. as constants per station. The same number used for
  two purposes connects things that should not be connected.
- `OutCmd.FollowID` of a trigger function is a number the robot gives to this trigger. An action
  reports in `OutCmd.OriginID` which trigger started it (positive) or stopped it (negative), and in
  `OutCmd.InvocationCounter` how often it was triggered.

The library checks the ranges before it sends a command (`ERR_LISTENERID_MUST_BE_POSITIVE`,
`ERR_EMITTERID_NOT_ALLOWED`) and the fit to the `ProcessingMode` (see below). The robot refuses
an `EmitterID` equal to the `ListenerID` of the same command (`16#8D52`) and IDs that do not fit the
command (`16#8D53`, `16#8D56`).

## A chain of IDs

A typical chain has three links – the motion, the trigger function that watches it, and the action.
The **`EmitterID` of one block is the `ListenerID` of the next**:

![trigger_chain](images/figures/trigger_chain.svg)

1. The **motion** gets `EmitterID[0] = 3`. It fires 3 when it becomes active.
2. [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) listens to 3 (`ListenerID = 3`). From that moment it watches the
   path of this motion and fires its own `EmitterID[0] = 8` when the condition is met (here: 30 %
   of the distance).
3. The **action** – [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) with `ListenerID = 8` and a trigger processing
   mode – is executed by the robot controller at that moment.

Because the robot controller does all of it, the output switches exactly at the point of the
path. A PLC that watches the position and switches the output itself would always be one round trip
(a few cycles) late.

```iecst
// 1. the action: waits for ID 8
Valve.ProcessingMode            := ProcessingMode.TRIGGER_ONCE;
Valve.SequenceFlag              := SequenceFlag.NO_SEQUENCE;
Valve.ParCmd.ListenerID         := 8;
Valve.ParCmd.Index[0]           := 1;
Valve.ParCmd.OutputBitmask[0]   := 2#0000_0001;
Valve.ParCmd.Values[0]          := 2#0000_0001;
Valve.Execute                   := TRUE;            // send it first: it waits in the robot

// 2. the trigger function: listens to the motion, fires 8 at 30 % of the path
AtThirty.ParCmd.ListenerID         := 3;
AtThirty.ParCmd.TriggerMode_1      := TriggerCondition.START_POSITION_DISTANCE_PERCENT;
AtThirty.ParCmd.TriggerParameter_1 := 30.0;
AtThirty.ParCmd.EmitterID[0]       := 8;
AtThirty.Execute                   := Valve.CommandBuffered;

// 3. the motion: fires 3 when it starts
Move.ParCmd.Position     := GlueEnd;
Move.ParCmd.EmitterID[0] := 3;
Move.Execute             := AtThirty.CommandBuffered;
```

Send the links in this order – action, trigger function, motion – so that each one is waiting
before the one that fires it starts. `CommandBuffered` of a link tells that the robot has accepted
it. `Valve.OutCmd.InvocationCounter` becomes 1 when the output was switched; `AtThirty` ends with
`Done` when it has fired.

The same chain in Python:

```python
from srci.fb import MC_MoveLinearAbsoluteFB, MC_SetTriggerMotionFB, MC_WriteDigitalOutputsFB
from srci.types import ProcessingMode, SequenceFlag, TriggerCondition

valve = MC_WriteDigitalOutputsFB()
valve.ProcessingMode = ProcessingMode.TRIGGER_ONCE
valve.SequenceFlag = SequenceFlag.NO_SEQUENCE
valve.ParCmd.ListenerID = 8
valve.ParCmd.Index[0] = 1
valve.ParCmd.OutputBitmask[0] = 0b0000_0001
valve.ParCmd.Values[0] = 0b0000_0001
client.start(valve)
client.run_until(lambda: valve.CommandBuffered)        # waits in the robot

at_thirty = MC_SetTriggerMotionFB()
at_thirty.ParCmd.ListenerID = 3
at_thirty.ParCmd.TriggerMode_1 = TriggerCondition.START_POSITION_DISTANCE_PERCENT
at_thirty.ParCmd.TriggerParameter_1 = 30.0
at_thirty.ParCmd.EmitterID[0] = 8
client.start(at_thirty)
client.run_until(lambda: at_thirty.CommandBuffered)

move = MC_MoveLinearAbsoluteFB()
move.ParCmd.Position = glue_end                      # a RobotCartesianPosition
move.ParCmd.EmitterID[0] = 3
client.execute(move)
client.wait_done(valve)
print(valve.OutCmd.InvocationCounter, valve.OutCmd.OriginID)   # 1, FollowID of at_thirty
```

And in C++:

```cpp
auto& valve = client.create<MC_WriteDigitalOutputsFB>();
valve.ProcessingMode = ProcessingMode::TRIGGER_ONCE;
valve.SequenceFlag = SequenceFlag::NO_SEQUENCE;
valve.ParCmd.ListenerID = 8;
valve.ParCmd.Index[0] = 1;
valve.ParCmd.OutputBitmask[0] = 0b0000'0001;
valve.ParCmd.Values[0] = 0b0000'0001;
client.start(valve);
client.run_until([&] { return valve.CommandBuffered; });       // waits in the robot

auto& at_thirty = client.create<MC_SetTriggerMotionFB>();
at_thirty.ParCmd.ListenerID = 3;
at_thirty.ParCmd.TriggerMode_1 = TriggerCondition::START_POSITION_DISTANCE_PERCENT;
at_thirty.ParCmd.TriggerParameter_1 = 30.0F;
at_thirty.ParCmd.EmitterID[0] = 8;
client.start(at_thirty);
client.run_until([&] { return at_thirty.CommandBuffered; });

MC_MoveLinearAbsoluteFB move;
move.ParCmd.Position = glue_end;                             // a RobotCartesianPosition
move.ParCmd.EmitterID[0] = 3;
client.execute(move);
client.wait_done(valve);
std::printf("%d\n", int(valve.OutCmd.InvocationCounter));      // 1
```

## Processing modes for actions

The `ProcessingMode` of an action decides how often it reacts and where it waits. For an action,
every trigger mode needs `ListenerID` > 0 (`ERR_LISTENERID_MUST_BE_GREATER_THAN_ZERO`), and the
other modes need `ListenerID` = 0. Trigger functions are different: they use `TRIGGER_ONCE` or
`TRIGGER_MULTIPLE` also with `ListenerID` = 0 – they then watch from the moment they are accepted.

| `ProcessingMode` | The action ... | `SequenceFlag` |
|---|---|---|
| `TRIGGER_ONCE` | waits next to the motions; runs once when triggered, then `Done` | `NO_SEQUENCE` |
| `TRIGGER_MULTIPLE` | runs every time the trigger fires and stays waiting until you deactivate it | `NO_SEQUENCE` |
| `TRIGGER_CONTINUOUS` | is started by the trigger and then repeated until it is stopped (negative `EmitterID` or `DEACTIVATE`) | `NO_SEQUENCE` |
| `TRIGGER_BUFFERED` | waits in the sequence; when the sequence reaches it, it runs once when triggered | `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE` |
| `TRIGGER_ABORTING` | as `TRIGGER_BUFFERED`, but empties the sequence before it | `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE` |

![cc_trigger_modes](images/figures/cc_trigger_modes.svg)

Not every block offers every mode:

| Blocks | Trigger modes |
|---|---|
| reads and writes (I/O, registers, system variables, position, velocity, force) | `TRIGGER_ONCE`, `TRIGGER_CONTINUOUS`, `TRIGGER_MULTIPLE` |
| [MC_ReactAtTriggerFB](FunctionBlocks-Trigger-MC_ReactAtTriggerFB), [MC_RedefineTrackingPosFB](FunctionBlocks-ConveyorTracking-MC_RedefineTrackingPosFB) | `TRIGGER_ONCE`, `TRIGGER_MULTIPLE` |
| [MC_WaitForTriggerFB](FunctionBlocks-Trigger-MC_WaitForTriggerFB) | `TRIGGER_BUFFERED`, `TRIGGER_ABORTING` |
| trigger functions [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB), [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB), [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB), [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB) | `TRIGGER_ONCE` (fire once, then `Done`), `TRIGGER_MULTIPLE` (fire every time) |
| [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) | `TRIGGER_ONCE` (fire at once), `TRIGGER_BUFFERED` / `TRIGGER_ABORTING` (fire when the sequence reaches it) |

The block pages list the details. Outputs of an action while it waits: `CommandBuffered` is TRUE;
`InvocationCounter` counts the runs and `OriginID` names the trigger.

## Ending triggers and actions

Waiting actions and watching trigger functions stay in the robot controller until they are ended.
They occupy an entry of the command register each.

- **`TRIGGER_ONCE`** ends by itself after the first run (`Done`).
- **Negative `EmitterID`**: a trigger with `EmitterID = -8` stops the running actions with
  `ListenerID = 8` – the usual way to end a `TRIGGER_CONTINUOUS` action at a second event (e.g. a
  continuous read that runs from 20 % to 80 % of the path).
- **`DEACTIVATE`**: set `ProcessingMode` of the same instance to `DEACTIVATE` and give a new rising
  edge of `Execute`; the robot removes the command (see
  [Sequences](Concepts-Sequences#ending-a-continuous-or-waiting-command-deactivate)). Use it for
  `TRIGGER_MULTIPLE` actions and trigger functions at the end of a program part.
- Actions and trigger commands in the **sequence** (`TRIGGER_BUFFERED`, `TRIGGER_ABORTING`) are
  removed like every sequence command by [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB) or an `ABORT`; they report
  `CommandAborted`.
- After a lost connection the waiting blocks end with an error; send the actions and trigger
  functions again after the new start-up.

## Rules

- Send the action before the trigger; a trigger without a waiting action only produces a warning
  (`WARN_TRIGGER_EVENT_WITHOUT_ASSOCIATED_ACTION`, `16#7C12`).
- `ListenerID` must not equal the `EmitterID` of the same block, and a trigger based
  `ProcessingMode` needs `ListenerID` > 0.
- Distance triggers in mm do not work for every motion, e.g. axis motions (warning `16#7C13`); use
  percent or time there.
- A trigger with an edge condition does not fire if the signal is already in the new state when
  the watching starts – set `EvaluateStartCondition` of the trigger function if that case counts.
- Actions run in every operation mode and robot state once they are triggered – plan the safety of
  triggered outputs like any other output of the cell. Triggers are **not** safety functions.
- Without a stop condition nothing switches back: an output that an action set stays set after the
  motion. Use a second action with the opposite value, or `TriggerMode_2` of SetTriggerMotion.
- Trigger functions are part of the Extended profile ([MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB): Optional); check
  `RCSupportedFunctions` of your robot. Robots differ in the conditions and modes they support; see
  the vendor pages.
