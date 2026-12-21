## How it works

Reads the **current path speed of the TCP** [mm/s] (`OutCmd.ActualTCPVelocity`). The robot does
not move. Use it to show the speed on an HMI, to check that the robot really slows down in a zone,
or to log cycle data. For the position use {{fb MC_ReadActualPositionFB}}.

- `ToolNo` / `FrameNo` choose the tool whose TCP is measured and the frame the speed refers to
  (`0` = flange / world, default; `1..254` = stored tools / frames). They do not change the active
  tool or frame of the robot. Unlike the position read there is no `-1` ("the current one").
  `ToolNoReturn` / `FrameNoReturn` repeat the numbers used.
- `ProcessingMode` `PARALLEL` (default) reads once at once, also during a motion; `BUFFERED`
  (with `SequenceFlag` `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE`) reads after the motions before it –
  0 if the previous motion ended with a stop.
- `CONTINUOUS`: the robot sends a new value whenever the speed changes; `Valid` stays TRUE. End it
  with `ProcessingMode` `DEACTIVATE` and a new rising edge of `Execute`.

The speed depends on the point that is measured. In the figure the robot first moves linearly, then
turns the tool about its TCP: read with `ToolNo` 1 the speed drops to 0, read with `ToolNo` 0 the
flange still moves.

{{figure fc_tcp_velocity}}

**Triggers.** The block accepts the trigger modes and a `ListenerID`, but the command it sends has
no field for the `ListenerID` (the specification lists the trigger modes, its command layout has no
trigger IDs). A triggered read is therefore executed at once, not when the trigger fires, and
`InvocationCounter` / `OriginID` stay 0. Do not use this block as a trigger action; read the
position with a trigger instead.

<!-- parameters -->

## Examples

<!-- st Speed -->
Speed.ProcessingMode := ProcessingMode.PARALLEL;
Speed.ParCmd.ToolNo := 1;
<!-- done -->
TcpSpeed := Speed.OutCmd.ActualTCPVelocity;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadActualTCPVelocityFB

v = client.execute(MC_ReadActualTCPVelocityFB()).OutCmd.ActualTCPVelocity
print(f"{v:.1f} mm/s")
```

### C++

```cpp
MC_ReadActualTCPVelocityFB v;
client.execute(v);
std::printf("%.1f mm/s\n", v.OutCmd.ActualTCPVelocity);
```

## See also

{{fb MC_ReadActualPositionFB}} · [Motion parameters](Concepts-MotionParameters) · [Sequences](Concepts-Sequences#where-other-commands-go-processingmode)
