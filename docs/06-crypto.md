# Cryptographic component audit

Sample: GIBMobileSdk 2.0.0 (1645) inside MyTechno. This analysis links direct system cryptographic API calls, Objective-C selectors, and Swift functions to their consumers. Callers were checked to assign architectural ownership. An import in the app was not treated by itself as evidence that the SDK uses it.

## What each path protects

| Area | Method | Confirmed consumer and boundary |
|---|---|---|
| Diagnostic logs | AES-GCM | `LogDataFormer → AESGCMEncryptor → IAGAesGcm`. The AES block operation calls `CCCrypt`. Random-data generation in the encryptor uses `SecRandomCopyBytes`. `NativeLogsHandler` sends logs separately from the main packet. |
| Material for the log encryptor | Local SDK configuration and `Obfuscator` | The `AESGCMEncryptor` initializer obtains material from the SDK settings component and passes it through `reveal:`. No Keychain call was observed in this initializer. |
| Login attributes | SHA-1 and conditional RSA encryption | `Settings.setLogin:error:` builds a hashed attribute and, if a key exists, encrypts it through `SecKeyEncrypt`. A separate Swift adapter, `RSAUtils`, also uses Security.framework. The MyTechno call to the login-setting API is confirmed. Whether a key is available in each session is unknown. |
| GIB cookie path | `Obfuscator` and SHA-1 | `MobileSDKService.getCookies` uses a separate source of obfuscated material and calls `CC_SHA1`. This path is separate from AES-GCM logs. The receiving side's interpretation of the field is unknown. |
| Measurements and fingerprints | SHA-256 | Direct calls occur in `FPCryptoSHA256`, `IntegrityChecker` functions, and auxiliary SDK hashing. A digest alone does not establish a signature or trusted measurement. |
| Identifiers | Keychain | `DeviceProvider` and `InterteamGIBIDProvider` use `SecItem*` to read and save identifiers. These calls concern identity data. They do not establish delivery of a key to the log encryptor. |
| TLS | System trust evaluation and conditional pinning | `URLSessionWithPinningDelegate` asks whether an additional check is required. The condition depends on public-key configuration. In the checking branch, `PinningService` calls `SecTrustEvaluateWithError`, extracts certificate public keys, and compares them with settings. Active session configuration was not established statically. |
| Main packet | JSON, Base64, and CRC32 | `Mangler` wraps already-formed JSON. Individual JSON fields may have been processed earlier, such as login attributes. `Mangler` does not encrypt the entire body. |

## Key-material and configuration sources

Callers of Objective-C setters, Security.framework API references, and the IPA file list were also examined. The classification below concerns GIBMobileSdk in MyTechno, not every app library.

| Source | Confirmed | Unknown |
|---|---|---|
| Symmetric material for logs | The `AESGCMEncryptor` initializer obtains it from a built-in settings component. The diagnostic path uses it. | Its value and whether it rotates between releases were not investigated. |
| Material for the cookie path | A separate settings call leads to `MobileSDKService.getCookies`. Its connection to cookie processing is confirmed. | Its server-side protocol purpose is unknown. |
| Public RSA key for login attribute | `setPubKey:error:` passes a public key to `Settings.setPublicKey:error:`, where the key object is imported for use by Security.framework. | No direct call to this setter was found in MyTechno code. A working setting for individual sessions is unconfirmed. |
| Public keys for TLS pinning | `PinningService` uses a separate list of public keys. This list and the login-attribute RSA key have different configuration points and consumers. | No direct calls to the public pinning setters were found in MyTechno code. Active pins during a connection were not observed. |
| Keychain records | In the examined GIB paths, Keychain operations read and save device and SDK identifiers. | The device's Keychain contents and other consumers were not investigated. |

The IPA has no files with common certificate or key-container extensions (`.cer`, `.der`, `.pem`, `.p12`, `.pfx`, `.key`, and several others). This is a filename check. Material could be embedded in the binary or supplied at runtime.

## Public-certificate check

In addition to the extension check, small standalone IPA entries were examined for PEM and DER X.509 signatures. This pass found no separate certificate that could be confirmed as X.509. The search covered standalone files up to 64 KiB. Certificates embedded in a binary or resource container, and data received during a connection, were outside this check.

The main binary has several calls to `SecCertificateCreateWithData`. One (`0x1009CF1E4`) reads a resource from the app's main bundle and attempts to create a certificate object. This loader's presence does not prove that the resource exists in the specific IPA. The traced GIB check (`0x100B1AC08`) obtains certificates from the connection's TLS trust object and compares public keys against a separate pin list. A path from the local loader to that list's configuration was not confirmed.

## What is known about white-box cryptography

A specific primitive was established for two traced encryption paths. Log AES calls CommonCrypto, while RSA for login attributes calls Security.framework. The AES-GCM decompilation shows separate counter and authentication operations, but `CCCrypt` performs the block function. This supports classification of **the AES path used here**.

A separate `Obfuscator` is confirmed as an intermediate step when loading material. No link to an independent white-box AES implementation was found in the traced calls. An audit of direct imports and symbols cannot rule out other code using indirect dispatch. A claim that white-box cryptography is absent from the entire Mach-O remains unverified.

## Evidence in IDA

| Address | Fact to verify |
|---|---|
| `0x100B1996C` | Log-encryptor initialization and material retrieval through SDK settings |
| `0x100B19A34`, `0x100B046BC`, `0x100B050C0` | AES-GCM, random-data generation, and delegation of the AES block operation to CommonCrypto |
| `0x100B13F08`, `0x100B133EC`, `0x100B232A8` | Conditional login processing and RSA adapters |
| `0x100B1401C` | Login-attribute hashing |
| `0x100B0D03C`, `0x100B152FC` | Cookie processing and hashing in the obfuscation component |
| `0x100B4BC70`, `0x100B65044` | Two distinct consumers of `CC_SHA256` |
| `0x100B1ABB4`, `0x100B1AC08` | TLS-check condition and implementation |
| `0x100B1A7A0`, `0x100B1C2A4` | Reading identifiers from Keychain |

Evidence example: the chain from `Settings.setLogin:error:` to `SecKeyEncrypt` shows processing of one value before packet construction. The chain from `sq_sendFromPktQueue` to `Mangler` shows wrapping of the whole body. RSA in the first chain does not extend RSA to the second.
