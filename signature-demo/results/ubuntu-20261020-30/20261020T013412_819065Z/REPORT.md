# Benchmark thăm dò

Đơn vị: ms, toàn bộ lệnh OpenSSL CLI. Không phải thời gian lõi thuật toán.

Trạng thái: completed

| Lượt | Thuật toán | Tài liệu | Phép đo | n | Mean ms | Median ms | SD ms |
|---|---|---|---|---:|---:|---:|---:|
| 1 | rsa-pss | synthetic-1024 | sign | 30 | 11.838 | 12.026 | 2.172 |
| 1 | rsa-pss | synthetic-1024 | verify | 30 | 8.432 | 7.586 | 3.214 |
| 1 | rsa-pss | synthetic-65536 | sign | 30 | 10.594 | 9.972 | 1.835 |
| 1 | rsa-pss | synthetic-65536 | verify | 30 | 6.808 | 6.434 | 1.193 |
| 1 | rsa-pss | synthetic-1048576 | sign | 30 | 13.855 | 12.995 | 3.302 |
| 1 | rsa-pss | synthetic-1048576 | verify | 30 | 9.408 | 9.079 | 2.112 |
| 1 | ecdsa | synthetic-1024 | sign | 30 | 12.755 | 10.850 | 9.349 |
| 1 | ecdsa | synthetic-1024 | verify | 30 | 10.071 | 9.078 | 3.247 |
| 1 | ecdsa | synthetic-65536 | sign | 30 | 9.688 | 8.893 | 2.092 |
| 1 | ecdsa | synthetic-65536 | verify | 30 | 8.599 | 8.041 | 2.279 |
| 1 | ecdsa | synthetic-1048576 | sign | 30 | 10.909 | 9.327 | 5.966 |
| 1 | ecdsa | synthetic-1048576 | verify | 30 | 9.516 | 8.736 | 3.282 |
| 1 | ml-dsa | synthetic-1024 | sign | 30 | 10.520 | 10.068 | 1.906 |
| 1 | ml-dsa | synthetic-1024 | verify | 30 | 8.358 | 8.049 | 1.916 |
| 1 | ml-dsa | synthetic-65536 | sign | 30 | 8.908 | 8.716 | 1.540 |
| 1 | ml-dsa | synthetic-65536 | verify | 30 | 7.265 | 6.550 | 1.932 |
| 1 | ml-dsa | synthetic-1048576 | sign | 30 | 11.773 | 11.659 | 0.918 |
| 1 | ml-dsa | synthetic-1048576 | verify | 30 | 10.359 | 10.101 | 1.015 |
| 2 | rsa-pss | synthetic-1024 | sign | 30 | 10.244 | 9.642 | 1.867 |
| 2 | rsa-pss | synthetic-1024 | verify | 30 | 7.376 | 6.972 | 1.715 |
| 2 | rsa-pss | synthetic-65536 | sign | 30 | 9.720 | 9.584 | 0.625 |
| 2 | rsa-pss | synthetic-65536 | verify | 30 | 6.384 | 5.990 | 1.173 |
| 2 | rsa-pss | synthetic-1048576 | sign | 30 | 11.414 | 10.860 | 2.351 |
| 2 | rsa-pss | synthetic-1048576 | verify | 30 | 7.550 | 7.452 | 0.767 |
| 2 | ecdsa | synthetic-1024 | sign | 30 | 7.309 | 6.955 | 1.062 |
| 2 | ecdsa | synthetic-1024 | verify | 30 | 6.032 | 5.725 | 0.810 |
| 2 | ecdsa | synthetic-65536 | sign | 30 | 7.401 | 7.170 | 0.640 |
| 2 | ecdsa | synthetic-65536 | verify | 30 | 6.726 | 6.400 | 1.316 |
| 2 | ecdsa | synthetic-1048576 | sign | 30 | 8.122 | 8.023 | 0.616 |
| 2 | ecdsa | synthetic-1048576 | verify | 30 | 7.476 | 7.234 | 1.160 |
| 2 | ml-dsa | synthetic-1024 | sign | 30 | 7.976 | 7.831 | 1.065 |
| 2 | ml-dsa | synthetic-1024 | verify | 30 | 6.673 | 6.577 | 0.958 |
| 2 | ml-dsa | synthetic-65536 | sign | 30 | 9.116 | 8.512 | 1.984 |
| 2 | ml-dsa | synthetic-65536 | verify | 30 | 7.623 | 7.277 | 1.518 |
| 2 | ml-dsa | synthetic-1048576 | sign | 30 | 11.761 | 11.742 | 0.786 |
| 2 | ml-dsa | synthetic-1048576 | verify | 30 | 9.879 | 9.711 | 0.899 |
| 3 | rsa-pss | synthetic-1024 | sign | 30 | 11.744 | 10.862 | 2.327 |
| 3 | rsa-pss | synthetic-1024 | verify | 30 | 8.353 | 8.036 | 2.560 |
| 3 | rsa-pss | synthetic-65536 | sign | 30 | 12.526 | 11.957 | 3.092 |
| 3 | rsa-pss | synthetic-65536 | verify | 30 | 8.735 | 8.100 | 2.511 |
| 3 | rsa-pss | synthetic-1048576 | sign | 30 | 12.043 | 11.040 | 2.011 |
| 3 | rsa-pss | synthetic-1048576 | verify | 30 | 8.252 | 7.574 | 1.784 |
| 3 | ecdsa | synthetic-1024 | sign | 30 | 10.304 | 8.863 | 4.629 |
| 3 | ecdsa | synthetic-1024 | verify | 30 | 8.568 | 7.138 | 3.852 |
| 3 | ecdsa | synthetic-65536 | sign | 30 | 8.902 | 8.312 | 2.272 |
| 3 | ecdsa | synthetic-65536 | verify | 30 | 8.079 | 7.733 | 1.601 |
| 3 | ecdsa | synthetic-1048576 | sign | 30 | 9.686 | 9.242 | 1.491 |
| 3 | ecdsa | synthetic-1048576 | verify | 30 | 9.348 | 8.506 | 2.736 |
| 3 | ml-dsa | synthetic-1024 | sign | 30 | 8.164 | 7.971 | 1.395 |
| 3 | ml-dsa | synthetic-1024 | verify | 30 | 6.490 | 6.152 | 1.373 |
| 3 | ml-dsa | synthetic-65536 | sign | 30 | 8.991 | 8.793 | 1.320 |
| 3 | ml-dsa | synthetic-65536 | verify | 30 | 7.645 | 7.081 | 2.218 |
| 3 | ml-dsa | synthetic-1048576 | sign | 30 | 14.193 | 13.304 | 2.705 |
| 3 | ml-dsa | synthetic-1048576 | verify | 30 | 12.510 | 11.670 | 2.190 |
