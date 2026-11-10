# Triggers

A trigger lets the robot controller start a command **at the right moment by itself** – exactly
at a point of the path, when an input changes or when a force limit is reached – without the
delay of a round trip to the PLC.

## Action and trigger function

| | Action | Trigger function |
|---|---|---|
| What | an ordinary command that waits to be triggered, e.g. [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) | a command that watches a condition |
| ID | `ListenerID` > 0 | `EmitterID` > 0 |
| Examples | write outputs, read inputs or positions, start a measurement | [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) (path distance, velocity, time), [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB) (I/O, registers), [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB) (current, force, temperature), [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) (signal from the PLC), [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB) (command error), motion blocks (`EmitterID`: when the motion becomes active) |

When the condition of a trigger function is met, the robot executes every action whose
`ListenerID` equals the `EmitterID` of the trigger. One trigger can start several actions, and one
action can be started by several triggers. `ListenerID = 0` means "no trigger": the command runs
at once as usual.

## A chain of IDs

The blocks are connected only by numbers: the **`EmitterID` of one block is the `ListenerID` of
the next**. A typical chain has three links – the motion, the trigger function that watches it, and
the action:

![trigger_chain](images/figures/trigger_chain.svg)

1. The **motion** gets `EmitterID[0] = 3`. It fires 3 when it becomes active.
2. [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) listens to 3 (`ListenerID = 3`). From that moment it watches the
   path of this motion and fires its own `EmitterID[0] = 8` when the condition is met (here: 30 %
   of the distance).
3. The **action** – [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) with `ListenerID = 8` and a trigger processing
   mode – is executed by the robot controller at that moment.

Because the robot controller does all of it, the output switches exactly at the point of the
path. A PLC that watches the position and switches the output itself would always be one round trip
(a few cycles) late – at 1 m/s that is several millimetres.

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
before the one that fires it starts. `Valve.OutCmd.InvocationCounter` becomes 1 when the output
was switched.

## Processing modes for actions

| `ProcessingMode` | The action ... |
|---|---|
| `TRIGGER_BUFFERED` | is queued in the sequence and runs once when triggered |
| `TRIGGER_ABORTING` | is queued; when triggered it empties the queue before it and runs once |
| `TRIGGER_ONCE` | runs once in parallel when triggered |
| `TRIGGER_CONTINUOUS` | is started by the trigger and then repeated until you deactivate it |
| `TRIGGER_MULTIPLE` | runs every time the trigger fires and stays waiting until you remove it |

Outputs of an action: `InvocationCounter` counts how often it was triggered, `OriginID` tells by
which trigger (the `FollowID` of the trigger function; negative when the trigger stopped it).

## Rules

- Send the action before the trigger; a trigger without a waiting action only produces a warning
  (`WARN_TRIGGER_EVENT_WITHOUT_ASSOCIATED_ACTION`).
- `ListenerID` must not equal the `EmitterID` of the same block, and a trigger based
  `ProcessingMode` needs `ListenerID` > 0.
- Distance triggers in mm do not work for every motion (e.g. axis motions); use percent or time
  there.
- Actions run in every operation mode and robot state once they are triggered – plan the safety of
  triggered outputs like any other output of the cell.
- Trigger functions are part of the Extended profile ([MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB): Optional); check
  `RCSupportedFunctions` of your robot.
- To remove waiting actions, set their `ProcessingMode` to `DEACTIVATE` or stop the sequence with
  [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB).
