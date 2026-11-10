# Yaskawa

Release state of SRCI (see [Robot vendors](Introduction-RobotVendors)): **Broad release**.

## Experience with this library

The Core profile has been tested successfully with a Yaskawa robot and the PLC library
(TwinCAT, EL6631).

## PROFINET configuration

The GSDML offers the telegram as **one module for both directions with 109 DWORDs**
(*Input/Output 109 dwords*). Two points differ from other robots:

- The module data are DWORDs, not bytes. Declare the I/O variables as
  `ARRAY[0..108] OF UDINT` and copy them into the byte arrays of the RobotTask.
- The byte order inside each DWORD has to be swapped – before the RobotTask for the inputs and
  after it for the outputs:

```iecst
// inputs: swap every DWORD, then hand the bytes to the RobotTask
FOR i := 0 TO 108
DO
  InSwapped[i] := SwapUdint(YaskawaIn[i]);
END_FOR
SysDepMemCpy(ADR(RobotIn), ADR(InSwapped), SIZEOF(InSwapped));

// ... command blocks, RobotTask ...

// outputs: take the bytes of the RobotTask and swap every DWORD
SysDepMemCpy(ADR(OutSwapped), ADR(RobotOut), SIZEOF(OutSwapped));
FOR i := 0 TO 108
DO
  YaskawaOut[i] := SwapUdint(OutSwapped[i]);
END_FOR
```

## Settings that matter

| Setting | Value | Why |
|---|---|---|
| Synchronization of work areas | `NO_SYNCHRONIZATION` | not supported by the robot |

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
