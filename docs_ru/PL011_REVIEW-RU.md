# PL011 — публичная спецификация для IANA

**Проверено 2026-12-27.** Для обоих [черновиков PK007](PK005_IANA-RU.md) проверена [английская спецификация STPT, draft-117](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md). В [разделе IANA](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md#iana-considerations) описаны две независимые регистрации. Используется только ссылка ALPN. Черновик по имени службы перенесён в архив.

| Заявка | Ссылка для Reference | Предмет регистрации |
| --- | --- | --- |
| TLS ALPN | [Прикладной протокол STPT](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md#tls-application-layer-protocol-negotiation) | §6.3, `stpt` (байты `73 74 70 74` в шестнадцатеричной записи) |
| Имя службы UDP | [Служба STPT](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md#service-name-and-transport-protocol-port-number) | §§6.6 и 9.7, `stpt` только для UDP. Номер порта не запрашивается. |

## Редакция и проверка

- Публичный коммит [`64387328affd71705cc25462665d9ff9bd1c9338`](https://github.com/berbunda/stpt-protocol/commit/64387328affd71705cc25462665d9ff9bd1c9338).
- SHA-256 [английского оригинала](https://raw.githubusercontent.com/berbunda/stpt-protocol/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/PROTOCOL.md) по байтам из Git с окончаниями строк LF без преобразования.
  `0e363ea4ab09eebee41efc0ec184ddb72f4f0bfabf5878da41be5aaefbb33d15`
- Обе ссылки вернули HTTP 200 без входа в учётную запись. В опубликованном документе проверены заголовок раздела IANA и оба целевых якоря. Текст содержит номер редакции draft-117, четыре байта ALPN и имя службы без номера порта.
- Без авторизации доступны английская спецификация, [русский перевод](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_ru/PROTOCOL-RU.md) и все 20 файлов этого репозитория, на которые непосредственно ссылается английский текст. Их содержимое побайтно совпало с объектами Git указанной ревизии. Среди них [схема](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/stpt.cddl), [векторы черновика](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/vectors.json) и [векторы кандидата](https://github.com/berbunda/stpt-protocol/blob/64387328affd71705cc25462665d9ff9bd1c9338/specs_en/vectors-1-candidate.json).

## Перед подачей

Сайт документации обновляется из main. В заявках сохраните полный идентификатор коммита и якорь соответствующего подраздела. При проверке PL013 откройте обе ссылки без авторизации, проверьте переходы к заголовкам и сверьте контрольную сумму исходного файла. При изменениях проверьте обе ссылки и примените [правила уведомления IANA](PK005_IANA-RU.md#когда-уведомлять-iana) отдельно к каждой заявке. Архивная копия черновиков заявок в закреплённой ревизии предшествует этой проверке.

Действующая версия протокола остаётся `0xFF000001`. Статус заявок приведён в [PK008](PK005_IANA-RU.md). [W3](RELEASE_CRITERIA-RU.md) остаётся открытым, [решение PL008](PL008_DECISION-RU.md) о приостановке выпуска сохраняется.
