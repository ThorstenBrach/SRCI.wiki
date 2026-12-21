## How it works

**Sends 26 bytes to a running subprogram in every cycle** (`ParCmd.Data`), without a command and
without a handshake – e.g. a correction value, a speed factor or a "go on" bit from the PLC to a
robot program started with {{fb MC_CallSubprogramFB}}.

- While `Enable` is TRUE and `Enabled` is reported, the current content of `Data` goes out with
  every telegram. The subprogram reads the latest value; it does not see every single change.
- The data travel in the optional cyclic part of the telegram. The robot only accepts them if
  `UseCallSubprogram` is set in `ParCfg.Plc.OptionalCyclic` / `ParCfg.Rob.OptionalCyclic` of the
  {{fb MC_RobotTaskFB}} **before the connection is set up**; switching it later needs a new
  initialization. (The block itself sets the PLC-side flag while `Enable` is TRUE, but that also only
  takes effect with the next initialization.) As long as the cyclic area is not active, the block
  stays `Busy` and does not report `Enabled`.
- The meaning of the 26 bytes is defined by you and the subprogram. If several bytes belong
  together (e.g. a REAL), write them in the same cycle; if the subprogram must react to each new
  value once, add a counter byte that the subprogram compares.

The figure shows the cyclic data next to the data of the call itself:

{{figure fbb_subprogram_data}}

The opposite direction is {{fb MC_ReadCallSubprogramCyclicFB}}. For parameters of a single call
(up to 190 bytes) use `ParCmd.Data` of {{fb MC_CallSubprogramFB}}.

<!-- parameters -->

## Examples

<!-- st SubOut -->
<!-- done -->
SubOut.ParCmd.Data[0] := Correction;
SubOut.ParCmd.Data[1] := Counter;      // the subprogram reacts when it changes
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteCallSubprogramCyclicFB

client.program.ParCfg.Plc.OptionalCyclic.UseCallSubprogram = True   # before connecting
w = MC_WriteCallSubprogramCyclicFB()
client.enable(w)
client.set(w.ParCmd, Data=[5] + [0] * 25)
```

### C++

```cpp
client.program().ParCfg.Plc.OptionalCyclic.UseCallSubprogram = true;  // before connecting
auto& w = client.create<MC_WriteCallSubprogramCyclicFB>();
client.enable(w);
client.call([&] { w.ParCmd.Data[0] = 5; });
```

## See also

{{fb MC_ReadCallSubprogramCyclicFB}} · {{fb MC_CallSubprogramFB}} · [RobotTask](Concepts-RobotTask)
