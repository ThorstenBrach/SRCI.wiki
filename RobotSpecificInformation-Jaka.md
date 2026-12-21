# JAKA

Results with a **JAKA MiniCobo** on PROFINET, tested with the PLC library (TwinCAT) and with the
Python and the C++ client behind a TwinCAT bridge. Other JAKA robots and firmware versions may behave
differently – please report your results.

## Tested setup

| | |
|---|---|
| Robot | JAKA MiniCobo |
| Controller firmware | 1.7.1 (tested with 1.7.1_46) and 3.3.15 (see [Firmware 3.3.15](#firmware-3315)) |
| SRCI version of the robot | 1.1 |
| Profile | Core: with 1.7.1 the robot reports exactly the 28 functions of the Core profile, nothing beyond; with 3.3.15 it reports none (see below) |
| Fieldbus | PROFINET, EL6631 in TwinCAT, PROFINET cycle 8 ms, PLC task 10 ms |
| Telegram | 256 bytes in each direction |

> [!WARNING]
> An automatic update of the controller to 1.7.2 broke the PROFINET communication: the inputs of
> the PLC stayed 0. Going back to 1.7.1 solved it. Check the firmware before you start.

## PROFINET configuration

The GSDML of the robot offers the SRCI telegram as two modules of 256 bytes:

| Slot | Module | Link to |
|---|---|---|
| 11 | `SRCI_256_R2P` (robot to PLC) | `RobotInData` |
| 12 | `SRCI_256_P2R` (PLC to robot) | `RobotOutData` |

Set `ParCfg.Com.TelegramLengthPlcToRob` and `TelegramLengthRobToPlc` to 256.

## Settings that matter

| Setting | Value | Why |
|---|---|---|
| `ParCfg.Com.LifeSignTimeOut` | **500 ms** | after a rejected command the robot sends no LifeSign for about 200 ms; while the robot moves (e.g. jogging) the LifeSign pauses up to about 150 ms (firmware 3.3.15); with 100 ms the connection was lost |
| `ParCfg.Rob.Parameter.WaitAtBlendingZone` | FALSE | required by this robot |
| Synchronization of user data | off | needs functions outside the Core profile (e.g. reading work areas) |
| `TurnMode` | `FREE` | `USE_TURN_NUMBER` and `SAME` are refused (`16#8E10`) |
| `ConfigMode` | `SAME` or `FREE` | `USE_CONFIG` is refused (`16#8E09`) |
| `BlendingMode` | `MAX_CORNER_DEVIATION` | the only mode the robot accepts, for linear and joint motions; all others are refused (`16#8E05`) |

With these settings a rectangle of linear motions (150 × 150 mm, 50 % velocity) runs visibly
blended with 50 mm corner deviation.

## Behavior to know

- **A rejected command switches the drives off.** If the robot refuses a command (e.g. an
  unsupported parameter), it reports a pending error, switches the drives off and
  [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) goes to `Error`. Acknowledge with [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB) and enable
  again.
- **Pending error at start.** If an error is still pending, e.g. from the last connection,
  EnableRobot is refused with `16#8C04`. Always run GroupReset before EnableRobot.
- **After GroupStop** the next motion runs only after a GroupReset. Use a current version of the
  library: older versions reset the FastStop counter in GroupReset, which left the following
  motions interrupted.
- **Message codes.** The error code in the messages of the robot (read by
  [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB)) appears with swapped byte order (e.g. `16#A8000000`).

## Python

The SRCI_CLIENT_PY repository contains an example for this robot behind a TwinCAT bridge:
[examples/jaka_minicobo](https://github.com/ThorstenBrach/SRCI_CLIENT_PY/tree/main/examples/jaka_minicobo).
It reads all data without moving (`info`), moves one joint a few degrees and back (`move`) and
probes the supported modes (`blending`).

```python
client = SrciClient(TcpTransport("192.168.2.10", 5000, 256, 256))
client.program.ParCfg.Com.LifeSignTimeOut = 500
client.program.ParCfg.Rob.Parameter.WaitAtBlendingZone = False
client.wait_initialized(timeout=15.0)
client.execute(MC_GroupResetFB())          # always before EnableRobot
```

## C++

The SRCI_CLIENT_CPP repository contains the same example:
[examples/jaka_minicobo](https://github.com/ThorstenBrach/SRCI_CLIENT_CPP/tree/main/examples/jaka_minicobo),
with the additional command `tour` (linear and joint moves). With firmware 3.3.15 start it with
`--force-core`, because the robot reports no supported functions, and in T1 External with
`--hold-to-run` (see below). Tested in December 2026 with firmware 3.3.15 in T1 External: `info`,
`move` and `tour`.

```cpp
TcpTransport transport("192.168.2.10", 5000, 256, 256);
SrciClient client(transport);
client.program().ParCfg.Com.LifeSignTimeOut = 500;
client.program().ParCfg.Rob.Parameter.WaitAtBlendingZone = false;
client.wait_initialized(15.0);
client.execute<MC_GroupResetFB>();         // always before EnableRobot
```

## Tested firmware versions

Results per firmware version of the robot controller: what works, what is refused and with
which error code.

### Firmware 3.3.15

Results of a test run with firmware 3.3.15 (November 2026, T1 External and Automatic External).
Motions, jogging, GroupStop, GroupInterrupt, GroupContinue, ReturnToPrimary, sequences and the data
commands work.

- **External control.** Switch the robot to Automatic first, then the control source can be set to
  external. Otherwise commands are refused with `16#0070`.
- **RCSupportedFunctions** are all 0 (also `RCSerialNumber` and `RobotID` keep their default
  values), so the client refuses the commands. The commands work when the check of the client is
  skipped: in the HMI with the connection option *Force Core functions*. Reported to JAKA
  (November 2026).
- **Power on first.** Until the drives were switched on once, the controller reports all joint
  positions as 0.
- **T1 External: HoldToRun.** Every buffered command, also a data command, waits for the rising
  edge of `HoldToRun` of [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB). The robot
  reports the waiting command only as `CommandInterrupted` (info `16#6F01`), not as
  `CommandBuffered`: set `HoldToRun` on either of them.
- **GroupContinue** is refused in a manual mode (`16#8C10`).
- **ReturnToPrimary** works when GroupJog changes to the secondary sequence itself. After an own
  SetSequence to the secondary sequence it stays `BUFFERED`.
- **ReturnToPrimary with `END_POSITION`** ended with `16#6C03` and the power off. Afterwards motions
  went to wrong positions and reported Done too early, until the controller was restarted.
- **Not supported:** DecelerationRate and JerkRate (`16#8E03`, `16#8E04`), Rx, Ry, Rz of a load
  (`16#8E36`), `WaitAtBlendingZone` TRUE (`16#8E21`), operation mode T2 external (`16#8E12`). `TurnMode` only `FREE`, `BlendingMode` only 0
  and 4, `OriMode` only `LINEAR_INTERPOLATED` (others `16#8E08`). Blending needs `MOVEJ_MOVEL_BLEND=1` and `MOVEJ_MOVEJ_BLEND=1` in `usersetting.ini`.
- **Brakes.** At every power off the arm sinks into the brakes, about 6 mm at the tool in our
  position. It adds up if the robot is switched on and off without moving back.
- **EnableRobot right after a disable** can be refused with `16#8F12`: wait a moment.
- **Dynamics.** `VelocityReference` 900 is refused with `16#0019` (not an SRCI code);
  `VelocityRate` 200 % is accepted.
- **Write software limits during a motion** is answered with `16#F003` (not an SRCI code).
- **Jog:** an undefined jog mode is not refused.
- **Jog timing** (measured with TwinCAT Scope, PROFINET and PLC cycle 8 ms, JOG_FRAME): GroupJog is
  `Enabled` about 200 ms after the start; the robot moves about 250 ms later. A tap shorter than about
  200 ms moves nothing. After the jog bits are reset and GroupJog is disabled, the robot still
  accelerates for about 100 ms and stops only about 0.5 s later: 75 mm at 50 % jog override, 25 mm at
  20 %. Use a low jog override for positioning. To be clarified with JAKA how the jog is stopped.
- **ChangeSpeedOverride** has no effect on GroupJog (JAKA SRCI manual); set the speed with the
  `Override` of GroupJog.
- **Cyclic data rate.** The robot writes new cyclic data (LifeSign, positions of
  ReadActualPositionCyclic) every 16–24 ms at standstill and about every 40 ms while it moves, with
  gaps of 96–104 ms and up to 152 ms when a jog ends. The positions therefore change in steps. A
  `LifeSignTimeOut` of 100 ms leads to a LifeSign timeout (`16#80A5`) right after jogging – use
  500 ms (see [Settings that matter](#settings-that-matter)). To be clarified with JAKA.
- **After a restart of the PLC** the robot kept sending the telegram state `INITIALIZED` with a frozen
  LifeSign and did not react to `RESET`; only a restart of the robot controller helped. To be clarified
  with JAKA.

## Your results

Have you used SRCI with a robot of this vendor? Please share what worked and what did not – the
firmware version, the profile the robot reports, the telegram length, refused parameter values
and their error codes – as an [issue in the SRCI repository](https://github.com/ThorstenBrach/SRCI_CLIENT_PLC/issues).
