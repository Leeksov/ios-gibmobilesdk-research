# WebView, keyboard, behavior, and hook checks

Sample: MyTechno 2.17.2 (8), GIBMobileSdk 2.0.0 (1645). This section describes statically confirmed links between input events and consumers. A model field or code branch alone does not prove that a value was sent in a live session.

## WebView: initialization of the SDK's browser component

The SDK has two entry points for initialization. Public `GIBMobileSDK.initAppWebView:` passes an object to the service. In this build, a GIB controller-appearance handler can also reach the path. It passes the controller to `WebViewCapability`, which traverses the view hierarchy to find WebViews. App-side capability configuration is confirmed, but no separate direct call to public `initAppWebView:` was found in MyTechno code.

| Stage | Confirmed in IDA |
|---|---|
| Controller appearance | `0x100B5789C` invokes the controller's original behavior and passes it to Behavior and WebView handlers. |
| WKWebView discovery and handling | `0x100B31F70` traverses child views and calls the initialization delegate. `0x100B32124` wraps the previous navigation delegate. |
| Navigation completion | `0x100B52860` initializes through the service and forwards `didFinishNavigation` to the original delegate if it implements the method. |
| Native-session link | `0x100B0C7DC` uses session data and transfers cookies into the WebView store. |
| JavaScript execution | After cookie preparation, `evaluateJavaScriptOnWebView:` (`0x100B0CDD4`) is called. The SDK-generated JavaScript snippet is executed. In the traced branch, the callback passes errors to the diagnostic log. |

In `GIBStrings.fpJSSnippet` (`0x100B05868`), native code inserts customer and service-address parameters, cookie and attribute-store settings, and a public RSA parameter into a template. The template references `webkit.messageHandlers`. At `0x100B0C7DC`, the service registers a handler; at `0x100B0CF84`, it reads the message name and body and posts a local notification in the designated branch. Native transmission of the entire message body from this handler was not found.

This confirms communication between the SDK's native code and the WebView. The data collected by browser-side code beyond this bridge, and its in-page network traffic, were not observed.

## Keyboard: configuration and input-mode changes

`KeyboardCapability` (`0x100B51650`) observes app foregrounding and `UITextInputCurrentInputModeDidChangeNotification`. These are two separate flows:

- `0x100B51818` reads settings through `UserDefaults`, compares them with the previous model, and passes the resulting `GIBPacket` to the delegate. Swift metadata for `KeyboardModel` (`0x10140AA20`) includes `appleKeyboards`, `applePasscodeKeyboards`, and `currentKeyboard`.
- A separate asynchronous path handles input-mode changes. `0x100B51FDC` uses `UITextInputMode`, forms a current-mode event with a time field, and passes the packet to the same delegate.

These two chains trace keyboard settings and input-mode information. Reading typed text or a device passcode is not confirmed in these branches. Separate text-field-change notifications belong to the behavior module.

## Behavior: touches, screen, and editing events

`BehaviorCapability` associates interaction events with controllers and views. This build subscribes to editing start, editing end, and field changes; receives touch data; interacts with CoreMotion; and schedules transmission with a timer. A separate immediate-send branch exists when the app enters the background or terminates.

| Category | Confirmed structure or transfer |
|---|---|
| Screen and element | `BehaviorActivityModel` associates controller, page, element, and data. `BehaviorElementModel` contains view type, geometry, and state properties. Metadata reflects possible fields; a particular payload's contents were not observed. |
| Touches | `0x100B5AB28` accesses `BehaviorTouchModel`. The model contains coordinates, time, and change fields. The values for a particular gesture were not observed on the network. |
| Text-field change | `textDidChangeNotification:` calls `0x100B5B90C`, which creates or updates `BehaviorValueChangeModel`. The `t` field receives a timestamp. This branch was not traced transferring text content into the event model. |
| Motion and sensors | `BehaviorSensorModel` contains sensor type, sequence, observation count, and average latency. Field presence does not confirm access to physical sensors during a particular session. |
| Sending | `0x100B59FD4` forms a `GIBPacket` and calls the delegate. The fast call from `immediatelySend` (`0x100B5B628`) reaches the same function. |

Separate claims about input strings, microphone access, and page contents require more evidence. A subscription firing does not by itself show which data was transferred.

## FishHook, MSHookFunction, and RuntimeHook

The image contains Swift names, descriptors, and metadata-access functions for these three types. Examined name references lead to descriptors. In IDA, the metadata-access functions link to their descriptors, but no direct calls were found from the traced startup and aggregation paths.

The SDK also has a confirmed method replacement through the Objective-C runtime, used to handle UI events. There is no basis to attribute that call to one of the three checking types. Reverse-engineering tool checks in `SecurityCapability` are confirmed separately in the [detector analysis](03-detection.md).

## How to interpret these findings

- **Keyboard:** The `currentKeyboard` field plus the delegate chain establishes the type of signal collected. It does not establish that an input string is read.
- **WebView:** The `evaluateJavaScript` call establishes where browser-side code executes. It does not reveal the list of data that the page sends to a server.
- **Hook checks:** A class name establishes that metadata exists. An execution claim requires a caller path or on-device observation.
