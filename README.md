# iOS GIBMobileSdk Research

Static analysis of GIBMobileSdk 2.0.0 (1645) in MyTechno for iOS. The primary image is the ARM64 `ios_technobank` binary from MyTechno 2.17.2, app build 8. The analysis was performed in IDA Pro 9.5 after autoanalysis completed.

**Main finding.** MyTechno calls `GIBMobileSDK.run` at startup. Swift jailbreak and debugger checks are part of `SecurityCapability`, but ID 18 is absent both from the manager's initial capability set and from the examined capability-enabling calls in the app. During login, MyTechno invokes its own `JailbreakDetectorManager`. A positive result from its combined check becomes a `Jailbreak` antifraud event, even when the signal came from the debugger check.

| Section | Contents |
|---|---|
| [Samples and versions](docs/01-samples.md) | Binary identification, static and dynamic linking, build comparison |
| [Architecture and lifecycle](docs/02-architecture.md) | SDK startup and shutdown, configuration, capabilities, SDK/app boundary |
| [Detectors and response](docs/03-detection.md) | Jailbreak, debugger, auxiliary signals, security model, telemetry path |
| [Verification and examples](docs/04-verification.md) | IDA anchors, examples of result interpretation, evidence limits |
| [Transport and cryptography](docs/05-transport.md) | HTTP, queue and responses, ordinary telemetry versus AES-GCM logs, white-box status |
| [Cryptographic components](docs/06-crypto.md) | AES-GCM, RSA, hashing, Keychain, TLS, and limits of white-box conclusions |
| [Capability map](docs/07-capabilities.md) | Factory branches 0–21, MyTechno enablement, and data consumers |
| [MyTechno antifraud](docs/08-mytechno-antifraud.md) | App signals, screen intervals, app checks, and limits of network conclusions |
| [WebView and interaction data](docs/09-webview-behavior.md) | Cookies and JavaScript, keyboard mode, touches and UI events, hook-check status |
| [Device data](docs/10-device-data.md) | System profile, identifiers, Keychain, network, location, sensors, and permissions |

## Verify your sample

```sh
python3 tools/inventory.py /path/to/MyTechno.ipa /path/to/StatusBank.ipa
```

The script reads archives locally and prints versions, sizes, and SHA-256 hashes. For the GIB framework, it also prints the size and SHA-256 of the `__TEXT,__text` section in the thin ARM64 Mach-O. For MyTechno, the expected SDK version is `2.0.0`, build `1645`, and that section in the embedded framework is expected to have zero length.

These materials describe static paths in specific samples. Current server policy, detection frequency, and on-device behavior require separate observations.
