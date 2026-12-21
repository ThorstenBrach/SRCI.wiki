# Profiles

Not every robot can do everything. The SRCI specification therefore groups the functions into
**profiles**. A robot vendor states which profile its interpreter supports, and the robot reports
at every start-up which functions it really offers. The library uses this list to refuse commands
that the robot cannot execute, before anything is sent.

## Three profiles

| Profile | Meaning | Functions |
|---|---|---|
| **Core** | The minimum every SRCI robot supports: initialization, enabling, the basic motions (axes, direct, linear), jogging, stopping, interrupting and continuing, reading and writing tools, frames, loads and dynamics, messages and server logs. A program that uses only Core functions runs on every SRCI robot. | 33 |
| **Extended** | Everything of Core plus relative, offset and circular motions, cam motions, digital I/O and registers, triggers and wait times, system variables, kinematic calculations, `ShiftPosition` and subprograms. | 37 |
| **Optional** | Single functions a vendor may offer in addition: work areas, approach / depart and pick-and-place motions, hard-stop search, conveyor tracking, force control, splines, superimposed motions, analog I/O, measuring inputs, brake test, free drive, safe referencing and more. | 50 |

The profiles build on each other: an *Extended* robot also offers all of Core. *Optional* functions
are chosen one by one - a robot can offer, for example, Core plus work areas and force control.
The full lists are at the [end of this page](#core).

A robot that claims a profile does not necessarily offer **every parameter value** of its
functions. Within a supported function, single parameters or values can be optional (column *M/O*
of the parameter tables on the block pages); the robot refuses those with an error of the range
`16#8Exx`, for example `16#8E05` (blending mode not supported) or `16#8E10` (TurnMode not
supported).

## How the library knows what the robot can do

During the start-up the RobotTask runs {{fb MC_ReadRobotDataFB}}. Its answer contains, besides
vendor, firmware and axes, a bit list with one bit per function: `RCSupportedFunctions`
({{type RCSupportedFunctions}}). The library keeps it in
`AxesGroup.State.RobotData.RCSupportedFunctions` and copies it to
`UserData.RCSupportedFunctions` in every cycle.

{{figure ca_profile_check}}

- **Before** the robot data are read, only the three functions of the start-up itself are marked
  as supported: `ReadRobotData`, `ExchangeConfiguration` and `ReadMessages`. All other blocks end
  with `ERR_COMMANDS_NOT_ENABLED` anyway until the RobotTask is `Initialized`.
- **After** `Initialized`, the list is fixed until the next start-up. If the robot is
  reconfigured or gets a new firmware, restart the RobotTask (`Enable` FALSE → TRUE) to read it
  again.

## What happens when a function is not supported

Every block checks its bit at the rising edge of `Execute` or `Enable`, before it builds its
command:

| Bit | Reaction of the block |
|---|---|
| TRUE | the command is entered and sent; the robot decides about the parameters |
| FALSE | `Error` = TRUE, `ErrorID` = `5` (`ERR_FUNCTION_NOT_SUPPORTED`), `ErrorAddTxt` = block type and `Name`. Nothing is sent, the robot does not notice anything. A `CMD` message goes to the [message buffer](Concepts-Diagnostics#the-message-buffer) |

The check is a protection for your program: a command the robot does not know would otherwise be
refused by the robot after a round trip, or - with a faulty robot - behave in an undefined way.

A few blocks have no bit in the list and are always sent:

| Block | Why |
|---|---|
| {{fb MC_ReadRobotDataFB}}, {{fb MC_ExchangeConfigurationFB}}, {{fb MC_ReadMessagesFB}} | part of the start-up, every robot must offer them |
| {{fb MC_CreateServerLogFB}}, {{fb MC_ReadServerLogFB}} | Core functions without a bit; the robot answers with an error if it does not support them |
| {{fb MC_SafeReferencingFB}}, {{fb MC_ReadSafeReferencePositionFB}} | newer optional functions without a bit; the robot decides |

The [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) itself is not a command and has no bit.

## Checking a robot

Before you plan a cell, find out what the robot offers:

1. **Vendor page.** The page of your robot under *Robot vendors* lists the profile, the functions
   and the known limits that were found in practice.
2. **Read the list.** Connect the robot, wait for `Initialized`, and look at
   `UserData.RCSupportedFunctions` in the online view, or list it in Python:

   ```python
   client.wait_initialized(timeout=15.0)
   f = client.program.axes_group.State.RobotData.RCSupportedFunctions
   names = [x.name for x in type(f)._IEC_FIELDS_ if not x.name.startswith(("Byte", "Reserved"))]
   print("supported:    ", [n for n in names if getattr(f, n)])
   print("not supported:", [n for n in names if not getattr(f, n)])
   ```

   In C++ look at the bits you need:

   ```cpp
   client.wait_initialized(15.0);
   const auto& f = client.program().axes_group.State.RobotData.RCSupportedFunctions;
   std::printf("MoveCircularAbsolute: %s\n", f.MoveCircularAbsolute ? "yes" : "no");
   std::printf("WriteDigitalOutputs:  %s\n", f.WriteDigitalOutputs ? "yes" : "no");
   ```

3. **Compare with the profile tables** below: a robot with the Core profile must have all Core
   bits set (the start-up functions and the server logs have no bit).
4. **Try the parameter values you need.** A supported function can still refuse single values
   (`16#8Exx`). Test the blending modes, `TurnMode`, dynamics values and so on that your program
   uses, once, before you rely on them.

Robots differ, also between firmware versions of one vendor. Some firmware versions report too
few bits, or none at all, although the robot executes the commands; the library then refuses
these commands. The page of the robot describes such cases and how to deal with them.

## Programs for several robot types

If one PLC program shall run with different robots, ask the list before you use a function that
is not in Core, and choose an alternative:

```iecst
// circle if the robot offers it, otherwise two linear motions
IF AxesGroup.State.RobotData.RCSupportedFunctions.MoveCircularAbsolute THEN
  Step := 100;   // MC_MoveCircularAbsoluteFB
ELSE
  Step := 200;   // two MC_MoveLinearAbsoluteFB
END_IF
```

```python
if client.program.user_data.RCSupportedFunctions.MoveCircularAbsolute:
    ...   # MC_MoveCircularAbsoluteFB
else:
    ...   # two MC_MoveLinearAbsoluteFB
```

```cpp
if (client.program().user_data.RCSupportedFunctions.MoveCircularAbsolute) {
    // MC_MoveCircularAbsoluteFB
} else {
    // two MC_MoveLinearAbsoluteFB
}
```

Do this after `Initialized`; before, the bits are still FALSE.

## Typical mistakes

| Mistake | Effect | Remedy |
|---|---|---|
| evaluating `RCSupportedFunctions` before `Initialized` | all functions seem unsupported | wait for `Initialized` |
| assuming that a supported function accepts every value | the robot refuses with `16#8Exx` | test the values you need; see the vendor page |
| a program written for one robot is used on another | `ERR_FUNCTION_NOT_SUPPORTED` (5) in the middle of the cycle | stay with Core functions, or check the bits as shown above |
| reading `ERR_FUNCTION_NOT_SUPPORTED` as a robot error | searching on the robot side | the library refused the command; nothing reached the robot |

## Functions per profile

The tables list every function of the specification, the block of the library that implements it,
and what it does. Functions marked *not in the library yet* have no block so far.

{{profiles}}
