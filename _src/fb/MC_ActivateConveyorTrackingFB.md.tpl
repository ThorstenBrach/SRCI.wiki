## How it works

Switches on **conveyor tracking** for conveyor `ConveyorNo` while `Enable` is TRUE. From then on the
robot controller follows the travel of the belt; the robot itself does not move yet. Keep the
block enabled as long as parts are tracked – disabling it ends the tracking of this conveyor.

Conveyor tracking is a chain of four blocks:

1. {{fb MC_ConfigureConveyorFB}} – where the belt is and where the zones are (or configure it on
   the robot controller).
2. **MC_ActivateConveyorTrackingFB** – this block: the robot counts the belt travel.
3. {{fb MC_RedefineTrackingPosFB}} – a part is detected: a user frame is put on the part and moves
   with the belt from then on.
4. {{fb MC_SyncToConveyorFB}} – the robot catches up with the part; motions in that frame are
   relative to the moving part.

{{figure calc_conveyor_tracking}}

The belt travel comes from an encoder (`ConnectionMode`):

- `RC_CONNECTED` (default): the encoder is wired to the robot controller.
  `OutCmd.RCEncoderValue` shows the travel since the activation.
- `PLC_CONNECTED`: the encoder is read by the PLC. Write the current value to
  `ParCmd.PLCEncoderValue` in every cycle; while the block is enabled, every change is sent to the
  robot controller (`ParameterAccepted` confirms it). A frozen value means a standing belt for the
  robot.

Behaviour: an Enable block (see [Function block behavior](Concepts-FunctionBlockBehavior)).
`Enabled` follows `OutCmd.TrackingStatus.ConveyorTrackingEnabled`; `Valid` is TRUE while the
outputs carry current values. `OutCmd.TrackingStatus` shows the phases of the tracking: waiting for
synchronization, synchronizing, synchronous, desynchronizing, sync-out zone entered and left – the
same status for all parts of this conveyor.

Points to watch:

- Each robot supports at least one of the two connection modes, not necessarily both – see the
  vendor pages.
- With `PLC_CONNECTED` the delay between the encoder and the robot (bus, PLC cycle) becomes a
  position error at the part. Keep the PLC cycle short and constant.

<!-- parameters -->

## Examples

<!-- st Track -->
Track.ParCmd.ConveyorNo := 1;
<!-- done -->
Synchronous := Track.OutCmd.TrackingStatus.Synchronous;
<!-- /st -->

### Python

```python
from srci.fb import MC_ActivateConveyorTrackingFB
from srci.types import ConnectionMode

track = MC_ActivateConveyorTrackingFB()
track.ParCmd.ConveyorNo = 1
track.ParCmd.ConnectionMode = ConnectionMode.RC_CONNECTED
client.enable(track)
# ... parts are tracked ...
client.disable(track)
```

### C++

```cpp
auto& track = client.create<MC_ActivateConveyorTrackingFB>();
track.ParCmd.ConveyorNo = 1;
track.ParCmd.ConnectionMode = ConnectionMode::RC_CONNECTED;
client.enable(track);
// ... parts are tracked ...
client.disable(track);
```

## See also

{{fb MC_ConfigureConveyorFB}} · {{fb MC_RedefineTrackingPosFB}} · {{fb MC_SyncToConveyorFB}}
