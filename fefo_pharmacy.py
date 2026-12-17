"""
Sistem Kelola Obat ApoteK - FEFO (First Expired First Out)
===========================================================
Program simulasi pencarian (sequential & binary search) dan pengurutan
(bubble sort & selection sort) berdasarkan tanggal kedaluwarsa obat.

Data disimpan dalam file CSV. Perbandingan performa algoritma
divisualisasikan menggunakan matplotlib.

Author: Opencode
"""

import csv
import os
import random
import string
import time
import copy
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ============================================================
# KONSTANTA & KONFIGURASI
# ============================================================
FILE_CSV_10 = "data_obat_10.csv"
FILE_CSV_1000 = "data_obat_1000.csv"
GRAFIK_SORTING = "grafik_sorting.png"
GRAFIK_SEARCHING = "grafik_pencarian.png"

NAMA_OBAT = [
    "Parasetamol", "Amoxicillin", "Ibuprofen", "Cetirizine",
    "Omeprazole", "Metformin", "Amlodipine", "Atorvastatin",
    "Losartan", "Salbutamol", "Cefixime", "Azithromycin",
    "Diclofenac", "Ranitidine", "Prednisone", "Warfarin",
    "Insulin", "Levothyroxine", "Ondansetron", "Loratadine",
    "Ketoconazole", "Miconazole", "Nimesulide", "Tramadol",
    "Ambroxol", "Bromhexine", "Clopidogrel", "Gliclazide",
    "Spironolactone", "Furosemide", "Captopril", "Enalapril",
    "Verapamil", "Digoxin", "Quetiapine", "Diazepam",
    "Fluoxetine", "Sertraline", "Gabapentin", "Pregabalin",
]

KATEGORI_OBAT = [
    "Analgesik", "Antibiotik", "Antihistamin", "Antasida",
    "Antidiabetik", "Kardiovaskular", "Respirasi", "Dermatologi",
    "Psikiatri", "Gastrointestinal",
]

SATUAN_HARI = 24 * 60 * 60  # detik dalam 1 hari


# ============================================================
# MODUL GENERATOR DATA SIMULASI
# ============================================================
def generate_random_name():
    """Membuat nama obat acak unik (mis. Parasetamol-XYZ12)."""
    base = random.choice(NAMA_OBAT)
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return f"{base}-{suffix}"


def generate_simulation_data(n):
    """
    Membuat n data obat simulasi dengan tanggal kedaluwarsa acak.
    Rentang: -60 hari (sudah kedaluwarsa) sampai +730 hari (masih lama).
    """
    data = []
    today = time.time()

    for i in range(1, n + 1):
        # Acak offset hari terhadap hari ini
        offset_days = random.randint(-60, 730)
        expiry_timestamp = today + offset_days * SATUAN_HARI
        expiry_date = time.strftime("%Y-%m-%d", time.localtime(expiry_timestamp))

        record = {
            "id": f"OBAT-{i:04d}",
            "nama_obat": generate_random_name(),
            "kategori": random.choice(KATEGORI_OBAT),
            "stok": random.randint(1, 500),
            "harga": round(random.uniform(1000, 250000), 0),
            "tanggal_kedaluwarsa": expiry_date,
        }
        data.append(record)

    return data


# ============================================================
# MODUL CSV
# ============================================================
def save_to_csv(data, filename):
    """Menyimpan list dict obat ke file CSV."""
    if not data:
        return
    fieldnames = list(data[0].keys())
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"  [OK] Data disimpan ke '{filename}' ({len(data)} record).")


def load_from_csv(filename):
    """Membaca file CSV menjadi list dict obat."""
    if not os.path.exists(filename):
        print(f"  [ERROR] File '{filename}' tidak ditemukan.")
        return []
    data = []
    with open(filename, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["stok"] = int(row["stok"])
            row["harga"] = float(row["harga"])
            data.append(row)
    print(f"  [OK] Data dimuat dari '{filename}' ({len(data)} record).")
    return data


# ============================================================
# MODUL SORTING (PENGURUTAN)
# ============================================================
def bubble_sort(data, key="tanggal_kedaluwarsa"):
    """
    Bubble Sort: mengurutkan data obat berdasarkan key (default tanggal
    kedaluwarsa) secara menaik -> urutan FEFO (First Expired First Out).
    Mengembalikan list BARU (tidak mengubah data asli).
    """
    arr = copy.deepcopy(data)
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j][key] > arr[j + 1][key]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break  # data sudah terurut
    return arr


