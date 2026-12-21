# Robot vendors

Which robot vendors offer SRCI, how far their implementation is, and which robots have been
tested with this library. The vendor pages collect what is known about individual robots:
fieldbus configuration, settings and limitations.

The SRCI interface is the same for all vendors, but each robot supports its own set of
[profiles](Concepts-Profiles) and optional parameter values. Unsupported values are refused with an
error (`16#8Exx`, see [Error IDs](Reference-ErrorIDs#optional)), so the vendor pages are the place
to look when a parameter that works on one robot is refused by another.

| Vendor | SRCI Working Group | Release State | Expected Release | Tested with this library |
|---|---|---|---|---|
| [ABB](RobotSpecificInformation-ABB) | **Yes** | 🟡 **In Progress** | ? |  |
| Agile Robotics SE | No | - | - |  |
| Aubo Robotics | No | - | - |  |
| Codian Robotics | No | - | - |  |
| [Comau](RobotSpecificInformation-Comau) | not anymore | not released anymore | unclear situation |  |
| Delta Electronics | No | - | - |  |
| Denso | No | - | - |  |
| Dobot | **Yes** | 🔵 **Limited Release** | - |  |
| Doosan Robotics | **Yes** | - | - |  |
| [Duco](RobotSpecificInformation-Duco) | **Yes** | 🟡 **In Progress** | ? |  |
| Elite Robotics | No | - | - |  |
| [Epson](RobotSpecificInformation-Epson) | **Yes** | 🟢 **Broad Release** | Done |  |
| Estun Robotics | **Yes** | - | - |  |
| [Fairino](RobotSpecificInformation-Fairino) | **Yes** | 🔵 **Limited Release** | Broad Release until end of 2026 |  |
| [Fanuc](RobotSpecificInformation-Fanuc) | **Yes** | 🟡 **In Progress** | Limited Release until end of 2026 | ✅ Core |
| Flexiv | No | - | - |  |
| Franka Emika | No | - | - |  |
| Fruitecore Robotics | No | - | - |  |
| Hanwha | No | - | - |  |
| [Huayan Robotics (Han's)](RobotSpecificInformation-HuayanRobots) | **Yes** | 🟡 **In Progress** | ? |  |
| Hyundai Robotics | **Yes** | - | - |  |
| Igus | No | - | - |  |
| [iNextBot](RobotSpecificInformation-iNextBot) | **Yes** | 🟡 **In Progress** | ? |  |
| Inovance | **Yes** | - | - |  |
| [Jaka Robotics](RobotSpecificInformation-Jaka) | **Yes** | 🟢 **Broad Release** | Done | ✅ Core – [details](RobotSpecificInformation-Jaka) |
| Kassow Robotics | No | - | - |  |
| [Kawasaki Robotics](RobotSpecificInformation-Kawasaki) | **Yes** | 🟢 **Broad Release** | Done |  |
| Kinova | No | - | - |  |
| [KUKA](RobotSpecificInformation-Kuka) | **Yes** | 🟢 **Broad Release** | Done | ✅ Core |
| Mecademic | No | - | - |  |
| [Mitsubishi Electric](RobotSpecificInformation-Mitsubishi) | **Yes** | 🟡 **In Progress** | ? |  |
| Nachi | **Yes** | - | - |  |
| Neura Robotics | **Yes** | - | - |  |
| Omron | No | - | - |  |
| Panasonic | No | - | - |  |
| Rainbow Robotics | No | - | - |  |
| Rethink Robotics | No | - | - |  |
| RobCo | **Yes** | - | - |  |
| Rokae Robotics | No | - | - |  |
| Saisun | No | - | - |  |
| SEW Eurodrive | **Yes** | - | - |  |
| Spinbotics | No | - | - |  |
| [Stäubli](RobotSpecificInformation-Staubli) | **Yes** | 🟢 **Broad Release** | Done | ✅ Core |
| [TM Robot](RobotSpecificInformation-TechmanRobot) | **Yes** | 🟡 **In Progress** | Broad Release until end of 2026 |  |
| Ufactory | No | - | - |  |
| [Universal Robots](RobotSpecificInformation-UniversalRobots) | **Yes** | 🟢 **Broad Release** | Done |  |
| Yamaha | **Yes** | - | - |  |
| [Yaskawa](RobotSpecificInformation-Yaskawa) | **Yes** | 🟢 **Broad Release** | Done | ✅ Core |

> [!NOTE]
> The release states come from the SRCI website and other sources and may be out of date; there is
> no guarantee that they are complete or correct. *Tested with this library* means that the Core
> profile has been run with the PLC library, the Python client or the C++ client.

Your experience with a robot helps others: please report it as an
[issue in the SRCI repository](https://github.com/ThorstenBrach/SRCI_CLIENT_PLC/issues).
