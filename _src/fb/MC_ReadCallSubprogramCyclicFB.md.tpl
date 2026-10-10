## How it works

Receives **26 bytes from a running subprogram in every cycle** (`OutCmd.Data`), without commands –
e.g. a measured value or a state of the robot program.

- `OutCmd.Data` is valid while `Enabled` is TRUE.
- The data travel in the optional cyclic part of the telegram. The robot only sends / accepts them
  if `UseCallSubprogram` is set in `ParCfg.Plc.OptionalCyclic` / `ParCfg.Rob.OptionalCyclic` of the
  {{fb MC_RobotTaskFB}} **before the connection is set up**; switching it later needs a new
  initialization.
- The meaning of the 26 bytes is defined by you and the subprogram ({{fb MC_CallSubprogramFB}}).

<!-- parameters -->

## Examples

<!-- st SubIn -->
<!-- done -->
Measured := SubIn.OutCmd.Data[0];
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadCallSubprogramCyclicFB

client.program.ParCfg.Rob.OptionalCyclic.UseCallSubprogram = True   # before connecting
r = MC_ReadCallSubprogramCyclicFB()
client.enable(r)
print(r.OutCmd.Data[0])
```

## See also

{{fb MC_WriteCallSubprogramCyclicFB}} · {{fb MC_CallSubprogramFB}}
