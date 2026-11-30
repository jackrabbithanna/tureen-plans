## (a) Cold: no daemon, a client starts one (ms: median (min to max; p95; n))

| Segment | new folder | existing, empty | large |
| --- | --- | --- | --- |
| client interpreter start | 22.9 (21.4 to 23.9; p95 23.9; n=10) | 22.5 (21.8 to 23.7; p95 23.7; n=10) | 22.5 (22.0 to 23.1; p95 23.1; n=10) |
| client imports | 273.0 (266.9 to 289.5; p95 289.5; n=10) | 271.9 (266.6 to 282.5; p95 282.5; n=10) | 269.5 (265.9 to 285.1; p95 285.1; n=10) |
| first connect fails, daemon spawned | 0.3 (0.3 to 0.3; p95 0.3; n=10) | 0.3 (0.3 to 0.3; p95 0.3; n=10) | 0.3 (0.3 to 0.3; p95 0.3; n=10) |
| daemon interpreter start | 22.3 (21.4 to 22.9; p95 22.9; n=10) | 22.2 (21.7 to 22.6; p95 22.6; n=10) | 22.4 (22.1 to 23.4; p95 23.4; n=10) |
| daemon imports (src.daemon, src.runtime) | 359.9 (349.1 to 377.8; p95 377.8; n=10) | 358.6 (350.3 to 423.2; p95 423.2; n=10) | 360.6 (350.3 to 377.3; p95 377.3; n=10) |
| test scaffolding (not the product) | 11.8 (11.1 to 12.2; p95 12.2; n=10) | 11.7 (11.0 to 12.4; p95 12.4; n=10) | 11.9 (11.1 to 12.1; p95 12.1; n=10) |
| locks, log, records | 7.0 (6.7 to 7.3; p95 7.3; n=10) | 6.8 (6.6 to 7.4; p95 7.4; n=10) | 6.9 (6.7 to 7.5; p95 7.5; n=10) |
| store open (Runtime.start) | 95.7 (85.5 to 101.7; p95 101.7; n=10) | 15.8 (15.3 to 61.9; p95 61.9; n=10) | 16.1 (15.7 to 16.5; p95 16.5; n=10) |
| to listening | 2.0 (1.8 to 2.1; p95 2.1; n=10) | 1.5 (1.3 to 1.5; p95 1.5; n=10) | 2.8 (2.6 to 3.2; p95 3.2; n=10) |
| listening to connected (client polls every 50 ms) | 9.6 (1.2 to 45.3; p95 45.3; n=10) | 36.8 (19.5 to 46.2; p95 46.2; n=10) | 33.1 (14.5 to 44.1; p95 44.1; n=10) |
| initialize | 2.2 (1.6 to 3.3; p95 3.3; n=10) | 2.3 (1.7 to 2.5; p95 2.5; n=10) | 2.3 (1.6 to 2.3; p95 2.3; n=10) |
| first call (sessions/list, limit 1) | 3.0 (2.7 to 3.8; p95 3.8; n=10) | 3.3 (2.6 to 3.7; p95 3.7; n=10) | 6.9 (5.6 to 7.4; p95 7.4; n=10) |
| TOTAL: spawn to answer | 808.6 (798.7 to 856.0; p95 856.0; n=10) | 756.3 (749.2 to 809.6; p95 809.6; n=10) | 755.1 (750.4 to 769.5; p95 769.5; n=10) |
| spawn to client exit | 891.4 (880.6 to 944.6; p95 944.6; n=10) | 839.8 (832.6 to 892.1; p95 892.1; n=10) | 838.4 (832.7 to 861.4; p95 861.4; n=10) |

| TOTAL less the scaffolding, run by run | 796.9 (786.7 to 843.8; p95 843.8; n=10) | 744.9 (737.5 to 797.2; p95 797.2; n=10) | 743.2 (738.3 to 758.4; p95 758.4; n=10) |

Daemon exit after the client exited (grace 0.5 s): 542.0 (532.6 to 597.2; p95 594.6; n=30)

## (b) Warm: the daemon running

| Segment | existing, empty | large |
| --- | --- | --- |
| client interpreter start | 22.7 (21.9 to 24.1; p95 24.1; n=10) | 22.9 (22.5 to 24.7; p95 24.7; n=10) |
| client imports | 272.2 (265.5 to 278.4; p95 278.4; n=10) | 272.5 (265.9 to 287.9; p95 287.9; n=10) |
| connect | 1.0 (0.9 to 1.0; p95 1.0; n=10) | 0.9 (0.9 to 1.0; p95 1.0; n=10) |
| initialize | 1.0 (0.9 to 1.2; p95 1.2; n=10) | 0.9 (0.9 to 1.0; p95 1.0; n=10) |
| first call | 1.8 (1.8 to 2.0; p95 2.0; n=10) | 5.3 (5.0 to 5.5; p95 5.5; n=10) |
| TOTAL: spawn to answer | 298.8 (291.2 to 304.7; p95 304.7; n=10) | 302.7 (295.8 to 318.4; p95 318.4; n=10) |
| spawn to exit | 382.3 (373.1 to 387.9; p95 387.9; n=10) | 385.7 (380.1 to 401.8; p95 401.8; n=10) |

