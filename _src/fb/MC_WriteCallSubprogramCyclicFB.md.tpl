## How it works

Sends **26 bytes to a running subprogram in every cycle** (`ParCmd.Data`), without commands – e.g.
a correction value or a speed from the PLC.

- While `Enable` is TRUE and `Enabled` is reported, every change of `Data` goes out with the next
  telegram.
- The data travel in the optional cyclic part of the telegram. The robot only sends / accepts them
  if `UseCallSubprogram` is set in `ParCfg.Plc.OptionalCyclic` / `ParCfg.Rob.OptionalCyclic` of the
  {{fb MC_RobotTaskFB}} **before the connection is set up**; switching it later needs a new
  initialization.
- The meaning of the 26 bytes is defined by you and the subprogram ({{fb MC_CallSubprogramFB}}).

<!-- parameters -->

## Examples

<!-- st SubOut -->
<!-- done -->
SubOut.ParCmd.Data[0] := Correction;
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteCallSubprogramCyclicFB

client.program.ParCfg.Plc.OptionalCyclic.UseCallSubprogram = True   # before connecting
w = MC_WriteCallSubprogramCyclicFB()
client.enable(w)
client.set(w.ParCmd, Data=[5] + [0] * 25)
```

## See also

{{fb MC_ReadCallSubprogramCyclicFB}} · {{fb MC_CallSubprogramFB}}
