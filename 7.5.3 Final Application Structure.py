# ============================================================
# Bagian 5.3 - Final Application Structure
# (File final aplikasi: data_visualizer_final.py)
# (Lanjutan dari bagian sebelumnya. Bagian yang diubah dari
#  kode modul ditandai dengan komentar "PERBAIKAN".)
#
# Catatan perbaikan (perbaikan dari 7.2 sampai 7.4 tetap dipakai):
#   1. Panel kontrol kiri dibuat bisa di-scroll (scrollbar + roda mouse).
#      Kontrol data yang baru tidak muat lagi di panel setinggi jendela,
#      sehingga di kode modul tombol-tombolnya terdorong keluar layar.
#   2. Box plot memakai tick_labels=, bukan labels=. Parameter labels=
#      sudah dihapus di matplotlib versi baru dan memunculkan
#      TypeError: Axes.boxplot() got an unexpected keyword argument 'labels'
#   3. setup_data_controls() dipanggil sebelum plot awal digambar
#      (sama seperti perbaikan urutan di 7.2).
#   4. Setelah mode subplot aktif, self.ax sudah terhapus dari figure,
#      sehingga di kode modul slider, pilihan fungsi, dan jenis plot
#      tidak mengubah apa-apa. Sekarang aplikasi otomatis kembali ke
#      single plot (checkbox subplot ikut dimatikan) saat kontrol lain dipakai.
#   5. Simulasi real-time memakai root.after(), bukan threading. Tkinter
#      tidak thread-safe, dan dengan thread, Stop lalu Start cepat bisa
#      menjalankan dua loop sekaligus.
#   6. Sumbu waktu memakai penghitung sendiri. Di kode modul timestamp =
#      len(self.realtime_data), yang berhenti di 50 setelah data penuh,
#      sehingga semua titik baru menumpuk di x = 50.
#   7. set_xlim memakai timestamps[0]. Di kode modul timestamps[-50]
#      menyebabkan IndexError saat data masih 11 sampai 49 titik, sehingga
#      grafik real-time membeku sampai data mencapai 50 titik.
#   8. Handler Plot Style diberi nama on_plot_style_change(). Di modul
#      namanya on_style_change(), sama dengan handler warna/style garis
#      dari 7.2, sehingga handler lama tertimpa.
#   9. Style "seaborn" sudah tidak ada di matplotlib baru; dipetakan ke
#      "seaborn-v0_8". Style di-reset ke "default" dulu agar tidak menumpuk.
#  10. Setelah ganti style, figure dan axes dibuat ulang. Style hanya
#      berlaku pada axes baru; di kode modul dark_background menghasilkan
#      teks putih di atas latar putih (tulisan tidak terlihat).
#  11. Color scheme memakai matplotlib.colormaps[...]. plt.cm.get_cmap()
#      sudah dihapus, sehingga di kode modul color scheme diam-diam tidak
#      berpengaruh. "warm" bukan nama colormap; dipetakan ke "autumn".
#  12. Show Grid dipatuhi di semua plot. grid(False, alpha=0.3) di kode
#      modul justru MENYALAKAN grid, dan grid muncul lagi setiap replot.
#  13. Save Plot memakai warna latar figure, bukan selalu putih, supaya
#      plot bertema gelap tetap terbaca saat disimpan.
#  14. Status bar dipasang paling awal agar selalu kebagian tempat di
#      bawah jendela. Status "Loading data..." baru muncul setelah file
#      dipilih (di kode modul status tertahan kalau dialog dibatalkan).
#  15. Menu Tools > Real-time Mode memakai handler toggle_realtime_menu().
#      Checkbutton di menu sudah mengubah realtime_active SEBELUM command
#      dipanggil, sehingga di kode modul toggle_realtime() mengira simulasi
#      sedang berjalan dan langsung menghentikannya (menu tidak berfungsi).
#  16. refresh_plot() (F5) memakai plot_data() agar mode subplot ikut
#      tergambar, dan reset_view() berlaku untuk semua axes (termasuk subplot).
#  17. on_closing(): simulasi real-time baru dihentikan setelah pengguna
#      menekan OK. Di kode modul, menekan Cancel tetap menghentikan simulasi
#      diam-diam, sementara tombolnya masih bertuliskan "Stop Real-time".
#  18. Shortcut juga dipasang untuk huruf besar. Tkinter membedakan
#      <Control-o> dan <Control-O>, jadi saat Caps Lock menyala shortcut
#      modul tidak bereaksi.
#  19. show_data_info() menghitung kolom teks dengan include=['object',
#      'string']. Di pandas 3 teks bertipe 'str', dan include=['object']
#      saja memunculkan peringatan deprecated.
#  20. plot_data_advanced() versi 5.2 memakai tick_labels= untuk box plot.
#      labels= di kode modul menyebabkan TypeError, sehingga jenis plot
#      "box" selalu berakhir dengan dialog "Failed to plot data".
#  21. Scatter memakai color=, bukan c=. Dengan color scheme selain default,
#      c=(warna) memunculkan peringatan matplotlib.
#  22. Grid memakai _atur_grid(). Di kode modul grid hanya dinyalakan, tidak
#      pernah dimatikan, sehingga dengan style ggplot/seaborn grid tetap
#      tampil walaupun Show Grid dimatikan.
# ============================================================

# ------------------------------------------------------------
# SECTION 1: Import library
# ------------------------------------------------------------
import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np

# Import tambahan untuk visualisasi data (praktikum 3.1)
import pandas as pd
from tkinter import filedialog
import matplotlib.dates as mdates
from datetime import datetime, timedelta

# Praktikum 3.4: modul memakai import threading dan time.
# PERBAIKAN: simulasi real-time di sini memakai root.after(), jadi
# kedua import tersebut tidak diperlukan. (Struktur final di modul 5.3
# juga mencantumkan import threading; tetap tidak diperlukan di sini.)

# Praktikum 4.4: akses colormap
import matplotlib

# Praktikum 4.5: mengukur waktu render
import time


