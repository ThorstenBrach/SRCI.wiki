## How it works

**Makes the standing robot compliant**: it can be pushed by hand or by a part within a defined space
and stays where it is pushed. Typical uses: let a gripper align itself to a part or a fixture before
it closes, let a part settle into a nest, push the robot aside a little during set-up. Not intended
for collaboration with people.

Related blocks: {{fb MC_FreeDriveFB}} is hand guiding in T1 without limits; {{fb MC_ForceControlFB}}
and {{fb MC_ForceLimitFB}} control or limit a force during a motion.

**Over time:** a command of the sequence like a motion (`AbortingMode`, default `BUFFER`;
`SequenceFlag`, default `PRIMARY_SEQUENCE`). When it is reached in the sequence it becomes `Active`
and stays compliant – it has no end of its own. It ends when {{fb MC_ActivateNextCommandFB}} lets the
robot go on with the next command, or when a following motion is sent with `AbortingMode` `ABORT`.
`OutCmd.SoftMovement` reports a compliant movement of the robot.

The figure shows a typical use: a gripper that stands a little off the part closes and is pushed into
alignment by the part.

{{figure fbb_soft_switch}}

**Parameters:**

- `ReferenceType` / `ReferenceNo`: tool or frame in which the directions are defined (0 = flange
  or WCS). In the tool the directions move with the gripper – usually what you want for aligning.
- `LimitMode` `NO_LIMIT_DEFINED` (default): the directions selected in `CompliantAxes` are compliant
  (bit 0 = X, 1 = Y, 2 = Z, 3 = RX, 4 = RY, 5 = RZ); the robot stops at its mechanical or software
  limits. `LIMIT_DEFINED`: the robot may move along the limits in `VectorData` from where it started
  and stops there.
- Resistance in % of the vendor default, 0 … 200 (100 = default, lower = easier to push):
  `ResistanceForceMode` `RESISTANCE_FORCE_TCP` uses one value `ResistanceForceTCP`,
  `RESISTANCE_FORCE_AXIS` one value per direction in `ResistanceForceAxis[0..5]`. **Set them** – the
  start value 0 means minimum resistance.

**Pitfalls:** not possible together with force control, force limit, hard-stop search, collision
detection or free drive – switch them off first. Set correct tool and load data first, otherwise
the robot may drift without being pushed. Which modes are supported depends on the robot – see the
vendor pages.

<!-- parameters -->

## Examples

<!-- st Soft -->
Soft.ParCmd.ReferenceType := ReferenceType.TOOL;
Soft.ParCmd.CompliantAxes := 2#0000_0011;      // X and Y of the tool
Soft.ParCmd.ResistanceForceTCP := 100.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_ActivateNextCommandFB, MC_SoftSwitchTcpFB

soft = MC_SoftSwitchTcpFB()
soft.ParCmd.CompliantAxes = 0b000011          # compliant in X and Y of the tool
soft.ParCmd.ResistanceForceTCP = 100.0
client.start(soft)                            # active until the next command takes over
# ... close the gripper while the robot yields ...
client.execute(MC_ActivateNextCommandFB())    # end the compliance, go on with the program
```

### C++

```cpp
auto& soft = client.create<MC_SoftSwitchTcpFB>();
soft.ParCmd.CompliantAxes = 0b000011;         // compliant in X and Y of the tool
soft.ParCmd.ResistanceForceTCP = 100.0F;
client.start(soft);                           // active until the next command takes over
// ... close the gripper while the robot yields ...
client.execute<MC_ActivateNextCommandFB>();   // end the compliance, go on with the program
```

## See also

{{fb MC_ActivateNextCommandFB}} · {{fb MC_FreeDriveFB}} · {{fb MC_ForceLimitFB}}
