# Samples and versions

| App | GIBMobileSdk version from metadata | Linking |
|---|---|---|
| MyTechno 2.17.2 (8) | 2.0.0 (1645) | Implementation in `ios_technobank`. The embedded framework has an empty `__text` section. |
| SmartTravelBuddy 1.2 (6) | 2.0.0 (1645) | Implementation in the main image. The embedded framework's `__text` section is empty. |
| StatusBank 1.16.39 | 2.0.0 (1643) | Separate framework containing code. The app also invokes the separate `IOSSecuritySuite` 1.5.0. |
| MTbank Moby 1.0.201 | 2.0.0 (1643) | The framework's `__text` section matches StatusBank byte-for-byte by SHA-256. |
| Neo Bank Asia 1.25.1 | 2.0.0 (1629) | Implementation in the main image. The embedded framework's `__text` section is empty. |
| Priorbank 3.49.6 | Build not established | Implementation in the main image. No separate GIB `Info.plist` was found in the package. |

The matching build number 1645 in the MyTechno and SmartTravelBuddy metadata permits an integration comparison. A byte-for-byte match between the implementations in these two main images was not checked. The `__text` match between StatusBank and MTbank Moby concerns the separate framework code specifically. App policy and other sections may differ.

## MyTechno identification

- Bundle ID: `com.technoMobileBelarus`.
- Main ARM64 Mach-O: `ios_technobank`, 29,748,432 bytes, `cryptid=0`.
- Main image SHA-256: `1ffe36a84b0119f27b2b24babb70d5077d760643d12ddf81a3f2a33f849f9f43`.
- IDA image base: `0x100000000`.
- The embedded `GIBMobileSdk.framework` declares Bundle ID `ru.facct.GIBMobileSDK`.

The `__text` section in the GIB frameworks of StatusBank and MTbank Moby has SHA-256 `1133d93d8caf4b27cbd4bb16bcac1b9b976988b519d1ed5575036f5aebff6425` and a length of 521,040 bytes.
