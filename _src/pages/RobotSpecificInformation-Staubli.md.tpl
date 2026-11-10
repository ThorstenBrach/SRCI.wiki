# Stäubli

Release state of SRCI (see [Robot vendors](Introduction-RobotVendors)): **Broad release**.

## Experience with this library

The Core profile has been tested successfully with a Stäubli robot and the PLC library
(TwinCAT, EL6631).

## PROFINET configuration

The GSDML offers the telegram as one input and one output module of 256 bytes
(*256 Bytes Input*, *256 Bytes Output*). Link them directly to `RobotInData` / `RobotOutData` and
set both telegram lengths to 256.

## Settings that matter

No information yet.

## Behavior to know

No information yet.

## Tested firmware versions

Results per firmware version of the robot controller: what works, what is refused and with
which error code.

No information yet.

## Your results

Have you used SRCI with a robot of this vendor? Please share what worked and what did not – the
firmware version, the profile the robot reports, the telegram length, refused parameter values
and their error codes – as an [issue in the SRCI repository](https://github.com/ThorstenBrach/SRCI_CLIENT_PLC/issues).
The [JAKA page](RobotSpecificInformation-Jaka) shows what is useful to know.
