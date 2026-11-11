> **Bit numbers.** The comments of the members below give bits 13–18 for the last members. The
> library decodes the status word differently (function `DwordToRaStatusWord`): bit 13
> `CollisionDetected`, 14 `RestartRequested`, 15 `Accelerating`, 16 `Decelerating`, 17
> `ConstantVelocity`, bit 18 reserved. The decoder is what counts; see
> [States](Concepts-States#status-word).
