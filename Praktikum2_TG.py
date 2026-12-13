import sys
import matplotlib.pyplot as plt
import numpy as np

# Ukuran papan catur
N = 8

# 8 kemungkinan pergerakan kuda (L-shape)
KNIGHT_MOVES = [
    (2, 1), (1, 2), (-1, 2), (-2, 1),
    (-2, -1), (-1, -2), (1, -2), (2, -1)
]

def is_valid(r, c):
    """Memeriksa apakah koordinat berada di dalam papan catur."""
    return 0 <= r < N and 0 <= c < N

def is_knight_move(p1, p2):
    """Memeriksa apakah perpindahan antara dua titik merupakan langkah kuda yang sah."""
    return (abs(p1[0] - p2[0]), abs(p1[1] - p2[1])) in [(1, 2), (2, 1)]

def get_candidates(r, c, board):
    """Mengembalikan langkah berikutnya yang valid (belum dikunjungi)."""
    candidates = []
    for dr, dc in KNIGHT_MOVES:
        nr, nc = r + dr, c + dc
        if is_valid(nr, nc) and board[nr][nc] == 0:
            candidates.append((nr, nc))
    return candidates

def get_degree(r, c, board):
    """Menghitung derajat (jumlah langkah lanjutan) dari posisi (r, c)."""
    return sum(1 for nr, nc in get_candidates(r, c, board))

def solve_open_tour(start_r, start_c):
    """
    Menyelesaikan Open Tour menggunakan Aturan Heuristik Warnsdorff.
    Memilih langkah dengan derajat terkecil (paling sedikit kemungkinan langkah lanjut).
    """
    board = [[0] * N for _ in range(N)]
    board[start_r][start_c] = 1
    path = [(start_r, start_c)]
    
    curr_r, curr_c = start_r, start_c
    for step in range(2, N * N + 1):
        candidates = get_candidates(curr_r, curr_c, board)
        if not candidates:
            return None, None
        
        # Urutkan berdasarkan derajat terkecil (Warnsdorff's rule)
        candidates.sort(key=lambda pos: get_degree(pos[0], pos[1], board))
        curr_r, curr_c = candidates[0]
        board[curr_r][curr_c] = step
        path.append((curr_r, curr_c))
        
    return board, path

def solve_closed_tour(start_r, start_c):
    """
    Menyelesaikan Closed Tour (Siklus Hamiltonian).
    Menemukan siklus tertutup menggunakan backtracking berpandu Warnsdorff,
    atau pergeseran siklis (cyclic shift) dari siklus tertutup valid agar dimulai di (start_r, start_c).
    """
    # 1. Cari siklus tertutup dasar mulai dari (0, 0)
    board = [[0] * N for _ in range(N)]
    board[0][0] = 1
    base_path = [(0, 0)]
    
    def backtrack(r, c, step):
        if step == N * N:
            return is_knight_move((r, c), (0, 0))
        
        candidates = get_candidates(r, c, board)
        # Warnsdorff sorting
        candidates.sort(key=lambda pos: get_degree(pos[0], pos[1], board))
        
        for nr, nc in candidates:
            board[nr][nc] = step + 1
            base_path.append((nr, nc))
            if backtrack(nr, nc, step + 1):
                return True
            base_path.pop()
            board[nr][nc] = 0
        return False

    if not backtrack(0, 0, 1):
        return None, None

    # 2. Karena base_path adalah siklus tertutup (Hamiltonian cycle),
    # kita bisa menggeser siklus agar dimulai dari (start_r, start_c).
    start_pos = (start_r, start_c)
    idx = base_path.index(start_pos)
    
    # Geser siklus sehingga dimulai dari start_pos
    closed_path = base_path[idx:] + base_path[:idx]
    
    # Buat papan matriks baru berdasarkan rute yang digeser
    final_board = [[0] * N for _ in range(N)]
    for step, (r, c) in enumerate(closed_path, 1):
        final_board[r][c] = step
        
    return final_board, closed_path

