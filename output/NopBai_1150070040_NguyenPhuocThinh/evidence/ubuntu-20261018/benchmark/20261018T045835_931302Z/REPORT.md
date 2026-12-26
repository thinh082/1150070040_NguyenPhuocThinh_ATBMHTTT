# Benchmark thăm dò

Đơn vị: ms, toàn bộ lệnh OpenSSL CLI. Không phải thời gian lõi thuật toán.

Trạng thái: completed

| Lượt | Thuật toán | Tài liệu | Phép đo | n | Mean ms | Median ms | SD ms |
|---|---|---|---|---:|---:|---:|---:|
| 1 | rsa-pss | synthetic-1024 | sign | 100 | 9.252 | 9.187 | 0.544 |
| 1 | rsa-pss | synthetic-1024 | verify | 100 | 5.846 | 5.731 | 0.580 |
| 1 | rsa-pss | synthetic-65536 | sign | 100 | 9.289 | 9.220 | 0.458 |
| 1 | rsa-pss | synthetic-65536 | verify | 100 | 5.882 | 5.745 | 0.632 |
| 1 | rsa-pss | synthetic-1048576 | sign | 100 | 11.102 | 10.407 | 2.022 |
| 1 | rsa-pss | synthetic-1048576 | verify | 100 | 7.293 | 6.759 | 1.348 |
| 1 | ecdsa | synthetic-1024 | sign | 100 | 6.942 | 6.838 | 0.523 |
| 1 | ecdsa | synthetic-1024 | verify | 100 | 6.063 | 5.964 | 0.642 |
| 1 | ecdsa | synthetic-65536 | sign | 100 | 7.224 | 7.197 | 0.659 |
| 1 | ecdsa | synthetic-65536 | verify | 100 | 6.040 | 5.886 | 0.592 |
| 1 | ecdsa | synthetic-1048576 | sign | 100 | 8.132 | 8.092 | 0.620 |
| 1 | ecdsa | synthetic-1048576 | verify | 100 | 7.065 | 6.941 | 0.722 |
| 1 | ml-dsa | synthetic-1024 | sign | 100 | 7.607 | 7.399 | 0.777 |
| 1 | ml-dsa | synthetic-1024 | verify | 100 | 5.812 | 5.627 | 0.643 |
| 1 | ml-dsa | synthetic-65536 | sign | 100 | 7.834 | 7.644 | 0.693 |
| 1 | ml-dsa | synthetic-65536 | verify | 100 | 6.135 | 5.982 | 0.599 |
| 1 | ml-dsa | synthetic-1048576 | sign | 100 | 11.800 | 11.596 | 1.323 |
| 1 | ml-dsa | synthetic-1048576 | verify | 100 | 9.972 | 9.545 | 1.327 |
| 2 | rsa-pss | synthetic-1024 | sign | 100 | 9.311 | 9.114 | 0.740 |
| 2 | rsa-pss | synthetic-1024 | verify | 100 | 5.836 | 5.664 | 0.652 |
| 2 | rsa-pss | synthetic-65536 | sign | 100 | 9.099 | 9.005 | 0.433 |
| 2 | rsa-pss | synthetic-65536 | verify | 100 | 5.811 | 5.721 | 0.511 |
| 2 | rsa-pss | synthetic-1048576 | sign | 100 | 9.865 | 9.778 | 0.503 |
| 2 | rsa-pss | synthetic-1048576 | verify | 100 | 6.550 | 6.412 | 0.664 |
| 2 | ecdsa | synthetic-1024 | sign | 100 | 6.797 | 6.699 | 0.535 |
| 2 | ecdsa | synthetic-1024 | verify | 100 | 5.684 | 5.510 | 0.657 |
| 2 | ecdsa | synthetic-65536 | sign | 100 | 6.643 | 6.590 | 0.432 |
| 2 | ecdsa | synthetic-65536 | verify | 100 | 5.655 | 5.533 | 0.546 |
| 2 | ecdsa | synthetic-1048576 | sign | 100 | 7.533 | 7.421 | 0.619 |
| 2 | ecdsa | synthetic-1048576 | verify | 100 | 6.603 | 6.416 | 0.652 |
| 2 | ml-dsa | synthetic-1024 | sign | 100 | 7.308 | 7.166 | 0.535 |
| 2 | ml-dsa | synthetic-1024 | verify | 100 | 5.747 | 5.602 | 0.643 |
| 2 | ml-dsa | synthetic-65536 | sign | 100 | 7.741 | 7.723 | 0.622 |
| 2 | ml-dsa | synthetic-65536 | verify | 100 | 5.881 | 5.778 | 0.451 |
| 2 | ml-dsa | synthetic-1048576 | sign | 100 | 11.145 | 11.047 | 0.695 |
| 2 | ml-dsa | synthetic-1048576 | verify | 100 | 9.495 | 9.384 | 0.654 |
| 3 | rsa-pss | synthetic-1024 | sign | 100 | 9.137 | 9.092 | 0.466 |
| 3 | rsa-pss | synthetic-1024 | verify | 100 | 5.641 | 5.619 | 0.428 |
| 3 | rsa-pss | synthetic-65536 | sign | 100 | 9.078 | 9.049 | 0.424 |
| 3 | rsa-pss | synthetic-65536 | verify | 100 | 5.846 | 5.728 | 0.574 |
| 3 | rsa-pss | synthetic-1048576 | sign | 100 | 9.881 | 9.734 | 0.610 |
| 3 | rsa-pss | synthetic-1048576 | verify | 100 | 6.510 | 6.445 | 0.553 |
| 3 | ecdsa | synthetic-1024 | sign | 100 | 6.595 | 6.530 | 0.526 |
| 3 | ecdsa | synthetic-1024 | verify | 100 | 5.645 | 5.517 | 0.588 |
| 3 | ecdsa | synthetic-65536 | sign | 100 | 6.732 | 6.653 | 0.461 |
| 3 | ecdsa | synthetic-65536 | verify | 100 | 5.896 | 5.809 | 0.513 |
| 3 | ecdsa | synthetic-1048576 | sign | 100 | 7.555 | 7.532 | 0.505 |
| 3 | ecdsa | synthetic-1048576 | verify | 100 | 6.504 | 6.394 | 0.519 |
| 3 | ml-dsa | synthetic-1024 | sign | 100 | 7.422 | 7.267 | 0.806 |
| 3 | ml-dsa | synthetic-1024 | verify | 100 | 5.618 | 5.519 | 0.525 |
| 3 | ml-dsa | synthetic-65536 | sign | 100 | 7.685 | 7.580 | 0.699 |
| 3 | ml-dsa | synthetic-65536 | verify | 100 | 5.945 | 5.843 | 0.588 |
| 3 | ml-dsa | synthetic-1048576 | sign | 100 | 11.096 | 11.038 | 0.595 |
| 3 | ml-dsa | synthetic-1048576 | verify | 100 | 9.413 | 9.319 | 0.525 |
