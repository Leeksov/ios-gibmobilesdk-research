# Detectors and response

## App path

Two static paths in the login code converge on `AntifraudManager` (`0x1005F81C8`). One passes through `LoginViaMSIPageViewModel` (`0x100228AD4`). The second call is visible at `0x100614500`. The manager invokes its own detection code (`0x1005F9AE0`), where jailbreak indicators and an attached debugger are reduced to one Boolean result.

The check accesses the file system, asks UIApplication whether it can open a URL, checks the container, and reads the process debugging flag. Some positive conditions return before the debugger check is reached.

On a positive result, the manager creates a task labeled `Jailbreak`. Through `AntifraudEventNetworkService` (`0x1005F8824`), the task creates an `AntifraudEventRequest` and passes it to the network layer. In the MSI path, code continues authentication after calling the manager. The task continuation also handles network errors. Static analysis establishes an attempt to send a separate event when this branch executes. These paths do not establish whether a warning is displayed, login is blocked, or the server takes action.

## Swift path inside GIB

| Mechanism | Static observation |
|---|---|
| Jailbreak | Collector `0x100B34968` invokes several checks, aggregates results, and stores details. |
| Debugger | `0x100B2F788` queries the current process state through `sysctl` and reads `P_TRACED`. The check detects the debugging flag. |
| Reverse-engineering tools | `0x100B200EC` collects a separate result group from several checks. |
| Emulator | `0x100B21F74` reads the process environment. The result is stored separately in the model. |
| Integrity and images | Calls through `IntegrityChecker` populate Mach-O hash and loaded-library-list fields. The exact comparison scope and server interpretation are not established. |
| Proxy and iOS modes | The aggregator invokes `ProxyChecker` and `ModesChecker`. The model contains proxy and Lockdown Mode fields. |

The connection to IOSSecuritySuite is visible in the metadata for that type in the aggregator, the structure of individual detectors, and comparison with the [public IOSSecuritySuite source](https://github.com/securing/IOSSecuritySuite/tree/master/IOSSecuritySuite). The specific upstream commit was not identified. The binary also contains a separate Objective-C path, `DeviceProvider.isRooted → JailbreakChecker.isDeviceJailbroken`. The point at which MyTechno actually invokes this getter was not confirmed. It must not be equated automatically with the Swift path or the app's own check.

## Packet path

1. `SecurityCapability` (`0x100B61038`) collects results into `SecurityModel` and creates a `GIBPacket`.
2. When a delegate is available, `GIBSwiftManager` (`0x100B46DC0`) converts the packet into a dictionary and calls `sendDictionaryFromSwiftWithDictionary:isRepeatData:`.
3. `MobileSDKService` (`0x100B0D5F8`) creates a packet model for the new dictionary and passes it to `addData:`.
4. `PacketNativeSender` queues the model. Its implementation checks state and network availability, serializes the data, and builds a request. The presence of this implementation does not confirm transmission of a particular security packet in the examined configuration.

Swift metadata for `SecurityModel` lists `isJailbreak`, `jailbreak`, `runInEmulator`, `debugged`, `reversed`, `getMachOFileHashValue`, `getMachOFileGIBHashValue`, `findLoadedDylibs`, `isProxied`, and `isLockdownMode`. These are Swift field names. The external request format cannot be inferred from them without additional serialization analysis.

## Other findings and limits

`CaptureCapability` has handlers for screenshots (`0x100B3C780`) and capture-state changes (`0x100B3C824`). Both paths converge at `0x100B3C4CC`, where a separate `GIBPacket` with a `state` value is created and passed to the same delegate. On-device execution was not observed. Metadata for `FishHookChecker`, `MSHookFunctionChecker`, and `RuntimeHookChecker` is present, but their reachability here is not established. The source of labels, events, and app policy was assessed separately for each traced path.