def print_board(board):
    """Menampilkan matriks langkah 8x8 di terminal."""
    print("\n--- MATRIKS PERJALANAN KUDA (8x8) ---")
    print("   " + "   ".join([chr(ord('A') + c) for c in range(N)]))
    print("  +" + "----" * N + "+")
    for r in range(N):
        row_str = f"{r + 1} |"
        for c in range(N):
            row_str += f"{board[r][c]:3d} "
        print(row_str + "|")
    print("  +" + "----" * N + "+")

def visualize_tour(path, tour_type, start_label):
    """Visualisasi rute perjalanan Knight's Tour menyerupai rute di lembar tugas."""
    fig, ax = plt.subplots(figsize=(10, 10))
    
    # Menggambar papan catur
    for r in range(N):
        for c in range(N):
            # Warna checkered
            color = "#f0d9b5" if (r + c) % 2 == 1 else "#b58863"
            ax.add_patch(plt.Rectangle((c, r), 1, 1, color=color, alpha=0.35, ec='#7a583a', lw=0.8))
            # Teks koordinat kotak kecil di pojok
            ax.text(c + 0.15, r + 0.85, f"{chr(ord('A') + c)}{r + 1}", fontsize=7, color="#555555", va='top', ha='left')

    # Koordinat x dan y untuk plot (pusat kotak)
    x = [p[1] + 0.5 for p in path]
    y = [p[0] + 0.5 for p in path]
    
    # Gambar garis rute perjalanan (menghubungkan titik-titik)
    ax.plot(x, y, color="#1a1a1a", lw=2, zorder=2, alpha=0.85, label="Rute Kuda")
    
    # Tambahkan panah kecil untuk menunjukkan arah pergerakan
    for i in range(len(path) - 1):
        x1, y1 = x[i], y[i]
        x2, y2 = x[i+1], y[i+1]
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#111111", lw=1.5, mutation_scale=12),
                    zorder=3)

    # Jika Closed Tour, gambar garis penutup dari langkah terakhir (64) kembali ke langkah awal (1)
    if tour_type == "Closed Tour":
        ax.plot([x[-1], x[0]], [y[-1], y[0]], color="#d9534f", lw=2.5, ls="--", zorder=4,
                label="Attacking Move (Penutup Siklus)")
        ax.annotate('', xy=(x[0], y[0]), xytext=(x[-1], y[-1]),
                    arrowprops=dict(arrowstyle="-|>", color="#d9534f", lw=2.5, mutation_scale=15, ls="--"),
                    zorder=4)

    # Gambar titik (marker) pada setiap langkah
    ax.scatter(x[1:-1], y[1:-1], color="#0275d8", s=60, zorder=5)
    
    # Nomor langkah di setiap titik
    for step, (px, py) in enumerate(zip(x, y), 1):
        ax.text(px, py - 0.22, str(step), fontsize=8, fontweight='bold', color="#111111",
                ha='center', va='center', bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="gray", alpha=0.7), zorder=6)

    # Marker khusus untuk titik AWAL (Start) dan AKHIR (End)
    ax.scatter(x[0], y[0], color="#28a745", s=180, edgecolors="black", linewidths=2, zorder=7, label=f"Mulai: {start_label} (Langkah 1)")
    ax.text(x[0], y[0] + 0.28, "START (1)", color="#1e5622", fontsize=9, fontweight="bold", ha="center", va="bottom",
            bbox=dict(boxstyle="square,pad=0.2", facecolor="#d4edda", edgecolor="#28a745", alpha=0.9), zorder=8)
    
    ax.scatter(x[-1], y[-1], color="#dc3545", s=180, edgecolors="black", linewidths=2, zorder=7, label=f"Selesai (Langkah 64)")
    ax.text(x[-1], y[-1] + 0.28, "END (64)", color="#721c24", fontsize=9, fontweight="bold", ha="center", va="bottom",
            bbox=dict(boxstyle="square,pad=0.2", facecolor="#f8d7da", edgecolor="#dc3545", alpha=0.9), zorder=8)

    # Pengaturan sumbu dan judul
    ax.set_xlim(0, N)
    ax.set_ylim(0, N)
    ax.set_xticks(np.arange(0.5, N + 0.5))
    ax.set_xticklabels([chr(ord('A') + i) for i in range(N)], fontsize=12, fontweight='bold')
    ax.set_yticks(np.arange(0.5, N + 0.5))
    ax.set_yticklabels([str(i + 1) for i in range(N)], fontsize=12, fontweight='bold')
    ax.set_xlabel("Kolom", fontsize=12, fontweight='bold')
    ax.set_ylabel("Baris", fontsize=12, fontweight='bold')
    
    title_text = f"TUGAS PRAKTIKUM: THE KNIGHT'S TOUR ({tour_type.upper()})\nPosisi Awal: {start_label} | Total: {len(path)} Kotak Dikunjungi"
    ax.set_title(title_text, fontsize=13, fontweight='bold', pad=15)
    
    ax.grid(True, which='both', color='#999999', linestyle=':', linewidth=0.5)
    ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1), borderaxespad=0)
    plt.tight_layout()
    plt.show()