def selection_sort(data, key="tanggal_kedaluwarsa"):
    """
    Selection Sort: mengurutkan data obat berdasarkan key (default tanggal
    kedaluwarsa) secara menaik -> urutan FEFO.
    Mengembalikan list BARU (tidak mengubah data asli).
    """
    arr = copy.deepcopy(data)
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j][key] < arr[min_idx][key]:
                min_idx = j
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr


# ============================================================
# MODUL SEARCHING (PEMBURUAN)
# ============================================================
def sequential_search(data, target, key="nama_obat"):
    """
    Sequential Search: mencari target pada field key di data (urutan apa pun).
    Mengembalikan list index yang cocok (bisa lebih dari satu).
    """
    hasil = []
    for i, rec in enumerate(data):
        if str(rec[key]).lower() == str(target).lower():
            hasil.append(i)
    return hasil


def binary_search(data, target, key="nama_obat"):
    """
    Binary Search: mencari target pada field key.
    PRASYARAT: data harus sudah terurut berdasarkan key.
    Mengembalikan list index yang cocok (bisa lebih dari satu).
    """
    low, high = 0, len(data) - 1
    hasil = []

    # Cari pertama kali
    posisi = -1
    while low <= high:
        mid = (low + high) // 2
        mid_val = str(data[mid][key]).lower()
        target_val = str(target).lower()
        if mid_val == target_val:
            posisi = mid
            break
        elif mid_val < target_val:
            low = mid + 1
        else:
            high = mid - 1

    if posisi != -1:
        # Kembalikan SEMUA index yang cocok (tangani duplikat)
        i = posisi
        while i >= 0 and str(data[i][key]).lower() == str(target).lower():
            i -= 1
        i += 1
        while i < len(data) and str(data[i][key]).lower() == str(target).lower():
            hasil.append(i)
            i += 1

    return hasil


# ============================================================
# MODUL BENCHMARK (PERBANDINGAN PERFORMA)
# ============================================================
def benchmark_sorting(data, runs=5):
    """
    Mengukur waktu rata-rata bubble sort vs selection sort.
    Mengembalikan dict: {"bubble": avg_detik, "selection": avg_detik}
    """
    total_bubble = 0.0
    total_selection = 0.0

    for _ in range(runs):
        t0 = time.perf_counter()
        bubble_sort(data)
        t1 = time.perf_counter()
        total_bubble += (t1 - t0)

        t0 = time.perf_counter()
        selection_sort(data)
        t1 = time.perf_counter()
        total_selection += (t1 - t0)

    return {
        "bubble": total_bubble / runs,
        "selection": total_selection / runs,
    }


