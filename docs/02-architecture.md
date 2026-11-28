# Architecture and lifecycle

```mermaid
flowchart TD
  A["AppDelegate: app launch"] --> B["AppController: GibManager task"]
  B --> C["GIBMobileSDK.run"]
  C --> D["GIBSwiftManager: capabilities"]
  C --> E["MobileSDKService: session and sender"]
  D --> F["SecurityCapability: if enabled"]
  F --> G["SecurityModel and GIBPacket"]
  G --> E
  E --> H["PacketNativeSender: queue and HTTP"]
  I["Login: MSI or second path"] --> J["AntifraudManager"]
  J --> K["JailbreakDetectorManager"]
  K -->|"Positive result"| L["AntifraudEventRequest"]
```

## How MyTechno starts the SDK

`application:didFinishLaunchingWithOptions:` initializes `AppController`. It creates a Swift task that reaches `0x1006437A0` through `GibManager`. The code selects the app environment configuration, passes a customer ID and target URL to the SDK, enables a set of capabilities, and calls `+[GIBMobileSDK run:]`. On success, the app registers a session listener. The `sessionDidOpenWithID:` and `sessionDidGetId:` callbacks resume the waiting Swift task through `CheckedContinuation.resume(returning:)`. This confirms integration with the session lifecycle. When the app terminates, `AppDelegate` calls `GIBMobileSDK.stop`.

The binary also contains an alternative SDK initializer that looks for `GIB.plist` in the main bundle and reads the `isAutoRun` flag. This file is absent from the examined IPA. The confirmed startup path goes through `GibManager`.

## What starts inside the SDK

`GIBMobileSDK.run` checks for required settings, calls `GIBSwiftManager.run`, and starts `MobileSDKService` separately. The Swift manager starts the system-information module, traverses the enabled capability set, and invokes capabilities through shared infrastructure. The service manages the session ID, sender, and data providers. It subscribes to internal GIB notifications for starting and stopping keep-alive and has a separate initial-send branch.

`SecurityCapability` is resolved by branch 18 of the capability factory. The Swift manager's initializer creates an initial set containing IDs 0 and 3. MyTechno initialization passes IDs 7, 3, 2, 0, 10, 1, 8, 5, 11, 12, 9, 14, 13, 15, and 4. Other examined app locations enable 4, 6, and 16. ID 18 is absent from these sources. General SDK startup therefore does not establish that `SecurityCapability` executes.

## API surface

| Group | Visible calls and purpose |
|---|---|
| Configuration | `setCustomerID:`, `setTargetURL:`, `enableCapability:`, `disableCapability:` |
| Session | `run:`, `stop`, `setSessionListener:`, `setNetworkListener:`, `getDeviceId` |
| Attributes and integrations | `setCustomEvent:error:`, `setAttribute:error:`, `initAppWebView:`, `getCookies` |
| Transport | `MobileSDKService` accepts a Swift dictionary and passes packet models to `PacketNativeSender` |

The presence of a method establishes the surface of this build. Use of every listed method, the order of actual network calls, and active server configuration were not verified.
