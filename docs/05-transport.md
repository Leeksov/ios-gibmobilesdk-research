# Telemetry transport and cryptography

Sample: MyTechno 2.17.2 (8), GIBMobileSdk 2.0.0 (1645). Findings are based on ARM64 decompilation in IDA and apply to this image.

## Three channels

| Channel | Content | Confirmed in IDA |
|---|---|---|
| GIB telemetry | Swift capability packets and provider data | `PacketNativeSender` queue, JSON, `Mangler` wrapping, HTTP POST through `URLSession` |
| GIB diagnostic logs | SDK logs | Separate storage and sender. Log preparation includes AES-GCM with a CommonCrypto AES primitive. |
| MyTechno antifraud | App event, such as `Jailbreak` | `AntifraudEventNetworkService` builds an `AntifraudEventRequest` and passes it to the app's network layer. |

## GIB telemetry

```mermaid
flowchart LR
  A["GIBPacket"] --> B["MobileSDKService"]
  B --> C["PacketNativeSender"]
  C --> D["JSON"]
  D --> E["Mangler: Base64 and CRC32"]
  E --> F["HTTP POST through URLSession"]
  F --> G["Response parsing and queue update"]
```

1. The delegate converts the SDK dictionary into a packet model. The sender processes the queue and checks network availability. If the network is unavailable, it subscribes to connection changes.
2. `sq_sendFromPktQueue` serializes data to JSON and passes the string to `Mangler.encode:error:`. That method visibly converts text to bytes, applies Base64, and calculates a CRC32 checksum. No encryption appears in the traced `Mangler` code. Base64 encodes data; CRC32 detects accidental corruption.
3. The sender builds an `NSMutableURLRequest` with POST, uses the `Mangler` result as the body, and starts a `URLSessionDataTask`. The target address comes from SDK configuration. The session uses `URLSessionWithPinningDelegate`. The delegate checks server trust when configuration requires it.
4. The completion handler distinguishes network errors, HTTP status codes, and JSON parsing errors. On the success path, it changes queue state and may update local SDK identifiers from the response. Error branches include listener notifications and delayed retries.

## Diagnostic logs

`LogsStorage` and the initial-log branch of `NativeLogsHandler` use `AESGCMEncryptor`. The `LogDataFormer → AESGCMEncryptor → IAGAesGcm` chain shows authenticated encryption and a call to `CCCrypt` for the AES block operation. The resulting data is sent through a separate HTTP request by `NativeLogsHandler`. This AES-GCM path does not establish that AES is applied to ordinary `GIBPacket` data.

**White-box status.** The traced paths do not confirm a white-box implementation. Conventional AES through `CCCrypt`, a checksum, and obfuscation do not by themselves establish a white-box design. Confirmed uses and material sources are mapped in the [cryptographic component audit](06-crypto.md).

## Addresses for IDA verification

| Address | What to check |
|---|---|
| `0x100B110E4` | Serialization, `Mangler` call, HTTP POST construction, and task launch |
| `0x100B038F0` | Text-to-byte conversion, Base64, and CRC32 |
| `0x100B120F4` | Response-status branching and sender-state update |
| `0x100B037A4` | TLS challenge handling and conditional trust check |
| `0x100B00DFC`, `0x100B19A34`, `0x100B046BC`, `0x100B050C0` | Log-preparation chain, AES-GCM, and CommonCrypto call |
| `0x100B06EC0` | Diagnostic-log transmission |
| `0x100064848` | Construction of the separate MyTechno antifraud request |

Interpretation example: tracing the `Mangler` output to `setHTTPBody:` in IDA confirms the source of the request body. It does not prove that the server received a particular packet or that MyTechno enabled `SecurityCapability`. Those conclusions require on-device observation and confirmation from the telemetry receiver.