def benchmark_searching(data, key, runs=5):
    """
    Mengukur waktu rata-rata sequential vs binary search pada field key.
    Data dicari harus sudah terurut untuk binary search.
    """
    # Siapkan data terurut untuk binary search
    sorted_data = bubble_sort(data, key=key)

    # Ambil target dari data tengah agar pencarian menemukan hasil
    if not sorted_data:
        return {"sequential": 0.0, "binary": 0.0}
    target = sorted_data[len(sorted_data) // 2][key]

    total_seq = 0.0
    total_bin = 0.0

    for _ in range(runs):
        t0 = time.perf_counter()
        sequential_search(data, target, key=key)
        t1 = time.perf_counter()
        total_seq += (t1 - t0)

        t0 = time.perf_counter()
        binary_search(sorted_data, target, key=key)
        t1 = time.perf_counter()
        total_bin += (t1 - t0)

    return {
        "sequential": total_seq / runs,
        "binary": total_bin / runs,
    }


def run_full_benchmark(data_10, data_1000, runs=5):
    """
    Menjalankan seluruh benchmark dan menampilkan tabel perbandingan
    serta menyimpan grafik perbandingan.
    """
    print("\n" + "=" * 70)
    print("  BENCHMARK PERBANDINGAN ALGORITMA")
    print("=" * 70)

    datasets = [("10 Data", data_10), ("1000 Data", data_1000)]

    # --- Sorting Benchmark ---
    print("\n--- Perbandingan SORTING (Bubble Sort vs Selection Sort) ---")
    sort_results = {}
    for label, ds in datasets:
        res = benchmark_sorting(ds, runs=runs)
        sort_results[label] = res
        print(f"  {label:>10} | Bubble: {res['bubble']*1000:.4f} ms | "
              f"Selection: {res['selection']*1000:.4f} ms")

    # --- Searching Benchmark (by nama_obat) ---
    print("\n--- Perbandingan SEARCHING by NAMA OBAT "
          "(Sequential vs Binary) ---")
    search_nama_results = {}
    for label, ds in datasets:
        res = benchmark_searching(ds, key="nama_obat", runs=runs)
        search_nama_results[label] = res
        print(f"  {label:>10} | Sequential: {res['sequential']*1000:.4f} ms | "
              f"Binary: {res['binary']*1000:.4f} ms")

    # --- Searching Benchmark (by tanggal_kedaluwarsa) ---
    print("\n--- Perbandingan SEARCHING by TANGGAL KEDALUWARSA "
          "(Sequential vs Binary) ---")
    search_tgl_results = {}
    for label, ds in datasets:
        res = benchmark_searching(ds, key="tanggal_kedaluwarsa", runs=runs)
        search_tgl_results[label] = res
        print(f"  {label:>10} | Sequential: {res['sequential']*1000:.4f} ms | "
              f"Binary: {res['binary']*1000:.4f} ms")

    # --- Grafik Sorting ---
    _plot_sorting_chart(sort_results)

    # --- Grafik Searching ---
    _plot_searching_chart(search_nama_results, search_tgl_results)

    print("\n[OK] Grafik disimpan:")
    print(f"     - {GRAFIK_SORTING}")
    print(f"     - {GRAFIK_SEARCHING}")
    print("=" * 70)


def _plot_sorting_chart(sort_results):
    """Membuat grafik bar perbandingan Bubble Sort vs Selection Sort."""
    labels = list(sort_results.keys())
    bubble_times = [sort_results[l]["bubble"] * 1000 for l in labels]
    selection_times = [sort_results[l]["selection"] * 1000 for l in labels]

    x = range(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(9, 6))
    bars1 = ax.bar([i - width / 2 for i in x], bubble_times, width,
                   label="Bubble Sort", color="#4C72B0")
    bars2 = ax.bar([i + width / 2 for i in x], selection_times, width,
                   label="Selection Sort", color="#DD8452")

    ax.set_ylabel("Waktu (ms)")
    ax.set_title("Perbandingan Sorting: Bubble Sort vs Selection Sort\n"
                 "(FEFO - First Expired First Out)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    # Tampilkan nilai di atas bar
    for bars in (bars1, bars2):
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f"{height:.3f}",
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8)

    fig.tight_layout()
    fig.savefig(GRAFIK_SORTING, dpi=120)
    plt.close(fig)


def _plot_searching_chart(search_nama_results, search_tgl_results):
    """Membuat grafik bar perbandingan Sequential vs Binary Search."""
    labels = list(search_nama_results.keys())
    seq_nama = [search_nama_results[l]["sequential"] * 1000 for l in labels]
    bin_nama = [search_nama_results[l]["binary"] * 1000 for l in labels]
    seq_tgl = [search_tgl_results[l]["sequential"] * 1000 for l in labels]
    bin_tgl = [search_tgl_results[l]["binary"] * 1000 for l in labels]

    x = range(len(labels))
    width = 0.2

    fig, ax = plt.subplots(figsize=(11, 6))
    b1 = ax.bar([i - 1.5 * width for i in x], seq_nama, width,
                label="Sequential (Nama)", color="#4C72B0")
    b2 = ax.bar([i - 0.5 * width for i in x], bin_nama, width,
                label="Binary (Nama)", color="#55A868")
    b3 = ax.bar([i + 0.5 * width for i in x], seq_tgl, width,
                label="Sequential (Tanggal)", color="#C44E52")
    b4 = ax.bar([i + 1.5 * width for i in x], bin_tgl, width,
                label="Binary (Tanggal)", color="#8172B3")

    ax.set_ylabel("Waktu (ms)")
    ax.set_title("Perbandingan Searching: Sequential vs Binary Search\n"
                 "(Berdasarkan Nama Obat & Tanggal Kedaluwarsa)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

    for bars in (b1, b2, b3, b4):
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f"{height:.3f}",
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", va="bottom", fontsize=7)

    fig.tight_layout()
    fig.savefig(GRAFIK_SEARCHING, dpi=120)
    plt.close(fig)


# ============================================================
# MODUL TAMPILAN DATA
# ============================================================
def display_data(data, limit=50, title="DATA OBAT"):
    """Menampilkan data obat dalam format tabel."""
    print("\n" + "=" * 100)
    print(f"  {title}")
    print("=" * 100)
    print(f"  {'ID':<12} {'NAMA OBAT':<28} {'KATEGORI':<16} "
          f"{'STOK':>6} {'HARGA':>12} {'KEDALUWARSA':<14} {'STATUS':<10}")
    print("-" * 100)

    today = time.strftime("%Y-%m-%d")
    shown = data[:limit]
    for rec in shown:
        status = "KEDALUWARSA" if rec["tanggal_kedaluwarsa"] < today else "OK"
        status_str = f"\033[91m{status}\033[0m" if status == "KEDALUWARSA" else status
        # Pakai format biasa agar aman di semua terminal
        marker = "!" if status == "KEDALUWARSA" else " "
        print(f"  {rec['id']:<12} {rec['nama_obat']:<28} "
              f"{rec['kategori']:<16} {rec['stok']:>6} "
              f"{rec['harga']:>12,.0f} {rec['tanggal_kedaluwarsa']:<14} "
              f"{marker}{status:<9}")

    if len(data) > limit:
        print(f"  ... ({len(data) - limit} record lainnya tidak ditampilkan)")
    print("-" * 100)
    print(f"  Total: {len(data)} record")


def display_search_results(data, indices, key, target):
    """Menampilkan hasil pencarian."""
    if not indices:
        print(f"\n  [TIDAK DITEMUKAN] Tidak ada obat dengan {key} = '{target}'")
        return
    print(f"\n  [DITEMUKAN] {len(indices)} record dengan {key} = '{target}':")
    print(f"  {'ID':<12} {'NAMA OBAT':<28} {'KATEGORI':<16} "
          f"{'STOK':>6} {'HARGA':>12} {'KEDALUWARSA':<14}")
    print("  " + "-" * 96)
    for idx in indices:
        rec = data[idx]
        print(f"  {rec['id']:<12} {rec['nama_obat']:<28} "
              f"{rec['kategori']:<16} {rec['stok']:>6} "
              f"{rec['harga']:>12,.0f} {rec['tanggal_kedaluwarsa']:<14}")


# ============================================================
# MENU INTERAKTIF
# ============================================================
def print_menu():
    """Menampilkan menu utama."""
    print("\n" + "=" * 50)
    print("  SISTEM KELOLA OBAT APOTEK (FEFO)")
    print("  First Expired First Out")
    print("=" * 50)
    print("  1. Buat data simulasi (10 / 1000 data) + tulis CSV")
    print("  2. Muat data dari CSV")
    print("  3. Tampilkan data (urut FEFO + tanda obat kedaluwarsa)")
    print("  4. Sorting   : Bubble Sort / Selection Sort")
    print("  5. Pencarian : Sequential / Binary (nama / tanggal)")
    print("  6. Benchmark perbandingan (10 & 1000 data) + grafik")
    print("  7. Keluar")
    print("=" * 50)


def menu_generate_data():
    """Menu pembuatan data simulasi."""
    print("\n--- Buat Data Simulasi ---")
    print("  1. 10 data")
    print("  2. 1000 data")
    print("  3. Keduanya (10 & 1000)")
    pilihan = input("  Pilihan [1/2/3]: ").strip()

    random.seed()  # seed acak

    if pilihan == "1":
        data = generate_simulation_data(10)
        save_to_csv(data, FILE_CSV_10)
    elif pilihan == "2":
        data = generate_simulation_data(1000)
        save_to_csv(data, FILE_CSV_1000)
    elif pilihan == "3":
        data10 = generate_simulation_data(10)
        save_to_csv(data10, FILE_CSV_10)
        data1000 = generate_simulation_data(1000)
        save_to_csv(data1000, FILE_CSV_1000)
    else:
        print("  [ERROR] Pilihan tidak valid.")


def menu_load_data():
    """Menu memuat data dari CSV."""
    print("\n--- Muat Data dari CSV ---")
    print(f"  1. {FILE_CSV_10}")
    print(f"  2. {FILE_CSV_1000}")
    pilihan = input("  Pilihan [1/2]: ").strip()

    if pilihan == "1":
        return load_from_csv(FILE_CSV_10)
    elif pilihan == "2":
        return load_from_csv(FILE_CSV_1000)
    else:
        print("  [ERROR] Pilihan tidak valid.")
        return []


def menu_display_data(data):
    """Menu menampilkan data."""
    if not data:
        print("\n  [ERROR] Belum ada data dimuat. Gunakan menu 1 atau 2 dulu.")
        return

    print("\n--- Tampilkan Data ---")
    print("  1. Urut asli (sesuai CSV)")
    print("  2. Urut FEFO (Bubble Sort by tanggal kedaluwarsa)")
    print("  3. Urut FEFO (Selection Sort by tanggal kedaluwarsa)")
    pilihan = input("  Pilihan [1/2/3]: ").strip()

    if pilihan == "1":
        display_data(data, title="DATA OBAT (URUT ASLI)")
    elif pilihan == "2":
        sorted_data = bubble_sort(data, key="tanggal_kedaluwarsa")
        display_data(sorted_data, title="DATA OBAT (URUT FEFO - BUBBLE SORT)")
    elif pilihan == "3":
        sorted_data = selection_sort(data, key="tanggal_kedaluwarsa")
        display_data(sorted_data,
                     title="DATA OBAT (URUT FEFO - SELECTION SORT)")
    else:
        print("  [ERROR] Pilihan tidak valid.")


def menu_sorting(data):
    """Menu pengurutan data."""
    if not data:
        print("\n  [ERROR] Belum ada data dimuat. Gunakan menu 1 atau 2 dulu.")
        return

    print("\n--- Sorting Data ---")
    print("  1. Bubble Sort (by tanggal kedaluwarsa / FEFO)")
    print("  2. Selection Sort (by tanggal kedaluwarsa / FEFO)")
    print("  3. Bubble Sort (by nama obat)")
    print("  4. Selection Sort (by nama obat)")
    pilihan = input("  Pilihan [1/2/3/4]: ").strip()

    if pilihan in ("1", "2", "3", "4"):
        if pilihan in ("1", "3"):
            algo_name = "Bubble Sort"
            sort_fn = bubble_sort
        else:
            algo_name = "Selection Sort"
            sort_fn = selection_sort

        if pilihan in ("1", "2"):
            key = "tanggal_kedaluwarsa"
            key_label = "tanggal kedaluwarsa (FEFO)"
        else:
            key = "nama_obat"
            key_label = "nama obat"

        t0 = time.perf_counter()
        sorted_data = sort_fn(data, key=key)
        t1 = time.perf_counter()
        elapsed = (t1 - t0) * 1000

        print(f"\n  [OK] {algo_name} by {key_label} selesai "
              f"({elapsed:.4f} ms)")
        display_data(sorted_data,
                     title=f"HASIL {algo_name.upper()} BY "
                           f"{key_label.upper()}")
    else:
        print("  [ERROR] Pilihan tidak valid.")


def menu_searching(data):
    """Menu pencarian data."""
    if not data:
        print("\n  [ERROR] Belum ada data dimuat. Gunakan menu 1 atau 2 dulu.")
        return

    print("\n--- Pencarian Data ---")
    print("  1. Sequential Search (by nama obat)")
    print("  2. Sequential Search (by tanggal kedaluwarsa)")
    print("  3. Binary Search (by nama obat) - data harus terurut nama")
    print("  4. Binary Search (by tanggal kedaluwarsa) - data harus terurut tgl")
    pilihan = input("  Pilihan [1/2/3/4]: ").strip()

    if pilihan not in ("1", "2", "3", "4"):
        print("  [ERROR] Pilihan tidak valid.")
        return

    # Tentukan algoritma dan key
    if pilihan in ("1", "2"):
        search_fn = sequential_search
        algo_name = "Sequential Search"
        search_data = data  # sequential bisa di data apa pun
    else:
        search_fn = binary_search
        algo_name = "Binary Search"

    if pilihan in ("1", "3"):
        key = "nama_obat"
        key_label = "nama obat"
        target = input("  Masukkan NAMA OBAT yang dicari: ").strip()
    else:
        key = "tanggal_kedaluwarsa"
        key_label = "tanggal kedaluwarsa"
        target = input("  Masukkan TANGGAL KEDALUWARSA (YYYY-MM-DD): "
                       ).strip()

    # Untuk binary search, data harus terurut berdasarkan key
    if pilihan in ("3", "4"):
        print(f"  [INFO] Data diurutkan dulu dengan Bubble Sort by "
              f"{key_label} untuk prasyarat Binary Search...")
        search_data = bubble_sort(data, key=key)

    t0 = time.perf_counter()
    hasil = search_fn(search_data, target, key=key)
    t1 = time.perf_counter()
    elapsed = (t1 - t0) * 1000

    print(f"\n  [INFO] {algo_name} by {key_label} selesai "
          f"({elapsed:.4f} ms)")

    # Tampilkan hasil (index pada search_data)
    display_search_results(search_data, hasil, key_label, target)


def menu_benchmark():
    """Menu benchmark perbandingan algoritma."""
    print("\n--- Benchmark Perbandingan ---")
    print("  [INFO] Membutuhkan data 10 dan 1000 data.")
    print("  1. Jalankan benchmark (generate data jika belum ada)")
    print("  2. Kembali ke menu utama")
    pilihan = input("  Pilihan [1/2]: ").strip()

    if pilihan != "1":
        return

    # Load atau generate data
    data_10 = load_from_csv(FILE_CSV_10)
    if not data_10:
        print("  [INFO] Membuat data simulasi 10 data...")
        data_10 = generate_simulation_data(10)
        save_to_csv(data_10, FILE_CSV_10)

    data_1000 = load_from_csv(FILE_CSV_1000)
    if not data_1000:
        print("  [INFO] Membuat data simulasi 1000 data...")
        data_1000 = generate_simulation_data(1000)
        save_to_csv(data_1000, FILE_CSV_1000)

    runs_input = input("  Jumlah run rata-rata [default 5]: ").strip()
    runs = int(runs_input) if runs_input.isdigit() and int(runs_input) > 0 \
        else 5

    run_full_benchmark(data_10, data_1000, runs=runs)


# ============================================================
# FUNGSI UTAMA
# ============================================================
def main():
    """Fungsi utama dengan menu interaktif."""
    data = []  # data aktif di memori

    print("\n" + "=" * 60)
    print("  SELAMAT DATANG DI SISTEM KELOLA OBAT APOTEK (FEFO)")
    print("  First Expired First Out")
    print("  Pencarian: Sequential & Binary Search")
    print("  Pengurutan: Bubble Sort & Selection Sort")
    print("=" * 60)

    while True:
        print_menu()
        pilihan = input("  Masukkan pilihan (1-7): ").strip()

        if pilihan == "1":
            menu_generate_data()
        elif pilihan == "2":
            loaded = menu_load_data()
            if loaded:
                data = loaded
        elif pilihan == "3":
            menu_display_data(data)
        elif pilihan == "4":
            menu_sorting(data)
        elif pilihan == "5":
            menu_searching(data)
        elif pilihan == "6":
            menu_benchmark()
        elif pilihan == "7":
            print("\n  Terima kasih! Sampai jumpa.")
            break
        else:
            print("  [ERROR] Pilihan tidak valid. Silakan pilih 1-7.")

        input("\n  [Tekan ENTER untuk melanjutkan...]")


if __name__ == "__main__":
    main()
