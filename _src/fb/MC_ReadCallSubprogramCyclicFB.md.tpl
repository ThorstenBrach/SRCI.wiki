## How it works

**Receives 26 bytes from a running subprogram in every cycle** (`OutCmd.Data`), without a command
and without a handshake – e.g. a measured value, a step number or a state of a robot program started
with {{fb MC_CallSubprogramFB}}.

- `OutCmd.Data` is updated with every telegram while `Enabled` is TRUE. It always shows the latest
  value; a value that the subprogram writes and overwrites between two telegrams is not seen.
- The data travel in the optional cyclic part of the telegram. The robot only sends them if
  `UseCallSubprogram` is set in `ParCfg.Plc.OptionalCyclic` / `ParCfg.Rob.OptionalCyclic` of the
  {{fb MC_RobotTaskFB}} **before the connection is set up**; switching it later needs a new
  initialization. As long as the cyclic area is not active, the block stays `Busy` and does not
  report `Enabled`.
- The meaning of the 26 bytes is defined by you and the subprogram. To know that a value is new,
  let the subprogram count up a byte with each new value.

The figure shows the cyclic data next to the data of the call itself:

{{figure fbb_subprogram_data}}

The opposite direction is {{fb MC_WriteCallSubprogramCyclicFB}}. The final result of a subprogram
(up to 190 bytes) comes in `OutCmd.ReturnData` of {{fb MC_CallSubprogramFB}}.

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

### C++

```cpp
client.program().ParCfg.Rob.OptionalCyclic.UseCallSubprogram = true;  // before connecting
auto& r = client.create<MC_ReadCallSubprogramCyclicFB>();
client.enable(r);
client.call([&] { std::printf("%d\n", r.OutCmd.Data[0]); });
```

## See also

{{fb MC_WriteCallSubprogramCyclicFB}} · {{fb MC_CallSubprogramFB}} · [RobotTask](Concepts-RobotTask)
