# Intra-Domain Routing Algorithms (CS145 Project 2)

## Sinh viên thực hiện
- **Họ và tên**: Nguyễn Thái Sơn
- **Mã sinh viên**: 24020631

---

## Cấu trúc bài nộp

```text
.
├── DVrouter.py               # Cài đặt thuật toán Distance Vector (Bellman-Ford + Poison Reverse)
├── LSrouter.py               # Cài đặt thuật toán Link State (LSP Flooding + Dijkstra)
├── client.py                 # Mô phỏng client (nguyên bản)
├── link.py                   # Mô phỏng liên kết mạng (nguyên bản)
├── network.py                # Bộ giả lập mạng (nguyên bản)
├── packet.py                 # Cấu trúc gói tin (nguyên bản)
├── router.py                 # Lớp Router cơ sở (nguyên bản)
├── visualize_network.py      # Giao diện trực quan hóa mạng (nguyên bản)
├── 01_small_net.json         # Các kịch bản mạng kiểm thử (nguyên bản)
├── 02_small_net_events.json
├── 03_pg244_net.json
├── 04_pg244_net_events.json
├── 05_pg242_net.json
├── 06_pg242_net_events.json
└── test_scripts/
    └── test_dv_ls.sh         # Script kiểm thử tự động (nguyên bản)
```

---

## Hướng dẫn chạy thử nghiệm

```bash
# Chạy kiểm thử Distance Vector
python network.py 01_small_net.json DV

# Chạy kiểm thử Link State
python network.py 01_small_net.json LS

# Chạy toàn bộ test trên Linux/WSL
./test_scripts/test_dv_ls.sh
```
