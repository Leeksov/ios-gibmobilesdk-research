# Verifying conclusions and examples

All addresses refer to the MyTechno image with the SHA-256 in the [sample record](01-samples.md). They are IDA virtual addresses, not file offsets.

| What to check | IDA anchors |
|---|---|
| App entry into the SDK | `0x1000834D8` → `0x10067AF80` → task `0x100682114` → `0x1006437A0` → `0x100B1660C` |
| Swift manager initialization and startup | `0x100B45ED8` and initial array `0x101971038`; `0x100B46808` → `0x100B46628` |
| `SecurityCapability` resolution | Factory `0x100B45768`, branch 18. Method pointer `0x101975730` → `0x100B61000` → `0x100B61038` |
| GIB checks | Aggregator `0x100B61038`, jailbreak `0x100B34968`, debugger `0x100B2F788`, Swift model metadata `0x10140989C` |
| GIB packet transfer | `0x100B46DC0` → delegate `0x100B0D5F8` → `0x100B0C224` → sender `0x100B0E5A4` |
| MyTechno login and antifraud | `0x100228AD4` and `0x100614500` → `0x1005F81C8` → detector `0x1005F9AE0` |
| MSI login continuation | `0x10022869C` calls `0x100228AD4`, then continues through the login manager |
| MyTechno event | Swift task `0x100314560` → `0x1005F8824` → `0x10006482C` → `AntifraudEventRequest` creation at `0x100064848` |

## Interpretation examples

The examples below are conditional. They describe branching expected from static analysis and do not depict actual network packets.

| Condition | What follows from the code |
|---|---|
| MyTechno takes the MSI path and the local check returns false | This branch does not create a `Jailbreak` event. Authentication continues along its own path. |
| The local check reaches the debugger test and returns true | Antifraud receives the combined label `Jailbreak`. The label alone does not identify what was detected. |
| The SDK starts but ID 18 is absent from the active set | The `run` call alone does not activate this Swift capability through set traversal. |
| Capability 18 runs and a delegate is available | The GIB packet path processes the results. Server receipt depends on execution of the network branch. |

## What is confirmed

| Claim | Evidence level |
|---|---|
| Version 2.0.0 (1645) is associated with the MyTechno sample | IPA metadata and linking check |
| The app calls the SDK during initialization | Static call chain, including the Swift task |
| The SDK's Swift detectors belong to `SecurityCapability` | Decompilation and method-table linkage |
| The identified initialization paths do not enable capability 18 | Static default set and arguments of identified calls |
| A positive result from the app's own detector reaches the network-layer API | Static chain after branching |
| Actual execution, packet receipt, and server blocking | Not observed |

To verify the examples in IDA, start with the table row containing the app entry point. Examine the calling function and the instruction after the return. For the asynchronous path, open the target function from the Swift descriptor and trace the continuation to request-model creation. This shows where the code continues login and where it passes an event to the network layer.
