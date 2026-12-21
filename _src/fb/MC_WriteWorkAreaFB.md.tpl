## How it works

**Writes the definition of work area `WorkAreaNo` to the robot** (`ParCmd.WorkAreaData`). A work
area is a space that the robot controller watches: either the TCP must stay inside it, or it must
not enter it. Writing does not switch the monitoring on – activate the area afterwards with
{{fb MC_ActivateWorkAreaFB}} and watch it with {{fb MC_MonitorWorkAreaFB}}.

Typical uses: keep the robot away from a station while an operator loads it, keep it inside its
cell, block the space of a second machine.

> [!IMPORTANT]
> Work areas are **not a safety function**. For the protection of people use the safety functions
> of the robot or a safety PLC.

{{figure add_work_area_reaction}}

**The definition** (`RobotWorkAreaData`) – only the fields of the chosen `AreaType` are used:

- `AreaType`: `BOX`, `CYLINDER`, `SPHERE` or `AXES` (limits of the joints). **Set it** – the start
  value in the library is `AXES`.
- Body (`BOX`, `CYLINDER`, `SPHERE`): `FrameNo` is the frame, `ZeroPointX/Y/Z` the reference point
  in it. `DefinitionMode` `Center` – the reference point is the middle of the body; `Face` – it lies
  on a face of the body. `X`, `Y`, `Z` with `.LowerLimit` / `.UpperLimit` give the extent in the
  negative and positive direction from the reference point [mm]; `Radius` [mm] for cylinder and
  sphere.
- `AXES`: `J1Limit` … `J6Limit`, `E1Limit` … `E6Limit` with `.LowerLimit` / `.UpperLimit`; 0 / 0 means
  no limit for this joint.
- `AreaMode`: FALSE (default) – the robot must not leave the area; TRUE – it must not enter it.
- `ReactionMode` on a violation: `NO_REACTION` (default, only reported), `ABORT` (the robot stops,
  error, the sequence buffer is emptied), `INTERRUPT` (the robot pauses; {{fb MC_GroupContinueFB}}
  goes on).
- `ActiveModification`: FALSE (default) – an active work area cannot be overwritten; deactivate it
  first. TRUE allows changing it while it is active.

**Over time:** an Execute block. `ProcessingMode` `PARALLEL` (start value) writes it at once;
`BUFFERED` writes it at its place in the primary sequence, after the motions before it. `WorkAreaNo` must not be
higher than the highest work area number the robot reports (`HighestWorkAreaIndex`) and the size of
the work area array of the library; otherwise the block reports an error. Work areas may overlap.
If work area synchronization is switched on, the RobotTask keeps the PLC copy and the robot equal
([RobotTask](Concepts-RobotTask)).

<!-- parameters -->

## Examples

<!-- st WriteArea -->
WriteArea.ParCmd.WorkAreaNo := 1;
WriteArea.ParCmd.WorkAreaData := TableArea;
<!-- /st -->

### Python

A box above the table that the robot must not enter; on entry it pauses:

```python
from srci.fb import MC_WriteWorkAreaFB
from srci.types import AreaType, WorkAreaReactionMode

wr = MC_WriteWorkAreaFB()
wr.ParCmd.WorkAreaNo = 1
a = wr.ParCmd.WorkAreaData
a.AreaType = AreaType.BOX
a.AreaMode = True                                   # must not enter
a.ReactionMode = WorkAreaReactionMode.INTERRUPT
a.ZeroPointX, a.ZeroPointY, a.ZeroPointZ = 500.0, 0.0, 300.0    # middle of the box (DefinitionMode Center)
a.X.LowerLimit, a.X.UpperLimit = 300.0, 300.0
a.Y.LowerLimit, a.Y.UpperLimit = 400.0, 400.0
a.Z.LowerLimit, a.Z.UpperLimit = 300.0, 300.0
client.execute(wr)
```

### C++

```cpp
MC_WriteWorkAreaFB wr;
wr.ParCmd.WorkAreaNo = 1;
auto& a = wr.ParCmd.WorkAreaData;
a.AreaType = AreaType::BOX;
a.AreaMode = true;                                  // must not enter
a.ReactionMode = WorkAreaReactionMode::INTERRUPT;
a.ZeroPointX = 500.0F;                              // middle of the box (DefinitionMode Center)
a.ZeroPointY = 0.0F;
a.ZeroPointZ = 300.0F;
a.X.LowerLimit = a.X.UpperLimit = 300.0F;
a.Y.LowerLimit = a.Y.UpperLimit = 400.0F;
a.Z.LowerLimit = a.Z.UpperLimit = 300.0F;
client.execute(wr);
```

## See also

{{fb MC_ActivateWorkAreaFB}} · {{fb MC_MonitorWorkAreaFB}} · {{fb MC_ReadWorkAreaFB}} · [RobotTask](Concepts-RobotTask)