## (c) The window's start path to its context ready

| Segment | no daemon, empty | no daemon, large | daemon running, empty | daemon running, large |
| --- | --- | --- | --- | --- |
| interpreter start | 22.9 (21.8 to 23.9; p95 23.9; n=10) | 23.1 (22.1 to 23.5; p95 23.5; n=10) | 23.0 (22.6 to 24.1; p95 24.1; n=10) | 23.4 (22.7 to 24.5; p95 24.5; n=10) |
| gi, Gtk, Adw, resource | 178.6 (174.8 to 185.3; p95 185.3; n=10) | 177.6 (174.8 to 183.6; p95 183.6; n=10) | 176.5 (174.1 to 183.1; p95 183.1; n=10) | 178.6 (174.3 to 182.5; p95 182.5; n=10) |
| import src.main | 197.2 (192.3 to 205.1; p95 205.1; n=10) | 195.9 (192.3 to 206.4; p95 206.4; n=10) | 196.7 (192.6 to 201.5; p95 201.5; n=10) | 198.2 (192.2 to 200.6; p95 200.6; n=10) |
| to daemon spawned | 10.3 (9.7 to 11.2; p95 11.2; n=10) | 10.2 (9.7 to 11.6; p95 11.6; n=10) | n=0 | n=0 |
| daemon interpreter start | 22.2 (21.4 to 23.0; p95 23.0; n=10) | 22.2 (21.7 to 23.8; p95 23.8; n=10) | n=0 | n=0 |
| daemon imports | 352.5 (351.0 to 358.7; p95 358.7; n=10) | 357.6 (350.7 to 366.6; p95 366.6; n=10) | n=0 | n=0 |
| test scaffolding | 11.5 (11.1 to 12.4; p95 12.4; n=10) | 11.5 (11.0 to 12.3; p95 12.3; n=10) | n=0 | n=0 |
| store open | 16.0 (15.1 to 16.4; p95 16.4; n=10) | 16.0 (15.3 to 17.1; p95 17.1; n=10) | n=0 | n=0 |
| listening to connected | 43.6 (35.8 to 46.5; p95 46.5; n=10) | 36.0 (24.4 to 43.9; p95 43.9; n=10) | n=0 | n=0 |
| connected (warm: from imported) | 464.1 (463.5 to 464.8; p95 464.8; n=10) | 463.9 (463.4 to 465.4; p95 465.4; n=10) | 10.7 (10.4 to 12.2; p95 12.2; n=10) | 10.9 (10.7 to 11.7; p95 11.7; n=10) |
| attached (incl. initialize) | 3.7 (2.9 to 3.9; p95 3.9; n=10) | 3.7 (2.8 to 4.2; p95 4.2; n=10) | 1.7 (1.6 to 1.9; p95 1.9; n=10) | 1.7 (1.6 to 1.8; p95 1.8; n=10) |
| directory loaded (hosts/list, collections/list) | 5.5 (4.6 to 5.8; p95 5.8; n=10) | 5.5 (4.7 to 6.2; p95 6.2; n=10) | 4.6 (4.2 to 4.9; p95 4.9; n=10) | 4.7 (4.4 to 5.1; p95 5.1; n=10) |
| TOTAL: spawn to context ready | 872.2 (862.4 to 888.2; p95 888.2; n=10) | 869.9 (862.3 to 888.6; p95 888.6; n=10) | 415.2 (407.3 to 423.8; p95 423.8; n=10) | 417.2 (406.6 to 423.5; p95 423.5; n=10) |

Window process at context ready, PSS KiB: 66690 median (min 64418, max 68581, n=40); RSS median 78704
Client process at its answer, PSS KiB: median 38058 (min 36442, max 38648, n=30)

## (d) Per call

| Call | Response bytes | Socket, ms | In process, ms |
| --- | --- | --- | --- |
| sessions/list limit 1 | 366 | 5.0 (4.7 to 5.7; p95 5.5; n=200) | 2.6 (2.5 to 3.2; p95 2.7; n=200) |
| sessions/get | 252 | 1.8 (1.6 to 2.2; p95 1.9; n=100) | 0.1 (0.1 to 0.1; p95 0.1; n=100) |
| sessions/read last 30 runs | 192650 | 14.5 (13.0 to 15.8; p95 15.3; n=50) | 4.4 (3.8 to 6.0; p95 4.9; n=50) |
| sessions/read all 500 runs | 3263972 | 207.5 (202.0 to 242.9; p95 231.3; n=20) | 85.7 (77.0 to 129.3; p95 128.1; n=20) |
| connect+initialize, then sessions/read all |  | 213.0 (206.7 to 251.2; p95 249.8; n=20) | - |

