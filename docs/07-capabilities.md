# SDK capabilities and data consumers

The Swift capability factory is at `0x100B45768`. The names below were checked against Swift metadata for the objects created by the factory branches. The “MyTechno” column describes only whether app code passes the corresponding ID during identified initialization or later execution. Data collection may also require app state, a delegate, system permissions, or configuration.

| ID | Capability | MyTechno | Statically confirmed path |
|---:|---|---|---|
| 0 | BatteryStatus | Startup and default set | Monitors battery state through `UIDevice` and notifications. The model reaches the delegate at `0x100B330B4`. |
| 1 | Cellular | Startup | Reads CoreTelephony data and forms a separate packet at `0x100B28E20`. |
| 2 | Call | Passed at startup | Factory branch 2 returns without creating an object. The effect of this call in other subsystems is unknown. |
| 3 | Passcode | Startup and default set | Checks LocalAuthentication policy availability and passes the result through `0x100B2A7A0`. A capability check does not imply interactive authentication. |
| 4 | WebView | Startup and additional calls | Initializes `WebViewCapability`, depends on `SwizzleCapability`, and exposes a separate WebView registration API. The path to cookies and JavaScript execution is described in the [WebView analysis](09-webview-behavior.md#webview-initialization-of-the-sdks-browser-component). |
| 5 | Network | Startup | Collects network indicators, including a CaptiveNetwork API call, and forms a packet at `0x100B3C93C`. |
| 6 | Motion | Enabled in an additional path | Registers CoreMotion updates. Handler `0x100B3B638` forms a packet. |
| 7 | Swizzle | Startup | Objective-C runtime integration, including method replacement at `0x100B655DC`. |
| 8 | Location | Startup | Has a CoreLocation manager and permission, update, foreground, background, and timer handlers. Branch `0x100B4EDEC` reaches the delegate. On-device coordinate collection was not observed. |
| 9 | Audio | Startup | Uses `AVAudioSession` and notifications. A packet delegate call exists at `0x100B3DB38`. Audio-session state monitoring does not establish microphone recording. |
| 10 | CloudIdentifier | Startup | Handles external state changes and stored values. `0x100B38A90` calls the shared packet delegate. |
| 11 | DeviceStatus | Startup | Observes app and device state. Data passes through `0x100B416D4`. |
| 12 | Capture | Startup | Screenshot and capture-state notifications converge at `0x100B3C4CC` and create a packet. |
| 13 | Apps | Startup | Reads `LSApplicationQueriesSchemes` from the main bundle (`0x100B278B4`), collects positive `canOpenURL` results (`0x100B27354`), and forms a packet at `0x100B276C8`. See the [comparison with app antifraud](08-mytechno-antifraud.md#two-independent-url-scheme-checks). |
| 14 | Proxy | Startup | Reads system configuration through CFNetwork and forms a separate packet at `0x100B55CC4`. |
| 15 | Keyboard | Startup | Subscribes to UI notifications, including UIText notifications, and calls the delegate from `0x100B51818`. The model contains keyboard settings and current mode. See the [keyboard analysis](09-webview-behavior.md#keyboard-configuration-and-input-mode-changes). |
| 16 | Behavior | Enabled in an additional path | Observes events and builds a model at `0x100B59FD4`. Touch, view-state, and editing-event models are covered in the [behavior analysis](09-webview-behavior.md#behavior-touches-screen-and-editing-events). |
| 17 | PreventScreenshot | Absent from identified list | Contains calls to enable and remove screenshot protection. The effect in MyTechno was not observed. |
| 18 | Security | Absent from identified list | Collects jailbreak, debugger, and additional indicators. The detailed chain is in the [detector analysis](03-detection.md). |
| 19 | Advertise | Absent from identified list | Code accesses the advertising identifier and can form a packet. Code presence does not prove access to the identifier. |
| 20 | PortScan | Absent from identified list | The factory creates the corresponding type. `0x100B3E41C` passes results to the delegate. Actual execution in MyTechno is unconfirmed. |
| 21 | Dynamic provider | Absent from identified list | The factory resolves a class through `NSClassFromString`. The specific loaded provider was not observed. |

## How to reproduce a capability finding

Using Capture as an example:

1. Find branch 12 in the factory and follow it to the initializer.
2. Confirm in the initializer that it allocates `CaptureCapability`.
3. Match registered notifications to the screenshot and capture-state handlers.
4. Trace those handlers to `0x100B3C4CC`, the `GIBPacket` structure, and delegate delivery.

This establishes a static link from input signal to consumer. It does not establish that a particular event was transmitted during a live session.
