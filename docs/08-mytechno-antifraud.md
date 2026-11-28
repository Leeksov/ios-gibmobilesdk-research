# What MyTechno antifraud collects

MyTechno 2.17.2 (8), ARM64. This section covers the app's own `ios_technobank.AntifraudManager`. GIBMobileSdk telemetry is covered separately in the [SDK capability map](07-capabilities.md).

| Signal | Confirmed | What reaches the app's network layer |
|---|---|---|
| Jailbreak and debugger | Two identified login paths call `0x1005F81C8`. Detector `0x1005F9AE0` produces a combined Boolean result. | On a positive result, a `Jailbreak` event is created. The label alone does not identify which signal fired. |
| Remote-access apps | `0x1005F9308` tests a specified list of URL schemes through `UIApplication.canOpenURL`. `0x1005F82F8` turns positive results into labels. This observes specified schemes; it does not imply access to a complete installed-app list. | If there is a result, labels are joined into a string and passed to an asynchronous antifraud task. The `remoteAccessApplications` field appears in event-model metadata. |
| Interaction timing | During active collection, `UIViewController.swizzleViewDidAppear:` (`0x100088814`) records screen-appearance times. Manager methods calculate the mean and standard deviation of intervals. | Separate numeric events are formed in designated branches. Model labels are `avgTime` and `stDeviation`. |
| Malware | `0x1005F8588` contains a `malware` event branch. Its input predicate `0x1005F95D4` returns 0 in the examined build. | Event transmission is unreachable through this chain. Another caller path was not established. |
| Biometrics | `biometricStatus` appears in event-model metadata. | The value source and reachable network path for this case were not established. |

## Two independent URL-scheme checks

This build's `Info.plist` declares 14 schemes in `LSApplicationQueriesSchemes`. MyTechno's own antifraud has a separate table of nine entries. Four calls to the app-check branch are statically visible: two login paths, the “More” controller's appearance handler, and a controller-display handler in payment navigation. These observations identify call sites. They do not prove that the check runs on every visit to a screen.

| Property | MyTechno antifraud | GIB `AppsCapability` |
|---|---|---|
| Candidate source | Table in app code | Reads `LSApplicationQueriesSchemes` from `NSBundle.main.infoDictionary` |
| Measurement | Whether iOS can handle a specified URL | Whether iOS can handle a specified URL |
| Positive-result handling | Converts matches to labels. Creates an asynchronous event when the result is nonempty. | Adds successful values to a set, builds an SDK packet, and passes it to an available delegate. |
| Transport channel | `AntifraudEventRequest` through the MyTechno network layer | `GIBPacket` through `MobileSDKService` and the GIB queue |

A `canOpenURL` result concerns a scheme handler. It cannot establish whether an app is active, whether a remote-access session is open, or who registered the scheme. A positive result in one channel cannot automatically be attributed to the other.

## How signals reach transport

Detectors and statistics calculations reside in app code. A positive signal or the applicable statistics branch creates a Swift task. The shared chain through `0x1005F8808` and `AntifraudEventNetworkService` prepares an `AntifraudEventRequest` (`0x100064848`) and passes it to the network layer. MyTechno events and GIB packets use different client models and senders.

Static analysis confirms data types and the points where the client forms events. Data actually transmitted in a particular session, server acceptance, and impact on authentication decisions were not observed. In the MSI login path, code visibly continues authentication after the local check is called.

## IDA anchors

- `0x1013F7E98` — `AntifraudManager` fields.
- `0x1013CB87C` — nearby strings naming antifraud model cases.
- `0x1005F82F8` → `0x1005F9308` — label selection from scheme-check results.
- `0x100088814` → `0x1005F8A98` and `0x1005F8C38` — screen timing and numeric-event creation.
- `0x1005F8588` → `0x1005F95D4` — conditional malware branch and zero-valued predicate.