## (e) Daemon memory, PSS KiB (RSS), median of n

| State | existing, empty | large |
| --- | --- | --- |
| started_1_client | 59648 (69980); 59272 to 59688; threads 16; n=3 | 59860 (70188); 59720 to 60110; threads 16; n=3 |
| 5_clients | 60076 (70408); 59700 to 60120; threads 36; n=3 | 60296 (70624); 60156 to 60538; threads 36; n=3 |
| back_to_1_client | 59896 (70324); 59516 to 59940; threads 16; n=3 | 60116 (70540); 59976 to 60358; threads 16; n=3 |
| after_a_session | 60488 (70916); 60104 to 60508; threads 16; n=3 | 60808 (71232); 60668 to 61054; threads 16; n=3 |
| after_reading_500_turns | - | 72816 (83240); 72652 to 73038; threads 16; n=3 |
| no_client_in_grace | 60412 (70840); 60032 to 60436; threads 11; n=3 | 69720 (80144); 69556 to 69942; threads 11; n=3 |

## (f) Exit

- SIGTERM, a run working: exit_s 150.8 (147.8 to 153.9; p95 153.9; n=5); codes [0, 0, 0, 0, 0]
- SIGTERM, idle, one client: exit_s 116.2 (115.4 to 129.3; p95 129.3; n=5); codes [0, 0, 0, 0, 0]
- grace 30 s, idle: exit_after_client_exit_s 30073.7 (30073.1 to 30095.4; p95 30095.4; n=5); codes [0, 0, 0, 0, 0]
- last client left while a run worked: exit_after_leaving_s 4153.4 (4147.2 to 4155.6; p95 4155.6; n=3); after the run's last piece 167.9 (161.6 to 170.1; p95 170.1; n=3); codes [0, 0, 0]

## (g) Take-over

| Segment | take-over |
| --- | --- |
| to imported | 401.8 (392.6 to 421.8; p95 421.8; n=5) |
| connect to the old daemon | 11.0 (10.3 to 11.8; p95 11.8; n=5) |
| take_over (daemon/exit until it closed) | 3.9 (3.6 to 4.1; p95 4.1; n=5) |
| new daemon spawned after take-over | 50.8 (50.8 to 101.2; p95 101.2; n=5) |
| new daemon: exec to listening | 413.9 (400.1 to 427.9; p95 427.9; n=5) |
| TOTAL: spawn to context ready | 951.9 (924.5 to 1033.9; p95 1033.9; n=5) |

Old daemon exit after the window spawned: 601.0 (583.6 to 632.1; p95 632.1; n=5); codes [7, 7, 7, 7, 7]; took_over [{'exiting': True, 'version': '0.0-test', 'working': 0}]

## E11 probe: spawn to first byte of the answer, ms

| Case | answer first | attach first |
| --- | --- | --- |
| daemon running | 36.1 (35.1 to 37.0; p95 37.0; n=10) | 300.1 (296.8 to 308.1; p95 308.1; n=10) |
| no daemon, existing | 34.6 (33.4 to 35.7; p95 35.7; n=10) | 755.9 (749.4 to 768.2; p95 768.2; n=10) |
| no daemon, large | 34.8 (33.7 to 35.7; p95 35.7; n=10) | 760.6 (752.6 to 772.0; p95 772.0; n=10) |

## Session

