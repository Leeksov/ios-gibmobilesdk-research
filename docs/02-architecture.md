# Архитектура и жизненный цикл

```mermaid
flowchart TD
  A["AppDelegate: запуск приложения"] --> B["AppController: задача GibManager"]
  B --> C["GIBMobileSDK.run"]
  C --> D["GIBSwiftManager: возможности"]
  C --> E["MobileSDKService: сессия и отправитель"]
  D --> F["SecurityCapability: если включена"]
  F --> G["SecurityModel и GIBPacket"]
  G --> E
  E --> H["PacketNativeSender: очередь и HTTP"]
  I["Вход: МСИ или второй путь"] --> J["AntifraudManager"]
  J --> K["JailbreakDetectorManager"]
  K -->|"Срабатывание"| L["AntifraudEventRequest"]
```

## Как MyTechno запускает SDK

`application:didFinishLaunchingWithOptions:` вызывает инициализацию `AppController`. Тот создаёт Swift-задачу, которая через `GibManager` приходит к `0x1006437A0`. Код выбирает конфигурацию окружения приложения, передаёт SDK идентификатор клиента и целевой URL, включает набор возможностей и вызывает `+[GIBMobileSDK run:]`. При успехе приложение регистрирует слушатель сессии. Обратные вызовы `sessionDidOpenWithID:` и `sessionDidGetId:` возобновляют ожидающую Swift-задачу через `CheckedContinuation.resume(returning:)`. Это подтверждает интеграцию с жизненным циклом сессии. При завершении приложения `AppDelegate` вызывает `GIBMobileSDK.stop`.

В бинарнике также есть альтернативный инициализатор SDK, который ищет в главном пакете `GIB.plist` и читает флаг `isAutoRun`. В исследованном IPA такого файла нет. Подтверждённый путь запуска проходит через `GibManager`.

## Что запускается внутри SDK

`GIBMobileSDK.run` проверяет наличие основных настроек, вызывает `GIBSwiftManager.run` и отдельно запускает `MobileSDKService`. Swift-менеджер запускает модуль информации о системе, обходит набор включённых возможностей и вызывает их через общую инфраструктуру. Сервис управляет идентификатором сессии, отправителем и провайдерами данных. Сервис подписывается на внутренние уведомления GIB о запуске и остановке keep-alive и имеет отдельную ветку начальной отправки.

`SecurityCapability` разрешается в ветке 18 фабрики возможностей. Инициализатор Swift-менеджера создаёт исходный набор из ID 0 и 3. Инициализация MyTechno передаёт IDs 7, 3, 2, 0, 10, 1, 8, 5, 11, 12, 9, 14, 13, 15, 4. В других проверенных местах приложение включает 4, 6 и 16. В этих источниках ID 18 отсутствует. Общий запуск SDK поэтому нельзя использовать как доказательство выполнения `SecurityCapability`.

## Поверхность API

| Группа | Видимые вызовы и назначение |
|---|---|
| Конфигурация | `setCustomerID:`, `setTargetURL:`, `enableCapability:`, `disableCapability:` |
| Сессия | `run:`, `stop`, `setSessionListener:`, `setNetworkListener:`, `getDeviceId` |
| Атрибуты и интеграции | `setCustomEvent:error:`, `setAttribute:error:`, `initAppWebView:`, `getCookies` |
| Транспорт | `MobileSDKService` принимает словарь Swift и передаёт модели пакетов в `PacketNativeSender` |

Наличие метода показывает поверхность этой сборки. Использование всех перечисленных методов, порядок фактических сетевых вызовов и активная серверная конфигурация не проверялись.
