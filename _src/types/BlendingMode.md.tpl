How a motion ends when the next motion is already waiting in the buffer. With `EXACT_STOP` the
robot reaches the target exactly and stops before it starts the next motion. With every other
mode it starts the next motion before it reaches the target and **blends** the corner: the path
leaves the programmed corner, the robot does not stop and the cycle time gets shorter.

{{figure blending}}

The size of the blending zone is set with `BlendingParameter` of the motion block; its meaning
depends on the mode:

| Mode | The robot starts to blend ... | `BlendingParameter[0]` | `BlendingParameter[1]` |
|---|---|---|---|
| `EXACT_STOP` | not at all: it stops at the target | – | – |
| `DEFINED_VELOCITY` | when the path speed has come down to a given share of the speed of the next motion | velocity [% of the next motion] | – |
| `CORNER_DISTANCE` | when it enters a sphere around the target | radius [mm] | – |
| `MAX_CORNER_DEVIATION` | so that the path stays within a distance of the corner | deviation [mm] | – |
| `CORNER_DISTANCE_2R` | with different distances before and after the corner | radius before [mm] | radius after [mm] |
| `RAMP_OVERLAP` | when the braking ramp of this motion overlaps the acceleration ramp of the next one | overlap [% of the shorter ramp] | – |
| `CORNER_DISTANCE_1R` | when it enters a sphere around the target; the end of the blend is chosen by the robot | radius [mm] | – |

- Blending needs a next motion in the buffer. If there is none when the robot reaches the zone,
  it stops at the target as with `EXACT_STOP`.
- Every robot supports `EXACT_STOP` and at least one of the blending modes; which ones is up to
  its vendor. An unsupported mode is answered with an error of the robot controller.
- The exact shape of the blended path is calculated by the robot controller and differs between
  vendors; the parameter only limits it.
- The last motion of a sequence should use `EXACT_STOP`, so that `Done` really means "at the
  target".
- Details and the effect on cycle time: [Motion parameters](Concepts-MotionParameters).