| Case | Mode | first piece after send | delivered tok/s | produced tok/s | last piece to delivery | closed | CPU daemon s | CPU client s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| short, as fast as possible | socket n=5 | 18.1 (15.9-22.3) ms | 42526.9 (33935.9-59121.5) | 20364.8 (17450.1-24197.3) | 1.4 (1.4 to 2.1; p95 2.1; n=5) | 0.022 (0.020-0.027) s | 0.03 (0.02-0.04) | 0.00 (0.00-0.01) |
| short, as fast as possible | in process n=5 | 12.3 (11.6-18.8) ms | 31127.0 (25360.9-12305417.2) | 30099.8 (20906.4-31203.2) | 1.1 (1.0 to 1.4; p95 1.4; n=5) | 0.016 (0.015-0.024) s | - | 0.02 (0.01-0.03) |
| short, 50 tokens/s | socket n=5 | 14.6 (14.1-15.4) ms | 50.0 (50.0-50.0) | 51.0 (51.0-51.0) | 2.0 (2.0 to 2.1; p95 2.1; n=5) | 0.999 (0.998-1.000) s | 0.05 (0.04-0.06) | 0.00 (0.00-0.01) |
| short, 50 tokens/s | in process n=5 | 10.9 (10.5-11.3) ms | 50.0 (50.0-50.0) | 51.0 (51.0-51.0) | 1.6 (1.5 to 1.7; p95 1.7; n=5) | 0.995 (0.995-0.996) s | - | 0.03 (0.03-0.04) |
| long, as fast as possible | socket n=5 | 20.3 (14.6-122.5) ms | 143873.9 (102378.1-170449.5) | 116915.6 (100243.2-120569.3) | 1.7 (1.7 to 1.8; p95 1.8; n=5) | 0.043 (0.043-0.146) s | 0.06 (0.05-0.06) | 0.00 (0.00-0.01) |
| long, as fast as possible | in process n=5 | 11.3 (10.8-104.0) ms | 118742.4 (115411.0-225568.8) | 116109.8 (111835.4-122039.1) | 1.2 (1.2 to 1.3; p95 1.3; n=5) | 0.040 (0.038-0.132) s | - | 0.04 (0.04-0.05) |
| long, 50 tokens/s | socket n=3 | 16.0 (14.9-16.4) ms | 50.0 (50.0-50.0) | 50.0 (50.0-50.0) | 2.0 (1.8 to 2.0; p95 2.0; n=3) | 60.002 (60.001-60.002) s | 1.82 (1.81-1.83) | 0.27 (0.26-0.27) |
| long, 50 tokens/s | in process n=3 | 12.1 (11.2-13.8) ms | 50.0 (50.0-50.0) | 50.0 (50.0-50.0) | 1.8 (1.7 to 1.8; p95 1.8; n=3) | 59.997 (59.996-59.998) s | - | 1.11 (1.03-1.58) |
| thinking then text, 50 tokens/s | socket n=3 | 16.2 (15.2-16.4) ms | 50.0 (50.0-50.0) | 50.1 (50.1-50.1) | 1.8 (1.6 to 2.0; p95 2.0; n=3) | 9.999 (9.999-10.000) s | 0.30 (0.30-0.31) | 0.04 (0.03-0.04) |
| thinking then text, 50 tokens/s | in process n=3 | 11.7 (11.6-12.5) ms | 50.0 (50.0-50.5) | 50.1 (50.1-50.1) | 1.5 (1.4 to 1.6; p95 1.6; n=3) | 9.995 (9.995-9.996) s | - | 0.19 (0.18-0.19) |
| tool call, as fast as possible | socket n=5 | 19.3 (17.9-20.0) ms | 224279.5 (85371.5-247385.9) | 64318.7 (63329.1-79406.1) | 1.4 (1.3 to 1.5; p95 1.5; n=5) | 0.054 (0.053-0.056) s | 0.06 (0.06-0.06) | 0.00 (0.00-0.01) |
| tool call, as fast as possible | in process n=5 | 13.8 (12.8-17.1) ms | 53287214.3 (71080.6-88699766.6) | 71053.4 (67289.8-75017.6) | 1.1 (1.0 to 1.2; p95 1.2; n=5) | 0.042 (0.041-0.044) s | - | 0.04 (0.04-0.05) |
| tool call, 50 tokens/s | socket n=3 | 18.4 (17.5-18.5) ms | 50.0 (50.0-50.0) | 50.2 (50.2-50.2) | 1.8 (1.8 to 1.9; p95 1.9; n=3) | 10.008 (10.007-10.127) s | 0.32 (0.32-0.34) | 0.03 (0.03-0.04) |
| tool call, 50 tokens/s | in process n=3 | 14.1 (13.2-14.5) ms | 50.0 (50.0-50.0) | 50.2 (50.2-50.2) | 1.4 (1.3 to 1.4; p95 1.4; n=3) | 10.000 (9.999-10.131) s | - | 0.21 (0.21-0.21) |

Join mid-way (socket, n=3): first item after joining 4.0 (3.6 to 4.1; p95 4.1; n=3); first text 4.0 (3.6 to 4.1; p95 4.1; n=3); joiner tokens = original: [True, True, True]; joiner last text minus original last text: 0.1 (0.1 to 0.1; p95 0.1; n=3)

Join mid-way (in process, n=3): first item after joining 1.2 (1.1 to 1.4; p95 1.4; n=3); first text 1.2 (1.1 to 1.4; p95 1.4; n=3); joiner tokens = original: [True, True, True]; joiner last text minus original last text: 0.0 (0.0 to 0.0; p95 0.0; n=3)

Replay of a finished 3,000-token turn (socket): 3.5 (3.3 to 4.4; p95 4.4; n=8); connect+initialize 1.4 (1.3 to 1.8; p95 1.8; n=8); events 5, tokens 3000

Replay of a finished 3,000-token turn (in process): 0.9 (0.8 to 1.0; p95 1.0; n=8); events 5, tokens 3000