def parse_coordinate(coord_str):
    """Mengubah format input catur (misal: A1, E4) menjadi index (row, col)."""
    coord_str = coord_str.strip().upper()
    if len(coord_str) != 2:
        return None
    col_char, row_char = coord_str[0], coord_str[1]
    if not ('A' <= col_char <= 'H') or not ('1' <= row_char <= '8'):
        return None
    c = ord(col_char) - ord('A')
    r = int(row_char) - 1
    return r, c

def main():
    print("=" * 60)
    print("       TUGAS PRAKTIKUM: THE KNIGHT'S TOUR (8x8)")
    print("=" * 60)
    
    # Input posisi awal
    while True:
        pos_input = input("Masukkan posisi awal kuda (contoh: A1 s.d H8): ").strip()
        coord = parse_coordinate(pos_input)
        if coord is not None:
            start_r, start_c = coord
            break
        print("Input tidak valid! Gunakan format A1 sampai H8 (contoh: B3, C5).")
    
    # Input tipe perjalanan
    print("\nPilih tipe perjalanan:")
    print("a. Open Tour (Mengakhiri perjalanan di sebarang kotak)")
    print("b. Closed Tour (Mengakhiri pada attacking square / kembali ke awal)")
    while True:
        choice = input("Pilihan (a/b): ").strip().lower()
        if choice in ['a', 'b']:
            break
        print("Pilihan tidak valid! Masukkan 'a' atau 'b'.")
        
    if choice == 'a':
        tour_type = "Open Tour"
        print(f"\nMemproses {tour_type} mulai dari {pos_input.upper()}...")
        board, path = solve_open_tour(start_r, start_c)
    else:
        tour_type = "Closed Tour"
        print(f"\nMemproses {tour_type} mulai dari {pos_input.upper()}...")
        board, path = solve_closed_tour(start_r, start_c)
        
    if board is None:
        print("Maaf, tidak ditemukan solusi untuk konfigurasi ini.")
    else:
        print_board(board)
        print(f"\n[SUKSES] {tour_type} berhasil diselesaikan dalam {len(path)} langkah!")
        print(f"Titik Awal: {pos_input.upper()}")
        print(f"Titik Akhir: {chr(ord('A') + path[-1][1])}{path[-1][0] + 1}")
        
        if choice == 'b':
            can_attack = is_knight_move(path[-1], path[0])
            print(f"Apakah langkah 64 menyerang langkah 1? {'YA (Closed Tour Valid)' if can_attack else 'TIDAK'}")
            
        print("\nMenampilkan rute perjalanan grafis...")
        visualize_tour(path, tour_type, pos_input.upper())

if __name__ == "__main__":
    main()