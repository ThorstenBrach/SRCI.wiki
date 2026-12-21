## How it works

**Ends the command that the robot is executing in the sequence and lets it go on with the next
command in the buffer at once.** The robot does not reach the target of the ended motion. Typical
uses: a search motion towards a stack of unknown height that ends when a sensor switches, or ending
a command that stays active until something takes over, such as {{fb MC_SoftSwitchTcpFB}}.

{{figure add_activate_next_command}}

**When it acts** – chosen with `ProcessingMode`:

| `ProcessingMode` | `ParCmd.ListenerID` | Effect |
|---|---|---|
| `PARALLEL` (default) | 0 | as soon as the robot receives it – PLC cycle and telegram delay apply |
| `TRIGGER_ONCE` | > 0 | once, when a trigger function fires this ID |
| `TRIGGER_MULTIPLE` | > 0 | every time the trigger fires, until you send the block again with `DEACTIVATE` |

For an exact reaction to a sensor, use a trigger: {{fb MC_SetTriggerRegisterFB}} watches the input
and fires its `EmitterID`; this block listens with the same number as `ListenerID`. The robot
controller then switches to the next command by itself, without a round trip to the PLC. Other
combinations (a trigger mode with `ListenerID` 0, or `PARALLEL` with `ListenerID` > 0) are refused
by the block with an error. `OutCmd.InvocationCounter` counts how often the action was carried out,
`OutCmd.OriginID` tells which trigger started it ([Triggers](Concepts-Triggers)).

**Pitfalls:**

- Send the next command before the trigger can fire (wait for its `CommandBuffered`). What the
  robot does when the buffer is empty is up to the robot controller.
- The ended motion does not report a normal end at its target. Depending on the robot controller
  its block reports `Done` or `CommandAborted` – let your step chain accept both.
- To stop the robot instead of going on, use {{fb MC_GroupStopFB}} or {{fb MC_GroupInterruptFB}}; to
  replace a motion from the PLC, send the new motion with `AbortingMode` = `ABORT`
  ([Sequences](Concepts-Sequences)).

<!-- parameters -->

## Examples

<!-- st Next -->
Next.ProcessingMode    := ProcessingMode.TRIGGER_ONCE;
Next.ParCmd.ListenerID := 7;       // EmitterID of the trigger on the sensor input
<!-- /st -->

### Python

Immediately:

```python
from srci.fb import MC_ActivateNextCommandFB

client.execute(MC_ActivateNextCommandFB())   # the running motion ends, the next one starts
```

Exactly when a sensor switches – a search downwards, then the lift motion behind it:

```python
from srci.fb import MC_ActivateNextCommandFB, MC_SetTriggerRegisterFB
from srci.types import ProcessingMode, TriggerModeIo

nxt = MC_ActivateNextCommandFB()
nxt.ProcessingMode = ProcessingMode.TRIGGER_ONCE
nxt.ParCmd.ListenerID = 7
client.start(nxt)                              # waits in the robot for ID 7

trig = MC_SetTriggerRegisterFB()
trig.ParCmd.TriggerMode = TriggerModeIo.DIGITAL_INPUT_RISING_EDGE
trig.ParCmd.Index, trig.ParCmd.BitIndex = 1, 2
trig.ParCmd.EmitterID = 7
client.start(trig)

client.start(search)                           # motion down to below the expected stack
client.start(lift)                             # buffered behind the search
client.wait_done(nxt, timeout=60.0)            # the sensor has switched
```

### C++

Immediately:

```cpp
client.execute<MC_ActivateNextCommandFB>();  // the running motion ends, the next one starts
```

Exactly when a sensor switches – a search downwards, then the lift motion behind it:

```cpp
auto& next = client.create<MC_ActivateNextCommandFB>();
next.ProcessingMode = ProcessingMode::TRIGGER_ONCE;
next.ParCmd.ListenerID = 7;
client.start(next);                            // waits in the robot for ID 7

auto& trig = client.create<MC_SetTriggerRegisterFB>();
trig.ParCmd.TriggerMode = TriggerModeIo::DIGITAL_INPUT_RISING_EDGE;
trig.ParCmd.Index = 1;
trig.ParCmd.BitIndex = 2;
trig.ParCmd.EmitterID = 7;
client.start(trig);

client.start(search);                          // motion down to below the expected stack
client.start(lift);                            // buffered behind the search
client.wait_done(next, 60.0);                  // the sensor has switched
```

## See also

{{fb MC_SetTriggerRegisterFB}} · {{fb MC_ReactAtTriggerFB}} · {{fb MC_MeasuringInputFB}} · [Triggers](Concepts-Triggers) · [Sequences](Concepts-Sequences)