class DataVisualizer:

    # ------------------------------------------------------------
    # SECTION 2: Inisialisasi jendela utama
    # ------------------------------------------------------------
    def __init__(self, root):
        self.root = root
        self.root.title("Data Visualizer - Professional Data Visualization Tool")
        self.root.geometry("1200x800")
        self.root.configure(bg="white")

        # Initialize variables
        self.current_data = None
        self.annotations = []
        self.realtime_data = []
        self.max_points = 50

        # PERBAIKAN: status bar dipasang paling awal supaya selalu
        # kebagian tempat di bagian bawah jendela
        self.setup_status_bar()

        self.setup_ui()
        self.setup_plot()
        self.setup_controls()
        self.setup_data_controls()
        self.setup_export_controls()
        self.setup_interactive_features()
        self.setup_theme_controls()

        # Setup menu and shortcuts (praktikum 5.1)
        self.create_menu_bar()
        self.setup_keyboard_shortcuts()

        # Handle window closing
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        # PERBAIKAN: plot awal digambar setelah semua kontrol dibuat
        self.update_plot()
        self.update_status("Ready - Load data or use function generator")

    # ------------------------------------------------------------
    # SECTION 3: Layout frame (kontrol di kiri, plot di kanan)
    # ------------------------------------------------------------
    def setup_ui(self):
        # Frame utama
        main_frame = tk.Frame(self.root, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Frame untuk kontrol (kiri)
        # PERBAIKAN: panel kontrol dibuat bisa di-scroll, karena kontrol
        # fungsi + kontrol data tidak muat dalam tinggi jendela.
        kontrol_luar = tk.Frame(main_frame, bg="lightblue", width=250)
        kontrol_luar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        kontrol_luar.pack_propagate(False)  # Maintain fixed width

        self.control_canvas = tk.Canvas(kontrol_luar, bg="lightblue", highlightthickness=0)
        control_scroll = tk.Scrollbar(kontrol_luar, orient=tk.VERTICAL,
                                      command=self.control_canvas.yview)
        self.control_canvas.configure(yscrollcommand=control_scroll.set)
        control_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.control_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Semua kontrol tetap ditaruh di self.control_frame seperti di modul
        self.control_frame = tk.Frame(self.control_canvas, bg="lightblue")
        jendela_kontrol = self.control_canvas.create_window(
            (0, 0), window=self.control_frame, anchor="nw")
        self.control_frame.bind(
            "<Configure>",
            lambda e: self.control_canvas.configure(scrollregion=self.control_canvas.bbox("all")))
        self.control_canvas.bind(
            "<Configure>",
            lambda e: self.control_canvas.itemconfig(jendela_kontrol, width=e.width))

        # Scroll panel dengan roda mouse
        self.root.bind_all("<MouseWheel>", self._scroll_panel)

        # Frame untuk plot (kanan)
        self.plot_frame = tk.Frame(main_frame, bg="white")
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Judul di control frame
        title_label = tk.Label(
            self.control_frame,
            text="KONTROL VISUALISASI",
            font=("Arial", 14, "bold"),
            bg="lightblue"
        )
        title_label.pack(pady=20)

    def _scroll_panel(self, event):
        # Hanya scroll kalau kursor ada di atas panel kontrol, dan bukan di
        # atas combobox (roda mouse di combobox dipakai untuk ganti pilihan)
        # PERBAIKAN: path widget dibaca langsung dari Tk. winfo_containing()
        # gagal (KeyError: 'popdown') saat kursor ada di atas daftar dropdown
        # combobox yang sedang terbuka, karena daftar itu bukan widget tkinter.
        path = str(self.root.tk.call("winfo", "containing", "-displayof",
                                     self.root._w, event.x_root, event.y_root))
        if not path.startswith(str(self.control_canvas)):
            return
        if ".popdown" in path or self.root.tk.call("winfo", "class", path) == "TCombobox":
            return
        self.control_canvas.yview_scroll(int(-event.delta / 120), "units")

    # ------------------------------------------------------------
    # SECTION 4: Membuat figure, canvas, dan toolbar
    # ------------------------------------------------------------
    def setup_plot(self):
        # Membuat Figure matplotlib
        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)

        # Embed plot ke dalam Tkinter
        # PERBAIKAN: canvas dibuat dulu; plot awal digambar di __init__
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Toolbar navigasi
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.plot_frame)
        self.toolbar.update()

    # ------------------------------------------------------------
    # SECTION 5: Kontrol di panel kiri
    # ------------------------------------------------------------
    def setup_controls(self):
        # Variabel kontrol
        self.frequency = tk.DoubleVar(value=1.0)
        self.amplitude = tk.DoubleVar(value=1.0)
        self.phase = tk.DoubleVar(value=0.0)

        # --- 5a. Kontrol frekuensi (praktikum 2.1) ----------------
        freq_label = tk.Label(
            self.control_frame,
            text="Frekuensi:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        freq_label.pack(pady=(8, 5))

        freq_scale = tk.Scale(
            self.control_frame,
            from_=0.1,
            to=5.0,
            resolution=0.1,
            orient=tk.HORIZONTAL,
            variable=self.frequency,
            command=self.on_parameter_change,
            length=200,
            bg="lightblue"
        )
        freq_scale.pack(pady=0)

        # Label untuk menampilkan nilai
        self.freq_value_label = tk.Label(
            self.control_frame,
            text=f"Nilai: {self.frequency.get()}",
            font=("Arial", 10),
            bg="lightblue"
        )
        self.freq_value_label.pack()

        # --- 5b. Kontrol amplitudo (praktikum 2.2) ----------------
        amp_label = tk.Label(
            self.control_frame,
            text="Amplitudo:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        amp_label.pack(pady=(8, 5))

        amp_scale = tk.Scale(
            self.control_frame,
            from_=0.1,
            to=3.0,
            resolution=0.1,
            orient=tk.HORIZONTAL,
            variable=self.amplitude,
            command=self.on_parameter_change,
            length=200,
            bg="lightblue"
        )
        amp_scale.pack(pady=0)

        self.amp_value_label = tk.Label(
            self.control_frame,
            text=f"Nilai: {self.amplitude.get()}",
            font=("Arial", 10),
            bg="lightblue"
        )
        self.amp_value_label.pack()

        # --- 5c. Kontrol phase (praktikum 2.2) --------------------
        phase_label = tk.Label(
            self.control_frame,
            text="Phase:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        phase_label.pack(pady=(8, 5))

        phase_scale = tk.Scale(
            self.control_frame,
            from_=0.0,
            to=6.28,  # 2π
            resolution=0.1,
            orient=tk.HORIZONTAL,
            variable=self.phase,
            command=self.on_parameter_change,
            length=200,
            bg="lightblue"
        )
        phase_scale.pack(pady=0)

        self.phase_value_label = tk.Label(
            self.control_frame,
            text=f"Nilai: {self.phase.get()}",
            font=("Arial", 10),
            bg="lightblue"
        )
        self.phase_value_label.pack()

        # --- 5d. Pemilihan jenis fungsi (praktikum 2.3) -----------
        func_label = tk.Label(
            self.control_frame,
            text="Jenis Fungsi:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        func_label.pack(pady=(12, 5))

        self.function_type = tk.StringVar(value="sin")
        function_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.function_type,
            values=["sin", "cos", "tan", "exp", "log"],
            state="readonly",
            width=18
        )
        function_combo.pack(pady=5)
        function_combo.bind("<<ComboboxSelected>>", self.on_function_change)

        # --- 5e. Pemilihan warna (praktikum 2.4) ------------------
        color_label = tk.Label(
            self.control_frame,
            text="Warna Garis:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        color_label.pack(pady=(8, 5))

        self.line_color = tk.StringVar(value="blue")
        color_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.line_color,
            values=["blue", "red", "green", "orange", "purple", "brown", "pink"],
            state="readonly",
            width=18
        )
        color_combo.pack(pady=5)
        color_combo.bind("<<ComboboxSelected>>", self.on_style_change)

        # --- 5f. Pemilihan style garis (praktikum 2.4) ------------
        style_label = tk.Label(
            self.control_frame,
            text="Style Garis:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        style_label.pack(pady=(8, 5))

        self.line_style = tk.StringVar(value="-")
        style_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.line_style,
            values=["-", "--", "-.", ":", "o-", "s-", "^-"],
            state="readonly",
            width=18
        )
        style_combo.pack(pady=5)
        style_combo.bind("<<ComboboxSelected>>", self.on_style_change)

        # --- 5g. Ketebalan garis (praktikum 2.4) ------------------
        width_label = tk.Label(
            self.control_frame,
            text="Ketebalan Garis:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        width_label.pack(pady=(8, 5))

        self.line_width = tk.DoubleVar(value=2.0)
        width_scale = tk.Scale(
            self.control_frame,
            from_=0.5,
            to=5.0,
            resolution=0.5,
            orient=tk.HORIZONTAL,
            variable=self.line_width,
            command=self.on_style_change,
            length=200,
            bg="lightblue"
        )
        width_scale.pack(pady=0)

    # ------------------------------------------------------------
    # SECTION 6: Kontrol data di panel kiri (praktikum 3.1 dst.)
    # ------------------------------------------------------------
    def setup_data_controls(self):
        # --- 6a. Load CSV dan sample data (praktikum 3.1) ---------
        # Separator
        separator = tk.Frame(self.control_frame, height=2, bg="darkblue")
        separator.pack(fill=tk.X, pady=20)

        # Label untuk data section
        data_label = tk.Label(
            self.control_frame,
            text="VISUALISASI DATA",
            font=("Arial", 14, "bold"),
            bg="lightblue"
        )
        data_label.pack(pady=10)

        # Button untuk load data
        load_btn = tk.Button(
            self.control_frame,
            text="Load Data CSV",
            font=("Arial", 11, "bold"),
            command=self.load_data,
            bg="orange",
            fg="white",
            width=20
        )
        load_btn.pack(pady=5)

        # Button untuk generate sample data
        sample_btn = tk.Button(
            self.control_frame,
            text="Generate Sample Data",
            font=("Arial", 11),
            command=self.generate_sample_data,
            bg="green",
            fg="white",
            width=20
        )
        sample_btn.pack(pady=5)

        # Info label untuk status data
        self.data_info_label = tk.Label(
            self.control_frame,
            text="Belum ada data dimuat",
            font=("Arial", 9),
            bg="lightblue",
            wraplength=200
        )
        self.data_info_label.pack(pady=10)

        # Variabel untuk menyimpan data
        self.current_data = None

        # --- 6b. Pemilihan jenis plot (praktikum 3.2) -------------
        plot_type_label = tk.Label(
            self.control_frame,
            text="Jenis Plot:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        plot_type_label.pack(pady=(15, 5))

        self.plot_type = tk.StringVar(value="line")
        plot_type_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.plot_type,
            values=["line", "scatter", "bar", "histogram", "box"],
            state="readonly",
            width=18
        )
        plot_type_combo.pack(pady=5)
        plot_type_combo.bind("<<ComboboxSelected>>", self.on_plot_type_change)

        # --- 6c. Checkbox multiple subplot (praktikum 3.3) --------
        self.use_subplot = tk.BooleanVar(value=False)
        subplot_check = tk.Checkbutton(
            self.control_frame,
            text="Gunakan Multiple Subplot",
            variable=self.use_subplot,
            command=self.toggle_subplot,
            font=("Arial", 10),
            bg="lightblue"
        )
        subplot_check.pack(pady=10)

        # --- 6d. Simulasi real-time (praktikum 3.4) ---------------
        realtime_label = tk.Label(
            self.control_frame,
            text="Real-time Simulation:",
            font=("Arial", 12, "bold"),
            bg="lightblue"
        )
        realtime_label.pack(pady=(20, 5))

        self.realtime_active = tk.BooleanVar(value=False)
        self.realtime_btn = tk.Button(
            self.control_frame,
            text="Start Real-time",
            font=("Arial", 11),
            command=self.toggle_realtime,
            bg="red",
            fg="white",
            width=20
        )
        self.realtime_btn.pack(pady=5)

        # Kecepatan update
        speed_label = tk.Label(
            self.control_frame,
            text="Update Speed (ms):",
            font=("Arial", 10),
            bg="lightblue"
        )
        speed_label.pack(pady=(10, 2))

        self.update_speed = tk.IntVar(value=500)
        speed_scale = tk.Scale(
            self.control_frame,
            from_=100,
            to=2000,
            resolution=100,
            orient=tk.HORIZONTAL,
            variable=self.update_speed,
            length=180,
            bg="lightblue"
        )
        speed_scale.pack(pady=(5, 20))

        # Initialize real-time data
        self.realtime_data = []
        self.max_points = 50
        self.realtime_counter = 0   # PERBAIKAN: penghitung waktu sendiri
        self.realtime_job = None    # PERBAIKAN: ID jadwal after() yang aktif

    # ------------------------------------------------------------
    # SECTION 7a: Event saat slider digeser
    # ------------------------------------------------------------
    def on_parameter_change(self, value=None):
        # Update semua label nilai
        self.freq_value_label.config(text=f"Nilai: {self.frequency.get()}")
        self.amp_value_label.config(text=f"Nilai: {self.amplitude.get()}")
        self.phase_value_label.config(text=f"Nilai: {round(self.phase.get(), 2)}")
        # Update plot
        self.update_plot()

    # Event saat jenis fungsi dipilih (praktikum 2.3)
    def on_function_change(self, event=None):
        self.update_plot()

    # Event saat warna/style/ketebalan diubah (praktikum 2.4)
    def on_style_change(self, value=None):
        self.update_plot()

    # ------------------------------------------------------------
    # SECTION 7b: Menggambar ulang plot fungsi
    # ------------------------------------------------------------
    def update_plot(self):
        # PERBAIKAN: kembali ke single plot kalau mode subplot sedang aktif
        self._pastikan_single_plot()

        # Clear plot sebelumnya
        self.ax.clear()

        # Parameter
        x = np.linspace(0, 10, 100)
        freq = self.frequency.get()
        amp = self.amplitude.get()
        phase = self.phase.get()
        func_type = self.function_type.get()
        color = self.line_color.get()
        style = self.line_style.get()
        width = self.line_width.get()

        # Hitung y berdasarkan jenis fungsi
        try:
            if func_type == "sin":
                y = amp * np.sin(freq * x + phase)
                title = f"y = {amp} × sin({freq}x + {round(phase, 2)})"
            elif func_type == "cos":
                y = amp * np.cos(freq * x + phase)
                title = f"y = {amp} × cos({freq}x + {round(phase, 2)})"
            elif func_type == "tan":
                y = amp * np.tan(freq * x + phase)
                # Limit y untuk tan agar tidak terlalu ekstrem
                y = np.clip(y, -10, 10)
                title = f"y = {amp} × tan({freq}x + {round(phase, 2)})"
            elif func_type == "exp":
                y = amp * np.exp(freq * (x - 5) + phase)
                y = np.clip(y, 0, 100)  # Limit untuk exp
                title = f"y = {amp} × exp({freq}(x-5) + {round(phase, 2)})"
            elif func_type == "log":
                y = amp * np.log(freq * x + 1) + phase
                title = f"y = {amp} × log({freq}x + 1) + {round(phase, 2)}"

        except:
            # Fallback ke sin jika ada error
            y = amp * np.sin(freq * x + phase)
            title = f"y = {amp} × sin({freq}x + {round(phase, 2)})"

        # Plot dengan style yang dipilih
        # PERBAIKAN: style dikirim sebagai format string (argumen ke-3),
        # bukan linestyle=style. Pilihan "o-", "s-", "^-" berisi marker
        # (titik/kotak/segitiga), dan linestyle= menolaknya dengan
        # ValueError sehingga grafik menjadi kosong.
        self.ax.plot(x, y, style, color=color, linewidth=width)
        self.ax.set_title(title, fontsize=14)
        self.ax.set_xlabel("X", fontsize=12)
        self.ax.set_ylabel("Y", fontsize=12)
        self._atur_grid(self.ax)  # PERBAIKAN: ikut Show Grid

        # Refresh canvas
        self.canvas.draw()

    # ------------------------------------------------------------
    # SECTION 8: Membaca CSV dan membuat sample data (praktikum 3.1)
    # ------------------------------------------------------------
    def load_data(self):
        file_path = filedialog.askopenfilename(
            title="Pilih file CSV",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )

        if file_path:
            # Praktikum 4.5: status loading
            # PERBAIKAN: ditaruh setelah file dipilih, supaya status tidak
            # tertahan di "Loading data..." kalau dialog dibatalkan
            self.update_status("Loading data...")
            try:
                # Baca CSV
                self.current_data = pd.read_csv(file_path)

                # Update info label
                rows, cols = self.current_data.shape
                self.data_info_label.config(
                    text=f"Data dimuat:\n{rows} baris, {cols} kolom\nFile: {file_path.split('/')[-1]}"
                )

                # Plot data
                self.plot_data()

                # Praktikum 4.5: status selesai
                self.update_status(f"Data loaded: {rows} rows")

            except Exception as e:
                self.update_status("Gagal memuat data")
                messagebox.showerror("Error", f"Gagal membaca file:\n{str(e)}")

    def generate_sample_data(self):
        # Generate data sample yang menarik
        dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')

        # Simulasi data penjualan dengan tren dan noise
        trend = np.linspace(100, 200, len(dates))
        seasonal = 30 * np.sin(2 * np.pi * np.arange(len(dates)) / 365.25)
        noise = np.random.normal(0, 15, len(dates))
        sales = trend + seasonal + noise

        # Simulasi data temperature
        temp_base = 25 + 10 * np.sin(2 * np.pi * np.arange(len(dates)) / 365.25)
        temp_noise = np.random.normal(0, 5, len(dates))
        temperature = temp_base + temp_noise

        # Buat DataFrame
        self.current_data = pd.DataFrame({
            'Date': dates,
            'Sales': sales,
            'Temperature': temperature,
            'Category_A': sales * 0.6 + np.random.normal(0, 10, len(dates)),
            'Category_B': sales * 0.4 + np.random.normal(0, 8, len(dates))
        })

        # Update info label
        rows, cols = self.current_data.shape
        self.data_info_label.config(
            text=f"Sample data dibuat:\n{rows} baris, {cols} kolom\nData penjualan tahunan"
        )

        # Plot data
        self.plot_data()

    def plot_data(self):
        # Praktikum 3.2: plot_data() kini memakai plot_data_advanced()
        # PERBAIKAN: kalau mode subplot sedang aktif, data baru langsung
        # digambar sebagai subplot
        if self.use_subplot.get():
            self.setup_subplot()
        else:
            self.plot_data_advanced()

    # ------------------------------------------------------------
    # SECTION 9: Jenis plot untuk data (praktikum 3.2)
    # ------------------------------------------------------------
    def on_plot_type_change(self, event=None):
        if self.current_data is not None:
            # PERBAIKAN: jenis plot hanya berlaku di mode single plot
            self._pastikan_single_plot()
            self.plot_data_advanced()
        else:
            messagebox.showwarning("Peringatan", "Muat data terlebih dahulu!")

    def plot_data_advanced(self):
        # Praktikum 5.2: versi baru dengan validasi data dan error handling
        if not self.validate_data_requirements():
            return

        def _plot():
            start_time = time.time()
            self.update_status("Plotting data...")

            # Clear plot
            self.ax.clear()

            numeric_columns = self.current_data.select_dtypes(include=[np.number]).columns
            date_columns = self.current_data.select_dtypes(include=['datetime64']).columns

            plot_type = self.plot_type.get()
            colors = self.get_colors(len(numeric_columns))

            if plot_type == "line":
                if len(date_columns) > 0 and len(numeric_columns) > 0:
                    date_col = date_columns[0]
                    for i, col in enumerate(numeric_columns[:3]):
                        self.ax.plot(
                            self.current_data[date_col],
                            self.current_data[col],
                            color=colors[i],
                            label=col,
                            linewidth=2
                        )
                    self.ax.set_xlabel('Tanggal')
                    self.ax.legend()
                elif len(numeric_columns) >= 1:
                    col = numeric_columns[0]
                    self.ax.plot(self.current_data[col], color=colors[0], linewidth=2)
                    self.ax.set_xlabel('Index')
                    self.ax.set_ylabel(col)

            elif plot_type == "scatter":
                if len(numeric_columns) >= 2:
                    x_col, y_col = numeric_columns[0], numeric_columns[1]
                    self.ax.scatter(
                        self.current_data[x_col],
                        self.current_data[y_col],
                        alpha=0.6,
                        s=50,
                        color=colors[0]  # PERBAIKAN: color=, bukan c=
                    )
                    self.ax.set_xlabel(x_col)
                    self.ax.set_ylabel(y_col)

            elif plot_type == "bar":
                if len(numeric_columns) >= 1:
                    col = numeric_columns[0]
                    data_sample = self.current_data[col].head(20)
                    self.ax.bar(range(len(data_sample)), data_sample, color=colors[0])
                    self.ax.set_xlabel('Index')
                    self.ax.set_ylabel(col)

            elif plot_type == "histogram":
                if len(numeric_columns) >= 1:
                    col = numeric_columns[0]
                    self.ax.hist(
                        self.current_data[col].dropna(),
                        bins=30,
                        alpha=0.7,
                        color=colors[0],
                        edgecolor='black'
                    )
                    self.ax.set_xlabel(col)
                    self.ax.set_ylabel('Frekuensi')

            elif plot_type == "box":
                if len(numeric_columns) >= 1:
                    data_to_plot = [self.current_data[col].dropna() for col in numeric_columns[:5]]
                    labels = numeric_columns[:5].tolist()
                    # PERBAIKAN: tick_labels= (labels= sudah dihapus di matplotlib baru)
                    bp = self.ax.boxplot(data_to_plot, tick_labels=labels, patch_artist=True)
                    for patch, color in zip(bp['boxes'], colors):
                        patch.set_facecolor(color)
                    self.ax.set_ylabel('Nilai')
                    plt.setp(self.ax.xaxis.get_majorticklabels(), rotation=45)

            self.ax.set_title(f'{plot_type.title()} Plot')
            # PERBAIKAN: grid dinyalakan ATAU dimatikan sesuai Show Grid
            self._atur_grid(self.ax)

            self.fig.tight_layout()
            self.canvas.draw()

            self.update_performance_info(start_time)
            self.update_status("Plot ready")

        self.safe_execute(_plot, "Failed to plot data")

    # ------------------------------------------------------------
    # SECTION 10: Subplot dan multiple plots (praktikum 3.3)
    # ------------------------------------------------------------
    def toggle_subplot(self):
        if self.current_data is not None:
            self.setup_subplot() if self.use_subplot.get() else self.setup_single_plot()
        else:
            messagebox.showwarning("Peringatan", "Muat data terlebih dahulu!")
            self.use_subplot.set(False)

    def setup_single_plot(self):
        # Reset ke single plot
        self.fig.clear()
        self.ax = self.fig.add_subplot(111)
        self.plot_data_advanced()

    def _pastikan_single_plot(self):
        # PERBAIKAN: setelah setup_subplot(), self.ax sudah terhapus dari
        # figure. Sebelum menggambar plot tunggal (slider, jenis plot,
        # real-time), buat ulang satu axes dan matikan checkbox subplot.
        if self.use_subplot.get():
            self.use_subplot.set(False)
            self.fig.clear()
            self.ax = self.fig.add_subplot(111)

    def setup_subplot(self):
        if self.current_data is None:
            return

        # Clear figure
        self.fig.clear()

        numeric_columns = self.current_data.select_dtypes(include=[np.number]).columns
        n_cols = len(numeric_columns)

        if n_cols < 2:
            messagebox.showinfo("Info", "Minimal 2 kolom numerik diperlukan untuk subplot")
            self.use_subplot.set(False)
            self.setup_single_plot()
            return

        # Tentukan layout subplot
        if n_cols == 2:
            rows, cols = 1, 2
        elif n_cols == 3:
            rows, cols = 2, 2
        elif n_cols == 4:
            rows, cols = 2, 2
        else:
            rows, cols = 2, 3

        # Limit maksimal 6 subplot
        n_plots = min(n_cols, 6)

        # Buat subplot
        for i in range(n_plots):
            ax = self.fig.add_subplot(rows, cols, i+1)
            col = numeric_columns[i]

            # Plot berbagai jenis untuk setiap subplot
            if i % 4 == 0:  # Line plot
                ax.plot(self.current_data[col], color='blue', linewidth=1.5)
                ax.set_title(f'Line: {col}')
            elif i % 4 == 1:  # Histogram
                ax.hist(self.current_data[col].dropna(), bins=20, alpha=0.7, color='green')
                ax.set_title(f'Histogram: {col}')
            elif i % 4 == 2:  # Box plot
                ax.boxplot(self.current_data[col].dropna())
                ax.set_title(f'Box: {col}')
            else:  # Scatter dengan kolom pertama
                if len(numeric_columns) > 1:
                    ax.scatter(self.current_data[numeric_columns[0]],
                              self.current_data[col], alpha=0.6)
                    ax.set_title(f'Scatter: {col}')

            self._atur_grid(ax)  # PERBAIKAN: ikut Show Grid

        self.fig.tight_layout()
        self.canvas.draw()

    # ------------------------------------------------------------
    # SECTION 11: Simulasi data real-time (praktikum 3.4)
    # ------------------------------------------------------------
    def toggle_realtime(self):
        if not self.realtime_active.get():
            # Start real-time
            self.realtime_active.set(True)
            self.realtime_btn.config(text="Stop Real-time", bg="green")
            self.start_realtime_loop()
        else:
            # Stop real-time
            self.realtime_active.set(False)
            self.realtime_btn.config(text="Start Real-time", bg="red")
            # PERBAIKAN: batalkan jadwal berikutnya supaya tidak ada loop ganda
            if self.realtime_job:
                self.root.after_cancel(self.realtime_job)
                self.realtime_job = None

    def start_realtime_loop(self):
        # PERBAIKAN: di modul bernama start_realtime_thread() dan memakai
        # threading + time.sleep(). Di sini satu langkah update dijadwalkan
        # dengan root.after(), jadi tetap berjalan di thread utama Tkinter.
        self._realtime_step()

    def _realtime_step(self):
        if not self.realtime_active.get():
            return

        # Generate new data point
        # PERBAIKAN: memakai penghitung sendiri, bukan len(self.realtime_data)
        timestamp = self.realtime_counter
        self.realtime_counter += 1
        value1 = 50 + 20 * np.sin(timestamp * 0.1) + np.random.normal(0, 5)
        value2 = 30 + 15 * np.cos(timestamp * 0.15) + np.random.normal(0, 3)
        value3 = 40 + 10 * np.sin(timestamp * 0.08) + np.random.normal(0, 4)

        self.realtime_data.append({
            'timestamp': timestamp,
            'sensor1': value1,
            'sensor2': value2,
            'sensor3': value3
        })

        # Keep only last max_points
        if len(self.realtime_data) > self.max_points:
            self.realtime_data.pop(0)

        # Update plot
        self.update_realtime_plot()

        # Jadwalkan langkah berikutnya sesuai kecepatan update
        self.realtime_job = self.root.after(self.update_speed.get(), self._realtime_step)

    def update_realtime_plot(self):
        if not self.realtime_data:
            return

        # PERBAIKAN: grafik real-time selalu di mode single plot
        self._pastikan_single_plot()

        # Convert to arrays for plotting
        timestamps = [d['timestamp'] for d in self.realtime_data]
        sensor1 = [d['sensor1'] for d in self.realtime_data]
        sensor2 = [d['sensor2'] for d in self.realtime_data]
        sensor3 = [d['sensor3'] for d in self.realtime_data]

        # Clear and plot
        if hasattr(self, 'ax'):
            self.ax.clear()
            self.ax.plot(timestamps, sensor1, 'b-', label='Sensor 1', linewidth=2)
            self.ax.plot(timestamps, sensor2, 'r-', label='Sensor 2', linewidth=2)
            self.ax.plot(timestamps, sensor3, 'g-', label='Sensor 3', linewidth=2)

            self.ax.set_title('Real-time Sensor Data')
            self.ax.set_xlabel('Time')
            self.ax.set_ylabel('Value')
            self.ax.legend()
            self._atur_grid(self.ax)  # PERBAIKAN: ikut Show Grid

            # Set axis limits for smooth scrolling effect
            # PERBAIKAN: timestamps[0], bukan timestamps[-self.max_points]
            # (yang IndexError selama data belum mencapai max_points)
            if len(timestamps) > 10:
                self.ax.set_xlim(timestamps[0], timestamps[-1])

            self.canvas.draw()

    # ------------------------------------------------------------
    # SECTION 12: Export dan save (praktikum 4.1 dan 4.2)
    # ------------------------------------------------------------
    def setup_export_controls(self):
        # Separator
        export_separator = tk.Frame(self.control_frame, height=2, bg="darkblue")
        export_separator.pack(fill=tk.X, pady=20)

        # Export section label
        export_label = tk.Label(
            self.control_frame,
            text="EXPORT & SAVE",
            font=("Arial", 14, "bold"),
            bg="lightblue"
        )
        export_label.pack(pady=10)

        # Save plot button
        save_btn = tk.Button(
            self.control_frame,
            text="Save Plot",
            font=("Arial", 11, "bold"),
            command=self.save_plot,
            bg="purple",
            fg="white",
            width=20
        )
        save_btn.pack(pady=5)

        # Export format
        format_label = tk.Label(
            self.control_frame,
            text="Format:",
            font=("Arial", 10),
            bg="lightblue"
        )
        format_label.pack(pady=(10, 2))

        self.export_format = tk.StringVar(value="png")
        format_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.export_format,
            values=["png", "jpg", "pdf", "svg", "eps"],
            state="readonly",
            width=18
        )
        format_combo.pack(pady=5)

        # DPI setting
        dpi_label = tk.Label(
            self.control_frame,
            text="Resolusi (DPI):",
            font=("Arial", 10),
            bg="lightblue"
        )
        dpi_label.pack(pady=(10, 2))

        self.dpi_setting = tk.IntVar(value=300)
        dpi_scale = tk.Scale(
            self.control_frame,
            from_=100,
            to=600,
            resolution=50,
            orient=tk.HORIZONTAL,
            variable=self.dpi_setting,
            length=180,
            bg="lightblue"
        )
        dpi_scale.pack(pady=5)

        # Export data button (praktikum 4.2)
        export_data_btn = tk.Button(
            self.control_frame,
            text="Export Data CSV",
            font=("Arial", 11),
            command=self.export_data_csv,
            bg="brown",
            fg="white",
            width=20
        )
        export_data_btn.pack(pady=5)

    def save_plot(self):
        format_ext = self.export_format.get()
        dpi = self.dpi_setting.get()

        # File dialog untuk save
        file_path = filedialog.asksaveasfilename(
            title="Simpan Plot",
            defaultextension=f".{format_ext}",
            filetypes=[
                (f"{format_ext.upper()} files", f"*.{format_ext}"),
                ("All files", "*.*")
            ]
        )

        if file_path:
            try:
                # Simpan dengan DPI yang dipilih
                self.fig.savefig(
                    file_path,
                    dpi=dpi,
                    bbox_inches='tight',
                    # PERBAIKAN: ikut warna latar figure (tema gelap tetap terbaca)
                    facecolor=self.fig.get_facecolor(),
                    edgecolor='none'
                )
                messagebox.showinfo(
                    "Berhasil",
                    f"Plot berhasil disimpan ke:\n{file_path}\nResolusi: {dpi} DPI"
                )
            except Exception as e:
                messagebox.showerror("Error", f"Gagal menyimpan plot:\n{str(e)}")

    def export_data_csv(self):
        if self.current_data is None:
            messagebox.showwarning("Peringatan", "Tidak ada data untuk diekspor!")
            return

        file_path = filedialog.asksaveasfilename(
            title="Export Data ke CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )

        if file_path:
            try:
                self.current_data.to_csv(file_path, index=False)
                messagebox.showinfo(
                    "Berhasil",
                    f"Data berhasil diekspor ke:\n{file_path}"
                )
            except Exception as e:
                messagebox.showerror("Error", f"Gagal mengekspor data:\n{str(e)}")

    # ------------------------------------------------------------
    # SECTION 13: Klik untuk annotation (praktikum 4.3)
    # ------------------------------------------------------------
    def setup_interactive_features(self):
        # Enable interactive mode
        self.annotations = []
        self.interactive_mode = tk.BooleanVar(value=False)

        # Interactive checkbox
        interactive_check = tk.Checkbutton(
            self.control_frame,
            text="Mode Interaktif (Click to Annotate)",
            variable=self.interactive_mode,
            command=self.toggle_interactive,
            font=("Arial", 10),
            bg="lightblue",
            wraplength=200
        )
        interactive_check.pack(pady=10)

        # Clear annotations button
        clear_btn = tk.Button(
            self.control_frame,
            text="Clear Annotations",
            font=("Arial", 10),
            command=self.clear_annotations,
            bg="gray",
            fg="white",
            width=20
        )
        clear_btn.pack(pady=5)

    def toggle_interactive(self):
        if self.interactive_mode.get():
            # Connect click event
            self.click_cid = self.canvas.mpl_connect('button_press_event', self.on_plot_click)
        else:
            # Disconnect click event
            if hasattr(self, 'click_cid'):
                self.canvas.mpl_disconnect(self.click_cid)

    def on_plot_click(self, event):
        if not self.interactive_mode.get() or event.inaxes != self.ax:
            return

        # Get click coordinates
        x, y = event.xdata, event.ydata
        if x is None or y is None:
            return

        # Create annotation
        annotation_text = f'({x:.2f}, {y:.2f})'
        annotation = self.ax.annotate(
            annotation_text,
            xy=(x, y),
            xytext=(10, 10),
            textcoords='offset points',
            bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7),
            arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0')
        )

        # Store annotation for later removal
        self.annotations.append(annotation)

        # Redraw canvas
        self.canvas.draw()

    def clear_annotations(self):
        # Hapus semua annotation teks yang masih menempel pada self.ax
        if hasattr(self, "ax") and hasattr(self.ax, "texts"):
            for ann in list(self.ax.texts):
                try:
                    ann.remove()
                except NotImplementedError:
                    ann.set_visible(False)
                except ValueError:
                    pass

        # Bersihkan juga referensi pada self.annotations
        for annotation in self.annotations:
            try:
                annotation.remove()
            except NotImplementedError:
                annotation.set_visible(False)
            except ValueError:
                pass

        self.annotations = []
        if hasattr(self, "canvas"):
            self.canvas.draw()

    # ------------------------------------------------------------
    # SECTION 14: Tema dan style (praktikum 4.4)
    # ------------------------------------------------------------
    def setup_theme_controls(self):
        # Theme section
        theme_label = tk.Label(
            self.control_frame,
            text="TEMA & STYLE",
            font=("Arial", 14, "bold"),
            bg="lightblue"
        )
        theme_label.pack(pady=(20, 10))

        # Plot style
        style_label = tk.Label(
            self.control_frame,
            text="Plot Style:",
            font=("Arial", 10),
            bg="lightblue"
        )
        style_label.pack(pady=(5, 2))

        self.plot_style = tk.StringVar(value="default")
        style_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.plot_style,
            values=["default", "ggplot", "seaborn", "classic", "dark_background"],
            state="readonly",
            width=18
        )
        style_combo.pack(pady=5)
        # PERBAIKAN: handler diberi nama baru (lihat catatan nomor 8)
        style_combo.bind("<<ComboboxSelected>>", self.on_plot_style_change)

        # Color scheme
        color_scheme_label = tk.Label(
            self.control_frame,
            text="Color Scheme:",
            font=("Arial", 10),
            bg="lightblue"
        )
        color_scheme_label.pack(pady=(10, 2))

        self.color_scheme = tk.StringVar(value="default")
        color_combo = ttk.Combobox(
            self.control_frame,
            textvariable=self.color_scheme,
            values=["default", "viridis", "plasma", "inferno", "cool", "warm"],
            state="readonly",
            width=18
        )
        color_combo.pack(pady=5)
        color_combo.bind("<<ComboboxSelected>>", self.on_color_scheme_change)

        # Grid style
        self.show_grid = tk.BooleanVar(value=True)
        grid_check = tk.Checkbutton(
            self.control_frame,
            text="Show Grid",
            variable=self.show_grid,
            command=self.update_grid,
            font=("Arial", 10),
            bg="lightblue"
        )
        grid_check.pack(pady=(5, 20))

    def on_plot_style_change(self, event=None):
        # PERBAIKAN: di modul bernama on_style_change (bentrok dengan 7.2)
        style = self.plot_style.get()
        # PERBAIKAN: "seaborn" sudah diganti nama di matplotlib baru
        nama_style = {"seaborn": "seaborn-v0_8"}.get(style, style)
        try:
            plt.style.use("default")  # PERBAIKAN: reset dulu agar tidak menumpuk
            plt.style.use(nama_style)
        except Exception:
            messagebox.showerror("Error", f"Style '{style}' tidak tersedia")
            self.plot_style.set("default")
            plt.style.use("default")

        # PERBAIKAN: style hanya berlaku pada axes yang baru dibuat,
        # jadi figure dikosongkan dan axes dibuat ulang
        self.fig.clear()
        self.fig.set_facecolor(plt.rcParams["figure.facecolor"])
        self.ax = self.fig.add_subplot(111)

        # Replot to apply new style
        if hasattr(self, 'current_data') and self.current_data is not None:
            self.plot_data()  # PERBAIKAN: plot_data() juga menangani mode subplot
        else:
            self.update_plot()

    def on_color_scheme_change(self, event=None):
        # This will be applied in next plot update
        if hasattr(self, 'current_data') and self.current_data is not None:
            self.plot_data()  # PERBAIKAN: plot_data() juga menangani mode subplot
        else:
            self.update_plot()

    def _atur_grid(self, ax):
        # PERBAIKAN: grid(False, alpha=0.3) justru menyalakan grid, jadi
        # alpha hanya dikirim saat grid dinyalakan
        if self.show_grid.get():
            ax.grid(True, alpha=0.3)
        else:
            ax.grid(False)

    def update_grid(self):
        # PERBAIKAN: berlaku untuk semua axes, termasuk mode subplot
        for ax in self.fig.axes:
            self._atur_grid(ax)
        self.canvas.draw()

    # Update plot methods to use color scheme
    def get_colors(self, n_colors):
        scheme = self.color_scheme.get()
        if scheme == "default":
            return ['blue', 'red', 'green', 'orange', 'purple', 'brown'][:n_colors]
        else:
            try:
                # PERBAIKAN: plt.cm.get_cmap() sudah dihapus dari matplotlib,
                # dan "warm" bukan nama colormap (dipetakan ke "autumn")
                nama_cmap = {"warm": "autumn"}.get(scheme, scheme)
                cmap = matplotlib.colormaps[nama_cmap]
                return [cmap(i / max(1, n_colors - 1)) for i in range(n_colors)]
            except Exception:
                return ['blue', 'red', 'green', 'orange', 'purple', 'brown'][:n_colors]

    # ------------------------------------------------------------
    # SECTION 15: Status bar dan info performa (praktikum 4.5)
    # ------------------------------------------------------------
    def setup_status_bar(self):
        # Status bar at bottom
        self.status_bar = tk.Frame(self.root, bg="gray", height=30)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.pack_propagate(False)

        # Status label
        self.status_label = tk.Label(
            self.status_bar,
            text="Ready",
            bg="gray",
            fg="white",
            font=("Arial", 10)
        )
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)

        # Performance info
        self.perf_label = tk.Label(
            self.status_bar,
            text="",
            bg="gray",
            fg="white",
            font=("Arial", 10)
        )
        self.perf_label.pack(side=tk.RIGHT, padx=10, pady=5)

    def update_status(self, message):
        self.status_label.config(text=message)
        self.root.update_idletasks()

    def update_performance_info(self, start_time):
        end_time = time.time()
        duration = (end_time - start_time) * 1000  # Convert to ms
        self.perf_label.config(text=f"Render time: {duration:.1f}ms")

    # ------------------------------------------------------------
    # SECTION 16: Menu bar dan keyboard shortcuts (praktikum 5.1)
    # ------------------------------------------------------------
    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Load Data CSV", command=self.load_data, accelerator="Ctrl+O")
        file_menu.add_command(label="Generate Sample", command=self.generate_sample_data, accelerator="Ctrl+G")
        file_menu.add_separator()
        file_menu.add_command(label="Save Plot", command=self.save_plot, accelerator="Ctrl+S")
        file_menu.add_command(label="Export Data", command=self.export_data_csv, accelerator="Ctrl+E")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing, accelerator="Ctrl+Q")

        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_checkbutton(label="Show Grid", variable=self.show_grid, command=self.update_grid)
        view_menu.add_checkbutton(label="Interactive Mode", variable=self.interactive_mode, command=self.toggle_interactive)
        view_menu.add_checkbutton(label="Multiple Subplot", variable=self.use_subplot, command=self.toggle_subplot)
        view_menu.add_separator()
        view_menu.add_command(label="Clear Annotations", command=self.clear_annotations)
        view_menu.add_command(label="Reset View", command=self.reset_view)

        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        # PERBAIKAN: command memakai toggle_realtime_menu (lihat catatan nomor 15)
        tools_menu.add_checkbutton(label="Real-time Mode", variable=self.realtime_active, command=self.toggle_realtime_menu)
        tools_menu.add_separator()
        tools_menu.add_command(label="Statistics", command=self.show_statistics)
        tools_menu.add_command(label="Data Info", command=self.show_data_info)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Keyboard Shortcuts", command=self.show_shortcuts)
        help_menu.add_command(label="About", command=self.show_about)

    def toggle_realtime_menu(self):
        # PERBAIKAN: checkbutton menu sudah membalik nilai realtime_active
        # sebelum fungsi ini dipanggil. Kembalikan dulu nilainya, lalu
        # jalankan toggle_realtime() seperti tombol Start/Stop di panel.
        self.realtime_active.set(not self.realtime_active.get())
        self.toggle_realtime()

    def setup_keyboard_shortcuts(self):
        # Bind keyboard shortcuts
        self.root.bind('<Control-o>', lambda e: self.load_data())
        self.root.bind('<Control-g>', lambda e: self.generate_sample_data())
        self.root.bind('<Control-s>', lambda e: self.save_plot())
        self.root.bind('<Control-e>', lambda e: self.export_data_csv())
        self.root.bind('<Control-q>', lambda e: self.on_closing())
        self.root.bind('<F5>', lambda e: self.refresh_plot())
        self.root.bind('<Escape>', lambda e: self.clear_annotations())

        # PERBAIKAN: versi huruf besar, supaya shortcut tetap jalan
        # saat Caps Lock menyala
        self.root.bind('<Control-O>', lambda e: self.load_data())
        self.root.bind('<Control-G>', lambda e: self.generate_sample_data())
        self.root.bind('<Control-S>', lambda e: self.save_plot())
        self.root.bind('<Control-E>', lambda e: self.export_data_csv())
        self.root.bind('<Control-Q>', lambda e: self.on_closing())

    def reset_view(self):
        # PERBAIKAN: berlaku untuk semua axes, termasuk mode subplot
        for ax in self.fig.axes:
            ax.relim()
            ax.autoscale()
        self.canvas.draw()

    def refresh_plot(self):
        if hasattr(self, 'current_data') and self.current_data is not None:
            self.plot_data()  # PERBAIKAN: plot_data() juga menangani mode subplot
        else:
            self.update_plot()

    def show_statistics(self):
        if self.current_data is None:
            messagebox.showwarning("Peringatan", "Tidak ada data untuk ditampilkan statistiknya!")
            return

        numeric_columns = self.current_data.select_dtypes(include=[np.number]).columns
        if len(numeric_columns) == 0:
            messagebox.showinfo("Info", "Tidak ada kolom numerik dalam data!")
            return

        # Create statistics window
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Statistik Data")
        stats_window.geometry("600x400")
        stats_window.configure(bg="white")

        # Text widget with scrollbar
        text_frame = tk.Frame(stats_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        stats_text = tk.Text(text_frame, wrap=tk.WORD, font=("Courier", 10))
        scrollbar = tk.Scrollbar(text_frame)

        stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        stats_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=stats_text.yview)

        # Generate statistics
        stats_info = "STATISTIK DATA\n" + "="*50 + "\n\n"
        stats_info += f"Jumlah baris: {len(self.current_data)}\n"
        stats_info += f"Jumlah kolom: {len(self.current_data.columns)}\n\n"

        for col in numeric_columns:
            stats_info += f"KOLOM: {col}\n" + "-"*30 + "\n"
            data_col = self.current_data[col].dropna()
            stats_info += f"Count: {len(data_col)}\n"
            stats_info += f"Mean: {data_col.mean():.4f}\n"
            stats_info += f"Std: {data_col.std():.4f}\n"
            stats_info += f"Min: {data_col.min():.4f}\n"
            stats_info += f"25%: {data_col.quantile(0.25):.4f}\n"
            stats_info += f"50%: {data_col.median():.4f}\n"
            stats_info += f"75%: {data_col.quantile(0.75):.4f}\n"
            stats_info += f"Max: {data_col.max():.4f}\n\n"

        stats_text.insert(tk.END, stats_info)
        stats_text.config(state=tk.DISABLED)

    def show_data_info(self):
        if self.current_data is None:
            messagebox.showwarning("Peringatan", "Tidak ada data yang dimuat!")
            return

        rows, cols = self.current_data.shape
        numeric_cols = len(self.current_data.select_dtypes(include=[np.number]).columns)
        # PERBAIKAN: 'string' ikut dihitung (teks di pandas 3 bertipe 'str')
        text_cols = len(self.current_data.select_dtypes(include=['object', 'string']).columns)

        info = f"""INFORMASI DATA:

Dimensi: {rows} baris × {cols} kolom
Kolom numerik: {numeric_cols}
Kolom teks: {text_cols}

KOLOM YANG TERSEDIA:
{', '.join(self.current_data.columns.tolist())}

SAMPLE DATA (5 baris pertama):
{self.current_data.head().to_string()}"""

        messagebox.showinfo("Informasi Data", info)

    def show_shortcuts(self):
        shortcuts = """KEYBOARD SHORTCUTS:

Ctrl+O - Load Data CSV
Ctrl+G - Generate Sample Data
Ctrl+S - Save Plot
Ctrl+E - Export Data CSV
Ctrl+Q - Exit Application
F5 - Refresh Plot
Esc - Clear Annotations

MOUSE INTERACTION:
- Click pada plot (saat Interactive Mode aktif) untuk menambah annotation
- Gunakan toolbar untuk zoom, pan, dan navigasi plot"""

        messagebox.showinfo("Keyboard Shortcuts", shortcuts)

    def show_about(self):
        about_text = """DATA VISUALIZER v1.0

Aplikasi visualisasi data interaktif yang dibuat dengan:
- Python 3.x
- Tkinter (GUI Framework)
- Matplotlib (Plotting Library)
- NumPy & Pandas (Data Processing)

Fitur Utama:
✓ Visualisasi fungsi matematika real-time
✓ Import dan visualisasi data CSV
✓ Multiple plot types (line, scatter, bar, histogram, box)
✓ Real-time data simulation
✓ Interactive annotations
✓ Export plot dalam berbagai format
✓ Multiple themes dan color schemes

Developed for educational purposes."""

        messagebox.showinfo("About Data Visualizer", about_text)

    def on_closing(self):
        # PERBAIKAN: simulasi real-time baru dihentikan setelah pengguna
        # menekan OK (lihat catatan nomor 17)
        if messagebox.askokcancel("Exit", "Apakah Anda yakin ingin keluar?"):
            if self.realtime_active.get():
                self.realtime_active.set(False)
                if self.realtime_job:
                    self.root.after_cancel(self.realtime_job)
                    self.realtime_job = None
            self.root.destroy()

    # ------------------------------------------------------------
    # SECTION 17: Error handling (praktikum 5.2)
    # ------------------------------------------------------------
    def safe_execute(self, func, error_message="An error occurred"):
        """Wrapper untuk menjalankan fungsi dengan error handling yang baik"""
        try:
            return func()
        except Exception as e:
            error_details = f"{error_message}\n\nTechnical details:\n{str(e)}"
            messagebox.showerror("Error", error_details)
            self.update_status(f"Error: {error_message}")
            return None

    def validate_data_requirements(self, min_numeric_cols=1):
        """Validasi apakah data memenuhi requirements minimum"""
        if self.current_data is None:
            messagebox.showwarning("Data Required", "Please load or generate data first!")
            return False

        numeric_columns = self.current_data.select_dtypes(include=[np.number]).columns
        if len(numeric_columns) < min_numeric_cols:
            messagebox.showwarning(
                "Insufficient Data",
                f"At least {min_numeric_cols} numeric column(s) required!"
            )
            return False

        return True


# ------------------------------------------------------------
# SECTION 18: Membuat dan menjalankan aplikasi
# ------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = DataVisualizer(root)
    root.mainloop()
