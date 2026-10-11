## How it works

Makes the standing robot **compliant**: it can be pushed by hand or by a part within a defined space
and stays where it is pushed – e.g. to let a gripper align itself to a part. Not intended for
collaboration with people.

- `ReferenceType` / `ReferenceNo`: tool or frame in which the compliance is defined.
- `LimitMode` `NO_LIMIT_DEFINED`: the axes in `CompliantAxes` (bits X, Y, Z, RX, RY, RZ) are
  compliant. `LIMIT_DEFINED`: the robot may move by up to `VectorData` from where it started.
- Resistance in % of the vendor default (100 = default, 0 … 200): for the TCP (`ResistanceForceTCP`)
  or per axis (`ResistanceForceAxis`, chosen with `ResistanceForceMode`). Set them – the start value 0
  means minimum resistance.
- It is a motion command: `Active` while compliant, `OutCmd.SoftMovement` while it is pushed. It ends
  with {{fb MC_ActivateNextCommandFB}} or a following motion with `ABORT`.
- Not possible together with force control, force limit, hard-stop search, collision detection or
  free drive.

<!-- parameters -->

## Examples

<!-- st Soft -->
Soft.ParCmd.CompliantAxes := 2#0000_0011;      // X and Y
Soft.ParCmd.ResistanceForceTCP := 100.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_SoftSwitchTcpFB

soft = MC_SoftSwitchTcpFB()
soft.ParCmd.CompliantAxes = 0b000011          # compliant in X and Y of the tool
soft.ParCmd.ResistanceForceTCP = 100.0
client.start(soft)                            # active until the next command takes over
```

## See also

{{fb MC_ActivateNextCommandFB}} · {{fb MC_FreeDriveFB}}
