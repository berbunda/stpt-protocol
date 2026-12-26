# Индекс обязательных требований PL006

446 вхождений обязательных ключевых слов на 243 строках. Исключены 8 метаязыковых упоминаний.
Каждую строку читать слева направо. M означает MUST, N означает MUST NOT. Используется L с номером строки и порядковым номером с единицы, например L63.1.
Для каждой применимой роли использовать полный пункт и его условия. См. [процедуру и результаты проверки](PL006_REVIEW-RU.md).
Маршруты указывают доказательства для проверки. Они не выносят положительный вердикт.

SHA-256 индексируемых строк английской спецификации, соединённых через LF без завершающего перевода строки: `96ccd529b8ad83352bf128ef9a0b59d0872d8e1bedb0383635b3704b104e9077`.

| Строка источника | Раздел | Упорядоченные метки | PK003 | Проверка в stpt/src |
|---|---|---|---|---|
| [63](../specs_en/PROTOCOL.md#L63) | 0.1 | N | T08 W02 H05 | control.rs, wire.rs |
| [67](../specs_en/PROTOCOL.md#L67) | 0.2 | M | T08 W02 H05 | control.rs, wire.rs |
| [68](../specs_en/PROTOCOL.md#L68) | 0.2 | M | T08 W02 H05 | control.rs, wire.rs |
| [154](../specs_en/PROTOCOL.md#L154) | 5 | N | T07 | hello.rs, pl006.rs |
| [157](../specs_en/PROTOCOL.md#L157) | 5 | N | T07 | hello.rs, pl006.rs |
| [158](../specs_en/PROTOCOL.md#L158) | 5 | N | T07 | hello.rs, pl006.rs |
| [167](../specs_en/PROTOCOL.md#L167) | 6.1 | M | T01 S04 | quic.rs |
| [168](../specs_en/PROTOCOL.md#L168) | 6.1 | N | T01 S04 | quic.rs |
| [173](../specs_en/PROTOCOL.md#L173) | 6.2 | M | T01 T02 T03 | tls.rs, quic.rs |
| [174](../specs_en/PROTOCOL.md#L174) | 6.2 | M M | T01 T02 T03 | tls.rs, quic.rs |
| [175](../specs_en/PROTOCOL.md#L175) | 6.2 | M | T01 T02 T03 | tls.rs, quic.rs |
| [176](../specs_en/PROTOCOL.md#L176) | 6.2 | M M | T01 T02 T03 | tls.rs, quic.rs |
| [177](../specs_en/PROTOCOL.md#L177) | 6.2 | N N | T01 T02 T03 | tls.rs, quic.rs |
| [178](../specs_en/PROTOCOL.md#L178) | 6.2 | M N N | T01 T02 T03 | tls.rs, quic.rs |
| [181](../specs_en/PROTOCOL.md#L181) | 6.3 | M M M | T03 | tls.rs, client.rs, quic.rs |
| [182](../specs_en/PROTOCOL.md#L182) | 6.3 | N | T03 | tls.rs, client.rs, quic.rs |
| [186](../specs_en/PROTOCOL.md#L186) | 6.4 | N | T03 | tls.rs, client.rs, quic.rs |
| [188](../specs_en/PROTOCOL.md#L188) | 6.4 | N | T03 | tls.rs, client.rs, quic.rs |
| [192](../specs_en/PROTOCOL.md#L192) | 6.5 | N N N | T03 | tls.rs, client.rs, quic.rs |
| [196](../specs_en/PROTOCOL.md#L196) | 6.6 | N | T09 T10 | destination.rs, config.rs, cli.rs |
| [197](../specs_en/PROTOCOL.md#L197) | 6.6 | M | T09 T10 | destination.rs, config.rs, cli.rs |
| [213](../specs_en/PROTOCOL.md#L213) | 6.7 | M M M | T01 T02 T03 | tls.rs, quic.rs |
| [217](../specs_en/PROTOCOL.md#L217) | 6.7 | M | T01 T02 T03 | tls.rs, quic.rs |
| [222](../specs_en/PROTOCOL.md#L222) | 7.1 | M | W01 W02 | cbor.rs, wire.rs |
| [232](../specs_en/PROTOCOL.md#L232) | 7.2 | N | W01 W02 | cbor.rs, wire.rs |
| [233](../specs_en/PROTOCOL.md#L233) | 7.2 | M M | W01 W02 | cbor.rs, wire.rs |
| [248](../specs_en/PROTOCOL.md#L248) | 7.3 | M N M | W01 W02 | cbor.rs, wire.rs |
| [251](../specs_en/PROTOCOL.md#L251) | 7.4 | M | W01 W02 | cbor.rs, wire.rs |
| [252](../specs_en/PROTOCOL.md#L252) | 7.4 | M | W01 W02 | cbor.rs, wire.rs |
| [267](../specs_en/PROTOCOL.md#L267) | 8.1 | M | T06 W05 | quic.rs, server.rs, client.rs |
| [274](../specs_en/PROTOCOL.md#L274) | 8.2 | M | T06 W05 | quic.rs, server.rs, client.rs |
| [275](../specs_en/PROTOCOL.md#L275) | 8.2 | M | T06 W05 | quic.rs, server.rs, client.rs |
| [276](../specs_en/PROTOCOL.md#L276) | 8.2 | M | T06 W05 | quic.rs, server.rs, client.rs |
| [316](../specs_en/PROTOCOL.md#L316) | 8.4 | M | W04 | requests.rs, control.rs |
| [325](../specs_en/PROTOCOL.md#L325) | 9.1 | M M | T04 | identity.rs, trust.rs, client.rs |
| [331](../specs_en/PROTOCOL.md#L331) | 9.2 | M M | T04 | identity.rs, trust.rs, client.rs |
| [335](../specs_en/PROTOCOL.md#L335) | 9.3 | M | T04 | identity.rs, trust.rs, client.rs |
| [336](../specs_en/PROTOCOL.md#L336) | 9.3 | M M | T04 | identity.rs, trust.rs, client.rs |
| [337](../specs_en/PROTOCOL.md#L337) | 9.3 | M M N | T04 | identity.rs, trust.rs, client.rs |
| [338](../specs_en/PROTOCOL.md#L338) | 9.3 | N | T04 | identity.rs, trust.rs, client.rs |
| [345](../specs_en/PROTOCOL.md#L345) | 9.4 | M M | T04 T05 | rotation.rs, tls.rs, trust.rs |
| [354](../specs_en/PROTOCOL.md#L354) | 9.5 | M M M | T04 T05 | rotation.rs, tls.rs, trust.rs |
| [360](../specs_en/PROTOCOL.md#L360) | 9.6 | M M | A04 | pki.rs, tls.rs |
| [362](../specs_en/PROTOCOL.md#L362) | 9.6 | M | A04 | pki.rs, tls.rs |
| [364](../specs_en/PROTOCOL.md#L364) | 9.6 | M | A04 | pki.rs, tls.rs |
| [366](../specs_en/PROTOCOL.md#L366) | 9.6 | N | A04 | pki.rs, tls.rs |
| [370](../specs_en/PROTOCOL.md#L370) | 9.7 | M | T04 T05 | destination.rs, trust.rs, rotation.rs |
| [372](../specs_en/PROTOCOL.md#L372) | 9.7 | N | T04 T05 | destination.rs, trust.rs, rotation.rs |
| [374](../specs_en/PROTOCOL.md#L374) | 9.7 | N | T04 T05 | destination.rs, trust.rs, rotation.rs |
| [375](../specs_en/PROTOCOL.md#L375) | 9.7 | M | T04 T05 | destination.rs, trust.rs, rotation.rs |
| [376](../specs_en/PROTOCOL.md#L376) | 9.7 | M | T04 T05 | destination.rs, trust.rs, rotation.rs |
| [377](../specs_en/PROTOCOL.md#L377) | 9.7 | M | T04 T05 | destination.rs, trust.rs, rotation.rs |
| [394](../specs_en/PROTOCOL.md#L394) | 10.1 | N | T06 W05 | quic.rs, server.rs, client.rs |
| [423](../specs_en/PROTOCOL.md#L423) | 10.2 | N | T06 T07 T08 | hello.rs, server.rs, client.rs |
| [427](../specs_en/PROTOCOL.md#L427) | 10.3 | N | W01 | wire.rs, hello.rs |
| [441](../specs_en/PROTOCOL.md#L441) | 11.1 | M M | T07 | hello.rs, pl006.rs |
| [448](../specs_en/PROTOCOL.md#L448) | 11.2 | N | T07 T08 W01 | hello.rs, control.rs, pl006_client.rs, pl006_server.rs |
| [449](../specs_en/PROTOCOL.md#L449) | 11.2 | M | T07 T08 W01 | hello.rs, control.rs, pl006_client.rs, pl006_server.rs |
| [492](../specs_en/PROTOCOL.md#L492) | 11.4 | N | T07 T08 W01 | hello.rs, control.rs, pl006_client.rs, pl006_server.rs |
| [493](../specs_en/PROTOCOL.md#L493) | 11.4 | M | T07 T08 W01 | hello.rs, control.rs, pl006_client.rs, pl006_server.rs |
| [495](../specs_en/PROTOCOL.md#L495) | 11.4 | N | T07 T08 W01 | hello.rs, control.rs, pl006_client.rs, pl006_server.rs |
| [502](../specs_en/PROTOCOL.md#L502) | 11.5 | M N | T07 T08 W01 | hello.rs, control.rs, pl006_client.rs, pl006_server.rs |
| [514](../specs_en/PROTOCOL.md#L514) | 12.1 | M M M | A01 A02 | auth.rs, authorized.rs, server.rs |
| [572](../specs_en/PROTOCOL.md#L572) | 12.4 | N | A01 A02 | auth.rs, authorized.rs, server.rs |
| [573](../specs_en/PROTOCOL.md#L573) | 12.4 | M | A01 A02 | auth.rs, authorized.rs, server.rs |
| [597](../specs_en/PROTOCOL.md#L597) | 12.6 | M | A03 | authorized.rs, authorization_service.rs |
| [605](../specs_en/PROTOCOL.md#L605) | 12.8 | M N N | A04 | pki.rs, auth.rs, authorized.rs |
| [619](../specs_en/PROTOCOL.md#L619) | 13.1 | M N | W03 W04 W05 | wire.rs, control.rs, server.rs |
| [621](../specs_en/PROTOCOL.md#L621) | 13.1 | N | W03 W04 W05 | wire.rs, control.rs, server.rs |
| [622](../specs_en/PROTOCOL.md#L622) | 13.1 | M | W03 W04 W05 | wire.rs, control.rs, server.rs |
| [666](../specs_en/PROTOCOL.md#L666) | 13.4 | M N | W02 H05 | wire.rs, server.rs, config.rs |
| [667](../specs_en/PROTOCOL.md#L667) | 13.4 | M | W02 H05 | wire.rs, server.rs, config.rs |
| [702](../specs_en/PROTOCOL.md#L702) | 14.3 | N M | S01 | terminal.rs, session.rs, client.rs |
| [725](../specs_en/PROTOCOL.md#L725) | 14.3 | N | S01 | terminal.rs, session.rs, client.rs |
| [726](../specs_en/PROTOCOL.md#L726) | 14.3 | N | S01 | terminal.rs, session.rs, client.rs |
| [773](../specs_en/PROTOCOL.md#L773) | 14.6 | N N | S01 | terminal.rs, session.rs, client.rs |
| [783](../specs_en/PROTOCOL.md#L783) | 14.6 | N | S01 | terminal.rs, session.rs, client.rs |
| [786](../specs_en/PROTOCOL.md#L786) | 14.6 | N | S01 | terminal.rs, session.rs, client.rs |
| [787](../specs_en/PROTOCOL.md#L787) | 14.6 | N | S01 | terminal.rs, session.rs, client.rs |
| [811](../specs_en/PROTOCOL.md#L811) | 14.7 | N | S01 | terminal.rs, session.rs, client.rs |
| [812](../specs_en/PROTOCOL.md#L812) | 14.7 | M | S01 | terminal.rs, session.rs, client.rs |
| [813](../specs_en/PROTOCOL.md#L813) | 14.7 | N N | S01 | terminal.rs, session.rs, client.rs |
| [818](../specs_en/PROTOCOL.md#L818) | 14.7 | N | S01 | terminal.rs, session.rs, client.rs |
| [876](../specs_en/PROTOCOL.md#L876) | 14.9 | M N | S01 | terminal.rs, session.rs, client.rs |
| [929](../specs_en/PROTOCOL.md#L929) | 15.2 | M | S02 S04 | session.rs, authorized.rs |
| [946](../specs_en/PROTOCOL.md#L946) | 15.5 | M | S02 S04 | session.rs, authorized.rs |
| [1015](../specs_en/PROTOCOL.md#L1015) | 15.9 | N | S02 S03 S06 | session.rs, attachment.rs |
| [1112](../specs_en/PROTOCOL.md#L1112) | 15.11 | M M | S05 | buffer.rs, session_output.rs |
| [1114](../specs_en/PROTOCOL.md#L1114) | 15.11 | M | S05 | buffer.rs, session_output.rs |
| [1121](../specs_en/PROTOCOL.md#L1121) | 15.12 | N N | S04 | client.rs, session.rs, pl006_client.rs, pl006_server.rs |
| [1131](../specs_en/PROTOCOL.md#L1131) | 16.1 | N | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1145](../specs_en/PROTOCOL.md#L1145) | 16.2 | M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1165](../specs_en/PROTOCOL.md#L1165) | 16.2 | N | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1168](../specs_en/PROTOCOL.md#L1168) | 16.2 | N | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1172](../specs_en/PROTOCOL.md#L1172) | 16.3 | M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1174](../specs_en/PROTOCOL.md#L1174) | 16.3 | N M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1175](../specs_en/PROTOCOL.md#L1175) | 16.3 | M M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1180](../specs_en/PROTOCOL.md#L1180) | 16.4 | N | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1181](../specs_en/PROTOCOL.md#L1181) | 16.4 | N | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1233](../specs_en/PROTOCOL.md#L1233) | 16.5 | N | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1235](../specs_en/PROTOCOL.md#L1235) | 16.5 | M M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1237](../specs_en/PROTOCOL.md#L1237) | 16.5 | M M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1251](../specs_en/PROTOCOL.md#L1251) | 16.6 | N | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1253](../specs_en/PROTOCOL.md#L1253) | 16.6 | M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1254](../specs_en/PROTOCOL.md#L1254) | 16.6 | M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1255](../specs_en/PROTOCOL.md#L1255) | 16.6 | M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1256](../specs_en/PROTOCOL.md#L1256) | 16.6 | N M | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1282](../specs_en/PROTOCOL.md#L1282) | 16.7 | N | F01 T08 | files.rs, file_protocol.rs, file_worker.rs |
| [1286](../specs_en/PROTOCOL.md#L1286) | 16.8 | N M N | F02 F05 | file_worker.rs, file_storage_unix.rs, file_storage_windows.rs |
| [1289](../specs_en/PROTOCOL.md#L1289) | 16.8 | M M | F02 F05 | file_worker.rs, file_storage_unix.rs, file_storage_windows.rs |
| [1290](../specs_en/PROTOCOL.md#L1290) | 16.8 | M N | F02 F05 | file_worker.rs, file_storage_unix.rs, file_storage_windows.rs |
| [1291](../specs_en/PROTOCOL.md#L1291) | 16.8 | N | F02 F05 | file_worker.rs, file_storage_unix.rs, file_storage_windows.rs |
| [1294](../specs_en/PROTOCOL.md#L1294) | 16.9 | M N | F02 F05 | file_worker.rs, file_storage_unix.rs, file_storage_windows.rs |
| [1295](../specs_en/PROTOCOL.md#L1295) | 16.9 | M | F02 F05 | file_worker.rs, file_storage_unix.rs, file_storage_windows.rs |
| [1297](../specs_en/PROTOCOL.md#L1297) | 16.9 | M | F02 F05 | file_worker.rs, file_storage_unix.rs, file_storage_windows.rs |
| [1333](../specs_en/PROTOCOL.md#L1333) | 16.10 | M M M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1334](../specs_en/PROTOCOL.md#L1334) | 16.10 | M M M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1335](../specs_en/PROTOCOL.md#L1335) | 16.10 | M N | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1336](../specs_en/PROTOCOL.md#L1336) | 16.10 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1337](../specs_en/PROTOCOL.md#L1337) | 16.10 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1338](../specs_en/PROTOCOL.md#L1338) | 16.10 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1342](../specs_en/PROTOCOL.md#L1342) | 16.11 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1344](../specs_en/PROTOCOL.md#L1344) | 16.11 | M M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1345](../specs_en/PROTOCOL.md#L1345) | 16.11 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1347](../specs_en/PROTOCOL.md#L1347) | 16.11 | N | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1360](../specs_en/PROTOCOL.md#L1360) | 16.12 | N | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1361](../specs_en/PROTOCOL.md#L1361) | 16.12 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1374](../specs_en/PROTOCOL.md#L1374) | 16.12 | M N | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1375](../specs_en/PROTOCOL.md#L1375) | 16.12 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1376](../specs_en/PROTOCOL.md#L1376) | 16.12 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1378](../specs_en/PROTOCOL.md#L1378) | 16.12 | N | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1381](../specs_en/PROTOCOL.md#L1381) | 16.13 | M M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1382](../specs_en/PROTOCOL.md#L1382) | 16.13 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1384](../specs_en/PROTOCOL.md#L1384) | 16.13 | M | F02 F03 | file_protocol.rs, file_worker.rs, file_client.rs |
| [1387](../specs_en/PROTOCOL.md#L1387) | 16.14 | M M | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1405](../specs_en/PROTOCOL.md#L1405) | 16.14 | M M | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1406](../specs_en/PROTOCOL.md#L1406) | 16.14 | M M M | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1407](../specs_en/PROTOCOL.md#L1407) | 16.14 | N | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1411](../specs_en/PROTOCOL.md#L1411) | 16.15 | M M | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1413](../specs_en/PROTOCOL.md#L1413) | 16.15 | N | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1416](../specs_en/PROTOCOL.md#L1416) | 16.16 | M | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1417](../specs_en/PROTOCOL.md#L1417) | 16.16 | M | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1418](../specs_en/PROTOCOL.md#L1418) | 16.16 | M M | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1420](../specs_en/PROTOCOL.md#L1420) | 16.16 | M M N | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1421](../specs_en/PROTOCOL.md#L1421) | 16.16 | M M | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1422](../specs_en/PROTOCOL.md#L1422) | 16.16 | M M M | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1425](../specs_en/PROTOCOL.md#L1425) | 16.17 | N | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1427](../specs_en/PROTOCOL.md#L1427) | 16.17 | M N | F04 F05 | file_resume.rs, file_checkpoint.rs, file_worker.rs |
| [1439](../specs_en/PROTOCOL.md#L1439) | 16.18 | M M | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1440](../specs_en/PROTOCOL.md#L1440) | 16.18 | M N | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1441](../specs_en/PROTOCOL.md#L1441) | 16.18 | N | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1442](../specs_en/PROTOCOL.md#L1442) | 16.18 | M N M M | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1443](../specs_en/PROTOCOL.md#L1443) | 16.18 | M M | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1444](../specs_en/PROTOCOL.md#L1444) | 16.18 | N M | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1445](../specs_en/PROTOCOL.md#L1445) | 16.18 | M M | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1472](../specs_en/PROTOCOL.md#L1472) | 16.19 | M | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1474](../specs_en/PROTOCOL.md#L1474) | 16.19 | M M | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1475](../specs_en/PROTOCOL.md#L1475) | 16.19 | M M M | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1479](../specs_en/PROTOCOL.md#L1479) | 16.20 | M M | F01 F05 | file_protocol.rs, file_storage_windows.rs, file_storage_unix.rs |
| [1488](../specs_en/PROTOCOL.md#L1488) | 17.1 | M N M | P01 P02 | consent.rs, permissions.rs, reverse.rs |
| [1490](../specs_en/PROTOCOL.md#L1490) | 17.1 | M M M M N | P01 P02 | consent.rs, permissions.rs, reverse.rs |
| [1492](../specs_en/PROTOCOL.md#L1492) | 17.1 | M | P01 P02 | consent.rs, permissions.rs, reverse.rs |
| [1496](../specs_en/PROTOCOL.md#L1496) | 17.2 | N N | P01 P02 | consent.rs, permissions.rs, reverse.rs |
| [1498](../specs_en/PROTOCOL.md#L1498) | 17.2 | M M M M N | P01 P02 | consent.rs, permissions.rs, reverse.rs |
| [1500](../specs_en/PROTOCOL.md#L1500) | 17.2 | M M N M N | P01 P02 | consent.rs, permissions.rs, reverse.rs |
| [1504](../specs_en/PROTOCOL.md#L1504) | 17.3 | M M M N | P01 P02 | consent.rs, permissions.rs, reverse.rs |
| [1506](../specs_en/PROTOCOL.md#L1506) | 17.3 | N M | P01 P02 | consent.rs, permissions.rs, reverse.rs |
| [1510](../specs_en/PROTOCOL.md#L1510) | 17.4 | M N M | P01 | session_local_linux.rs, session_local_windows.rs, session_registry.rs |
| [1512](../specs_en/PROTOCOL.md#L1512) | 17.4 | M | P01 | session_local_linux.rs, session_local_windows.rs, session_registry.rs |
| [1521](../specs_en/PROTOCOL.md#L1521) | 17.4 | N | P01 | session_local_linux.rs, session_local_windows.rs, session_registry.rs |
| [1523](../specs_en/PROTOCOL.md#L1523) | 17.4 | M M N | P01 | session_local_linux.rs, session_local_windows.rs, session_registry.rs |
| [1525](../specs_en/PROTOCOL.md#L1525) | 17.4 | M | P01 | session_local_linux.rs, session_local_windows.rs, session_registry.rs |
| [1527](../specs_en/PROTOCOL.md#L1527) | 17.4 | M M M M M M N N M N | P01 | session_local_linux.rs, session_local_windows.rs, session_registry.rs |
| [1531](../specs_en/PROTOCOL.md#L1531) | 17.5 | M | T08 P01 | hello.rs, reverse.rs |
| [1548](../specs_en/PROTOCOL.md#L1548) | 17.5 | N | T08 P01 | hello.rs, reverse.rs |
| [1554](../specs_en/PROTOCOL.md#L1554) | 17.6 | N | P02 P03 | reverse.rs, permissions.rs |
| [1564](../specs_en/PROTOCOL.md#L1564) | 17.7 | M M M | P02 P03 | reverse.rs, permissions.rs |
| [1566](../specs_en/PROTOCOL.md#L1566) | 17.7 | N | P02 P03 | reverse.rs, permissions.rs |
| [1570](../specs_en/PROTOCOL.md#L1570) | 17.7 | N | P02 P03 | reverse.rs, permissions.rs |
| [1574](../specs_en/PROTOCOL.md#L1574) | 17.8 | M M | P04 | fuse_mount.rs, reverse.rs, permissions.rs |
| [1580](../specs_en/PROTOCOL.md#L1580) | 17.8 | M M | P04 | fuse_mount.rs, reverse.rs, permissions.rs |
| [1608](../specs_en/PROTOCOL.md#L1608) | 17.10 | M M | P04 | fuse_mount.rs, reverse.rs, permissions.rs |
| [1610](../specs_en/PROTOCOL.md#L1610) | 17.10 | M N N M | P04 | fuse_mount.rs, reverse.rs, permissions.rs |
| [1619](../specs_en/PROTOCOL.md#L1619) | 18.1 | N | T08 R01 | forwarding.rs, hello.rs |
| [1621](../specs_en/PROTOCOL.md#L1621) | 18.1 | N | T08 R01 | forwarding.rs, hello.rs |
| [1636](../specs_en/PROTOCOL.md#L1636) | 18.2 | M M | T08 R01 | forwarding.rs, hello.rs |
| [1638](../specs_en/PROTOCOL.md#L1638) | 18.2 | M M N | T08 R01 | forwarding.rs, hello.rs |
| [1648](../specs_en/PROTOCOL.md#L1648) | 18.3 | M M M | T08 R01 | forwarding.rs, hello.rs |
| [1650](../specs_en/PROTOCOL.md#L1650) | 18.3 | N M M | T08 R01 | forwarding.rs, hello.rs |
| [1675](../specs_en/PROTOCOL.md#L1675) | 18.4 | M M | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1677](../specs_en/PROTOCOL.md#L1677) | 18.4 | N M N | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1681](../specs_en/PROTOCOL.md#L1681) | 18.4 | M M M | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1703](../specs_en/PROTOCOL.md#L1703) | 18.5 | M M | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1705](../specs_en/PROTOCOL.md#L1705) | 18.5 | N | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1707](../specs_en/PROTOCOL.md#L1707) | 18.5 | N | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1716](../specs_en/PROTOCOL.md#L1716) | 18.6 | N M N | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1720](../specs_en/PROTOCOL.md#L1720) | 18.6 | N | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1723](../specs_en/PROTOCOL.md#L1723) | 18.7 | M | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1738](../specs_en/PROTOCOL.md#L1738) | 18.7 | M N N | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1740](../specs_en/PROTOCOL.md#L1740) | 18.7 | M M N | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1742](../specs_en/PROTOCOL.md#L1742) | 18.7 | M M M M M | R01 R02 | forwarding/runtime.rs, forwarding.rs |
| [1745](../specs_en/PROTOCOL.md#L1745) | 18.8 | M N M M N M | R01 R02 R03 | forwarding.rs, forwarding/runtime.rs |
| [1747](../specs_en/PROTOCOL.md#L1747) | 18.8 | M N N M | R01 R02 R03 | forwarding.rs, forwarding/runtime.rs |
| [1749](../specs_en/PROTOCOL.md#L1749) | 18.8 | M M N M | R01 R02 R03 | forwarding.rs, forwarding/runtime.rs |
| [1751](../specs_en/PROTOCOL.md#L1751) | 18.8 | M N M | R01 R02 R03 | forwarding.rs, forwarding/runtime.rs |
| [1754](../specs_en/PROTOCOL.md#L1754) | 18.9 | M | R01 R02 R03 | forwarding.rs, forwarding/runtime.rs |
| [1756](../specs_en/PROTOCOL.md#L1756) | 18.9 | M N | R01 R02 R03 | forwarding.rs, forwarding/runtime.rs |
| [1767](../specs_en/PROTOCOL.md#L1767) | 19.1 | M | H01 | audit.rs, server.rs |
| [1779](../specs_en/PROTOCOL.md#L1779) | 19.1 | M M M M M M N | H01 | audit.rs, server.rs |
| [1781](../specs_en/PROTOCOL.md#L1781) | 19.1 | M M N | H01 | audit.rs, server.rs |
| [1785](../specs_en/PROTOCOL.md#L1785) | 19.2 | M M | H01 | audit.rs, server.rs |
| [1787](../specs_en/PROTOCOL.md#L1787) | 19.2 | M M M M M M M M | H01 | audit.rs, server.rs |
| [1789](../specs_en/PROTOCOL.md#L1789) | 19.2 | M M | H01 | audit.rs, server.rs |
| [1793](../specs_en/PROTOCOL.md#L1793) | 19.3 | M M M N | H01 | audit.rs, server.rs |
| [1795](../specs_en/PROTOCOL.md#L1795) | 19.3 | M M N | H01 | audit.rs, server.rs |
| [1797](../specs_en/PROTOCOL.md#L1797) | 19.3 | M N | H01 | audit.rs, server.rs |
| [1801](../specs_en/PROTOCOL.md#L1801) | 19.4 | M M N N | H02 | audit.rs, session_output.rs |
| [1805](../specs_en/PROTOCOL.md#L1805) | 19.4 | M | H02 | audit.rs, session_output.rs |
| [1808](../specs_en/PROTOCOL.md#L1808) | 19.4 | M N M | H02 | audit.rs, session_output.rs |
| [1810](../specs_en/PROTOCOL.md#L1810) | 19.4 | M M | H02 | audit.rs, session_output.rs |
| [1812](../specs_en/PROTOCOL.md#L1812) | 19.4 | M | H02 | audit.rs, session_output.rs |
| [1816](../specs_en/PROTOCOL.md#L1816) | 19.5 | M M M | H02 H04 | history.rs, session.rs |
| [1818](../specs_en/PROTOCOL.md#L1818) | 19.5 | M N | H02 H04 | history.rs, session.rs |
| [1820](../specs_en/PROTOCOL.md#L1820) | 19.5 | M N | H02 H04 | history.rs, session.rs |
| [1822](../specs_en/PROTOCOL.md#L1822) | 19.5 | M N N | H02 H04 | history.rs, session.rs |
| [1843](../specs_en/PROTOCOL.md#L1843) | 19.6 | M | H03 H04 | history.rs, control.rs |
| [1845](../specs_en/PROTOCOL.md#L1845) | 19.6 | M M N | H03 H04 | history.rs, control.rs |
| [1847](../specs_en/PROTOCOL.md#L1847) | 19.6 | M | H03 H04 | history.rs, control.rs |
| [1849](../specs_en/PROTOCOL.md#L1849) | 19.6 | M M | H03 H04 | history.rs, control.rs |
| [1908](../specs_en/PROTOCOL.md#L1908) | PJ003 | N | S07 | terminal_filter.rs, terminal_restoration.rs, console.rs |
| [1918](../specs_en/PROTOCOL.md#L1918) | PJ003 | M M | S07 | terminal_filter.rs, terminal_restoration.rs, console.rs |
| [1926](../specs_en/PROTOCOL.md#L1926) | PJ003 | M | S07 | terminal_filter.rs, terminal_restoration.rs, console.rs |
| [1930](../specs_en/PROTOCOL.md#L1930) | PJ003 | M | S07 | terminal_filter.rs, terminal_restoration.rs, console.rs |
| [1952](../specs_en/PROTOCOL.md#L1952) | PJ003 | M M | S07 | terminal_filter.rs, terminal_restoration.rs, console.rs |
| [1954](../specs_en/PROTOCOL.md#L1954) | PJ003 | M | S07 | terminal_filter.rs, terminal_restoration.rs, console.rs |
| [1963](../specs_en/PROTOCOL.md#L1963) | PJ003 | N M | S07 | terminal_filter.rs, terminal_restoration.rs, console.rs |
| [1981](../specs_en/PROTOCOL.md#L1981) | PJ003 | M | S07 | terminal_filter.rs, terminal_restoration.rs, console.rs |
| [1983](../specs_en/PROTOCOL.md#L1983) | PJ003 | M M | S07 | terminal_filter.rs, terminal_restoration.rs, console.rs |
| [2029](../specs_en/PROTOCOL.md#L2029) | PJ005 | M M N | S08 S09 | cover.rs, terminal.rs |
| [2040](../specs_en/PROTOCOL.md#L2040) | PJ005 | M M M | S08 S09 | cover.rs, terminal.rs |
| [2042](../specs_en/PROTOCOL.md#L2042) | PJ005 | N | S08 S09 | cover.rs, terminal.rs |
| [2044](../specs_en/PROTOCOL.md#L2044) | PJ005 | M | S08 S09 | cover.rs, terminal.rs |
| [2046](../specs_en/PROTOCOL.md#L2046) | PJ005 | N N | S08 S09 | cover.rs, terminal.rs |
