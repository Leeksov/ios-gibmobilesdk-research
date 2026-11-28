# Device data in GIBMobileSdk

Sample: MyTechno 2.17.2 (8), SDK 2.0.0 (1645), ARM64. This analysis covers the SDK and configuration of this IPA. Data independently collected by MyTechno, Firebase, and other libraries is outside this map. Addresses refer to the image in the [sample record](01-samples.md).

## Three collection paths

```mermaid
flowchart LR
  A["PacketNativeSender: current-packet construction"] --> B["DeviceProvider: device section"]
  B --> E["Shared GIB queue"]
  C["Swift manager startup"] --> D["SystemCapability: App, OS, CPU, SDK, Display"]
  D --> F["Packet delegate"]
  G["System APIs and notifications"] --> H["Separate capabilities: battery, network, location, motion, and others"]
  H --> F
  F --> E
```

The native profile is collected while preparing a packet. The Swift system profile is called during general SDK startup. Dynamic capabilities form their own packets after startup, on system events, or after receiving a result from the relevant API. These paths have different execution conditions and update times.

## Native device profile

`PacketNativeSender.prebuildPacket:isInitial:` calls `DeviceProvider.fillValueObject` (`0x100B1B4C4`). The section key returned by the provider is `device`.

| Collected data | Source and representation |
|---|---|
| Device name | `UIDevice.name` is processed by `base64_SHA256:`. The `deviceNameSha256` digest is added to the profile. |
| Identifiers | `identifierForVendor` and GIB's own UUID are sent in separate fields: `deviceIdForVendor` and `gibIdentifier`. See the lifecycle below. |
| Disk | Total and free size from file-system attributes of the app's home directory. |
| Environment and interface | Simulator flag, interface type, orientation, and multitasking support. |
| Accessories | `EAAccessoryManager.connectedAccessories`. For available accessories, the model lists name, manufacturer, firmware and hardware versions, model number, and accessory serial number. This is an accessory serial number, not the phone's. |
| SDK version | A value from GIB settings is added to the profile. |

`DeviceProvider` has an `isRooted` getter linked to a separate Objective-C detector. A direct call to this getter from `fillValueObject` was not confirmed. The getter's presence does not establish a jailbreak field in the `device` section.

## Swift system profile at startup

`GIBSwiftManager.run` calls `0x100B32644`. Initializer `0x100B3253C` builds a list of five modules. Invoked methods for each module were matched using Swift conformance tables. Results reach the delegate along this chain.

| Module | Confirmed sources and categories | Implementation |
|---|---|---|
| App | `Bundle`: name, bundle path, and version. A separate call accesses signing-team information. | `0x100B261C0` |
| OS | `UIDevice` for model and OS version; locale, preferred languages, locale list, and properties of available fonts. | `0x100B30820` |
| CPU | `NSProcessInfo`: processor count and active processor count, physical memory, and low-power mode. | `0x100B2AA74` |
| SDK | Version information and SDK build-time components. | `0x100B41034` |
| Display | `UIScreen`: scale, dimensions, and brightness. | `0x100B41CAC` |

The font-processing path includes transformations before result construction. A source's presence does not imply that every source list is sent in plaintext.

## Identifiers and storage

| Identifier | How it appears | Evidence limit |
|---|---|---|
| IDFV | `UIDevice.identifierForVendor`. Calls appear in the native profile and WebView-component preparation. | iOS provides the value. No specific value was observed. |
| GIB UUID | `GIBMobileSDK.getDeviceId` returns `DeviceProvider.getCustomUUID` (`0x100B1BD14`). The provider first looks for a Keychain record and attempts to migrate older variants. If it finds no value, it generates a UUID, saves it, and clears SDK cookies. | The write path (`0x100B1C32C`) uses an accessibility class that applies after first unlock on this device. Real-world persistence across reinstalls and migration was not tested. |
| Shared GIB identifiers | `InterteamGIBIDProvider` checks access to a Keychain group. On success, it saves its identifier and reads available records. Without permission, it returns an empty result. | Successful cross-app reading was not observed. |
| Cloud UUID | `CloudIdentifierCapability` uses `NSUbiquitousKeyValueStore`, listens for external changes, and has a UUID-creation branch. `0x100B38A90` calls the packet delegate. | Actual cross-device synchronization and identifier values were not checked. |
| IDFA | `AdvertiseCapability` accesses `ASIdentifierManager` and ATT authorization status. | ID 19 is absent from identified MyTechno capability-enabling calls. Permission text in a plist does not establish IDFA collection. |
| Session and server IDs | `MobileSDKService` creates a session UUID. The HTTP response handler can update returned GIB identifiers. | This lifecycle is separate from IDFV and the local UUID. No network response was observed. |

## State, network, permissions, and sensors

| Category | Confirmed | Destination in code |
|---|---|---|
| Battery | Reads charge level and state and subscribes to changes through `UIDevice` notifications. | Packet at `0x100B330B4`. |
| Device state | Proximity notifications and app or scene foreground/background transitions. | `DeviceStatusCapability`, delegate at `0x100B416D4`. |
| Cellular | CoreTelephony and SIM model: slot, radio access type, country and network codes, carrier name, country ISO code, and VoIP support flag. Code also accesses the current data-service identifier. | Packet at `0x100B28E20`. Availability of individual fields depends on the system. |
| Wi-Fi | `CNCopySupportedInterfaces` and `CNCopyCurrentNetworkInfo` for interface name, SSID, and BSSID. | `0x100B3CD28` → `NetworkModel` → packet `0x100B3C93C`. The system API may return an empty result. |
| Proxy and VPN | CFNetwork, an HTTP(S) proxy-parameter model, and an interface model with a VPN flag. Model fields alone do not establish that they are populated. | Separate `ProxyCapability` packet at `0x100B55CC4`. |
| Location | CoreLocation. The handler processes coordinates, altitude, accuracy, course, speed, and time. Authorization changes are handled separately, and floor level is used when available. | From update callback `0x100B57A04` to send branch `0x100B4EDEC`. Permission grants and actual coordinates were not observed. |
| Motion | CoreMotion and models with sensor type, axes, time, and measurement differences. Types include accelerometer, gyroscope, and device motion. | A dedicated motion packet exists at `0x100B3B638`. A separate behavior module has its own sensor models. |
| Passcode | Checks LocalAuthentication policy availability. | `PasscodeCapability` result goes to `0x100B2A7A0`. This path does not read the passcode itself. |
| DeviceCheck and App Attest | `0x100B328F0` creates `DCDevice` and `DCAppAttestService` objects. `0x100B32A54` calls `generateKeyWithCompletionHandler:`. | A link from this call to MyTechno startup, successful attestation, and server delivery of its result were not confirmed. |

Related signals are described separately in the [capability map](07-capabilities.md) and [WebView and behavior analysis](09-webview-behavior.md). They include screen-capture state, keyboard configuration, touch events, and view properties.

## What the specific IPA declares

- `Info.plist` contains purpose strings for location and IDFA access. Purpose strings for motion and microphone, and the `UIBackgroundModes` key, are absent from the checked plist.
- XML entitlements from the Mach-O signature contain an iCloud Key-Value Storage entitlement. The inspected XML has no explicit App Attest entitlement, Access Wi-Fi Information entitlement, or array of shared Keychain groups.
- These results concern the supplied IPA. These files do not establish other signing methods, iOS state, or permissions in the running app.

**Assessment.** Static analysis establishes sources, some fields, and caller chains. Actual user data, the set of populated fields, and server-side storage were not examined.
