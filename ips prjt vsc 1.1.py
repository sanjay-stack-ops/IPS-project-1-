
import customtkinter as ctk
import psutil
import sqlite3
import subprocess
import json
import socket
import threading

from pathlib import Path
from datetime import datetime

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# =====================================================
# CONFIGURATION
# =====================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(exist_ok=True)

DB_PATH = DB_DIR / "wifi_history.db"

OOKLA_PATHS = [
    BASE_DIR / "tools" / "ookla" / "speedtest.exe",
    BASE_DIR / "tools" / "speedtest.exe",
    BASE_DIR / "speedtest.exe"
]


def find_ookla():
    for path in OOKLA_PATHS:
        if path.exists() and path.is_file():
            return path
    return None


# =====================================================
# MAIN APPLICATION
# =====================================================

class WiFiAnalyzer(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Campus Wi-Fi Analyzer")
        self.geometry("1250x800")
        self.minsize(1000, 650)
        self.configure(fg_color="#0B1120")

        self.test_running = False
        self.current_page = "Dashboard"
        self.last_result = None

        self.init_database()
        self.create_layout()
        self.show_dashboard()

    # =================================================
    # DATABASE
    # =================================================

    def init_database(self):

        with sqlite3.connect(DB_PATH) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS speed_tests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    download REAL,
                    upload REAL,
                    ping REAL,
                    jitter REAL,
                    packet_loss REAL,
                    server TEXT,
                    location TEXT,
                    test_time TEXT
                )
            """)

    def save_history(self, result):

        with sqlite3.connect(DB_PATH) as db:
            db.execute("""
                INSERT INTO speed_tests (
                    download, upload, ping, jitter,
                    packet_loss, server, location, test_time
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                result["download"],
                result["upload"],
                result["ping"],
                result["jitter"],
                result["loss"],
                result["server"],
                result["location"],
                datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            ))

    def get_history(self, limit=100):

        with sqlite3.connect(DB_PATH) as db:
            return db.execute("""
                SELECT download, upload, ping, jitter,
                       packet_loss, server, location, test_time
                FROM speed_tests
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

    # =================================================
    # MAIN LAYOUT
    # =================================================

    def create_layout(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            corner_radius=0,
            fg_color="#111B2E"
        )

        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="◉ NETSCOPE",
            font=("Arial", 25, "bold"),
            text_color="#38BDF8"
        ).pack(anchor="w", padx=22, pady=(35, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="CAMPUS NETWORK ANALYZER",
            font=("Arial", 10),
            text_color="#64748B"
        ).pack(anchor="w", padx=22, pady=(0, 35))

        self.nav_buttons = {}

        pages = [
            ("Dashboard", "▦"),
            ("Speed Test", "◉"),
            ("Network Status", "⌁"),
            ("Test History", "▤"),
            ("Settings", "⚙")
        ]

        for page, symbol in pages:

            button = ctk.CTkButton(
                self.sidebar,
                text=f"   {symbol}   {page}",
                height=48,
                corner_radius=9,
                fg_color="transparent",
                hover_color="#243B55",
                text_color="#CBD5E1",
                font=("Arial", 14),
                anchor="w",
                command=lambda p=page: self.navigate(p)
            )

            button.pack(fill="x", padx=14, pady=5)
            self.nav_buttons[page] = button

        ctk.CTkLabel(
            self.sidebar,
            text="VERSION 2.1\nPYTHON DESKTOP EDITION",
            font=("Arial", 10),
            text_color="#64748B"
        ).pack(side="bottom", anchor="w", padx=22, pady=25)

        self.content = ctk.CTkFrame(
            self,
            fg_color="#0B1120",
            corner_radius=0
        )

        self.content.grid(
            row=0, column=1,
            sticky="nsew",
            padx=28, pady=25
        )

        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)

        self.header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        self.header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        self.header.grid_columnconfigure(0, weight=1)

        self.page_title = ctk.CTkLabel(
            self.header,
            text="Dashboard",
            font=("Arial", 30, "bold"),
            text_color="#F8FAFC"
        )

        self.page_title.grid(row=0, column=0, sticky="w")

        self.date_label = ctk.CTkLabel(
            self.header,
            text=datetime.now().strftime("%d %B %Y"),
            text_color="#94A3B8"
        )

        self.date_label.grid(row=0, column=1, sticky="e")

        self.page = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent"
        )

        self.page.grid(row=1, column=0, sticky="nsew")
        self.page.grid_columnconfigure((0, 1), weight=1)

    # =================================================
    # NAVIGATION
    # =================================================

    def navigate(self, page):

        if self.test_running:
            return

        self.current_page = page
        self.page_title.configure(text=page)

        for name, button in self.nav_buttons.items():

            button.configure(
                fg_color="#1E3A5F" if name == page else "transparent",
                text_color="#38BDF8" if name == page else "#CBD5E1"
            )

        if page == "Dashboard":
            self.show_dashboard()

        elif page == "Speed Test":
            self.show_speed_page()

        elif page == "Network Status":
            self.show_network_page()

        elif page == "Test History":
            self.show_history_page()

        elif page == "Settings":
            self.show_settings_page()

    def clear_page(self):

        for widget in self.page.winfo_children():
            widget.destroy()

    # =================================================
    # UI COMPONENTS
    # =================================================

    def create_card(self, parent, title, value, unit, color):

        card = ctk.CTkFrame(
            parent,
            fg_color="#162238",
            corner_radius=15
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 13, "bold"),
            text_color=color
        ).pack(anchor="w", padx=20, pady=(18, 8))

        value_label = ctk.CTkLabel(
            card,
            text=f"{value} {unit}",
            font=("Arial", 29, "bold"),
            text_color="#F8FAFC"
        )

        value_label.pack(anchor="w", padx=20, pady=(0, 18))

        card.value_label = value_label
        return card

    def add_status(self, text, color="#94A3B8"):

        self.status_label = ctk.CTkLabel(
            self.page,
            text=text,
            font=("Arial", 12),
            text_color=color,
            wraplength=850
        )

        self.status_label.grid(
            row=20, column=0, columnspan=2,
            pady=12
        )

    def create_test_button(self, row):

        self.test_button = ctk.CTkButton(
            self.page,
            text="▶  START SPEED TEST",
            height=52,
            corner_radius=10,
            font=("Arial", 15, "bold"),
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self.start_test
        )

        self.test_button.grid(
            row=row, column=0, columnspan=2,
            sticky="ew", pady=(22, 12)
        )

        self.progress = ctk.CTkProgressBar(
            self.page,
            height=8,
            progress_color="#38BDF8"
        )

        self.progress.grid(
            row=row + 1, column=0, columnspan=2,
            sticky="ew", pady=8
        )

        self.progress.set(0)

        self.add_status("Ready to test your connection.")

        self.server_label = ctk.CTkLabel(
            self.page,
            text="Test server: Not selected",
            font=("Arial", 12),
            text_color="#64748B"
        )

        self.server_label.grid(
            row=row + 2, column=0, columnspan=2,
            pady=5
        )

        if self.test_running:
            self.test_button.configure(state="disabled")
            self.status_label.configure(
                text="A speed test is currently running...",
                text_color="#38BDF8"
            )
            self.progress.start()

    # =================================================
    # DASHBOARD
    # =================================================

    def show_dashboard(self):

        self.clear_page()

        ctk.CTkLabel(
            self.page,
            text="Welcome to NetScope",
            font=("Arial", 23, "bold")
        ).grid(
            row=0, column=0, columnspan=2,
            sticky="w", pady=(10, 5)
        )

        ctk.CTkLabel(
            self.page,
            text="Monitor your campus internet connection.",
            font=("Arial", 13),
            text_color="#94A3B8"
        ).grid(
            row=1, column=0, columnspan=2,
            sticky="w", pady=(0, 20)
        )

        self.download_card = self.create_card(
            self.page, "↓ DOWNLOAD SPEED", "--", "Mbps", "#38BDF8"
        )

        self.upload_card = self.create_card(
            self.page, "↑ UPLOAD SPEED", "--", "Mbps", "#A78BFA"
        )

        self.ping_card = self.create_card(
            self.page, "◷ PING", "--", "ms", "#FBBF24"
        )

        self.jitter_card = self.create_card(
            self.page, "≈ JITTER", "--", "ms", "#34D399"
        )

        cards = [
            (self.download_card, 2, 0),
            (self.upload_card, 2, 1),
            (self.ping_card, 3, 0),
            (self.jitter_card, 3, 1)
        ]

        for card, row, col in cards:
            card.grid(row=row, column=col, sticky="ew", padx=8, pady=8)

        self.create_test_button(4)
        self.display_last_result()

    def display_last_result(self):

        result = self.last_result

        if not result:
            records = self.get_history(1)

            if not records:
                return

            r = records[0]

            result = {
                "download": r[0],
                "upload": r[1],
                "ping": r[2],
                "jitter": r[3],
                "loss": r[4],
                "server": r[5],
                "location": r[6]
            }

        self.download_card.value_label.configure(
            text=f"{result['download']:.2f} Mbps"
        )

        self.upload_card.value_label.configure(
            text=f"{result['upload']:.2f} Mbps"
        )

        self.ping_card.value_label.configure(
            text=f"{result['ping']:.2f} ms" if result["ping"] is not None else "N/A"
        )

        self.jitter_card.value_label.configure(
            text=f"{result['jitter']:.2f} ms" if result["jitter"] is not None else "N/A"
        )

    # =================================================
    # SPEED TEST PAGE
    # =================================================

    def show_speed_page(self):

        self.clear_page()

        ctk.CTkLabel(
            self.page,
            text="Internet Speed Test",
            font=("Arial", 23, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=15)

        ctk.CTkLabel(
            self.page,
            text="Powered by official Ookla Speedtest CLI",
            text_color="#94A3B8"
        ).grid(row=1, column=0, columnspan=2, pady=5)

        self.speed_download = self.create_card(
            self.page, "DOWNLOAD", "--", "Mbps", "#38BDF8"
        )

        self.speed_upload = self.create_card(
            self.page, "UPLOAD", "--", "Mbps", "#A78BFA"
        )

        self.speed_ping = self.create_card(
            self.page, "PING", "--", "ms", "#FBBF24"
        )

        self.speed_jitter = self.create_card(
            self.page, "JITTER", "--", "ms", "#34D399"
        )

        cards = [
            (self.speed_download, 2, 0),
            (self.speed_upload, 2, 1),
            (self.speed_ping, 3, 0),
            (self.speed_jitter, 3, 1)
        ]

        for card, row, col in cards:
            card.grid(row=row, column=col, sticky="ew", padx=8, pady=10)

        self.create_test_button(4)

        if self.last_result:
            self.display_speed_result(self.last_result)

    def display_speed_result(self, result):

        self.speed_download.value_label.configure(
            text=f"{result['download']:.2f} Mbps"
        )

        self.speed_upload.value_label.configure(
            text=f"{result['upload']:.2f} Mbps"
        )

        self.speed_ping.value_label.configure(
            text=f"{result['ping']:.2f} ms" if result["ping"] is not None else "N/A"
        )

        self.speed_jitter.value_label.configure(
            text=f"{result['jitter']:.2f} ms" if result["jitter"] is not None else "N/A"
        )

    # =================================================
    # SPEED TEST ENGINE - HIDDEN CMD
    # =================================================

    def start_test(self):

        if self.test_running:
            return

        ookla = find_ookla()

        if not ookla:
            self.status_label.configure(
                text="Ookla not found. Check tools/ookla/speedtest.exe",
                text_color="#F87171"
            )
            return

        self.test_running = True

        self.test_button.configure(state="disabled")

        self.status_label.configure(
            text="Testing internet connection. Please wait...",
            text_color="#38BDF8"
        )

        self.progress.start()

        threading.Thread(
            target=self.run_speed_test,
            daemon=True
        ).start()

    def run_speed_test(self):

        try:

            ookla = find_ookla()

            process = subprocess.run(
                [
                    str(ookla),
                    "--format=json",
                    "--progress=no"
                ],
                capture_output=True,
                text=True,
                timeout=180,
                check=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            data = json.loads(process.stdout)

            download = data["download"]["bandwidth"] * 8 / 1_000_000
            upload = data["upload"]["bandwidth"] * 8 / 1_000_000

            ping = data.get("ping", {}).get("latency")
            jitter = data.get("ping", {}).get("jitter")

            server = data.get("server", {})

            result = {
                "download": download,
                "upload": upload,
                "ping": ping,
                "jitter": jitter,
                "loss": data.get("packetLoss"),
                "server": server.get("name", "Unknown"),
                "location": server.get("location", "Unknown")
            }

            self.after(0, lambda r=result: self.finish_test(r))

        except subprocess.TimeoutExpired:

            self.after(
                0,
                lambda: self.test_error("Test timed out. Check your connection.")
            )

        except subprocess.CalledProcessError as error:

            message = error.stderr.strip() if error.stderr else str(error)

            self.after(
                0,
                lambda m=message: self.test_error(m[:250])
            )

        except Exception as error:

            message = str(error)

            self.after(
                0,
                lambda m=message: self.test_error(m[:250])
            )

    def finish_test(self, result):

        self.test_running = False
        self.last_result = result

        try:
            self.save_history(result)
        except Exception as error:
            print("Database save error:", error)

        if self.current_page == "Dashboard":
            self.show_dashboard()

        elif self.current_page == "Speed Test":
            self.show_speed_page()

        self.status_label.configure(
            text="✓ Speed test completed successfully!",
            text_color="#34D399"
        )

        self.progress.stop()
        self.progress.set(1)

        self.test_button.configure(state="normal")

    def test_error(self, message):

        self.test_running = False

        if hasattr(self, "progress"):
            self.progress.stop()
            self.progress.set(0)

        if hasattr(self, "test_button"):
            self.test_button.configure(state="normal")

        if hasattr(self, "status_label"):
            self.status_label.configure(
                text="Test failed: " + message,
                text_color="#F87171"
            )

        print("Speed test error:", message)


    def show_network_page(self):

        self.clear_page()

        ctk.CTkLabel(
            self.page,
            text="Network Information",
            font=("Arial", 23, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=15)

        ctk.CTkButton(
            self.page,
            text="↻ REFRESH NETWORK",
            command=self.show_network_page
        ).grid(row=1, column=0, columnspan=2, pady=15)

        addresses = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        counters = psutil.net_io_counters(pernic=True)

        row = 2

        for name, interface in stats.items():

            if not interface.isup:
                continue

            ip = "Unavailable"

            for address in addresses.get(name, []):
                if address.family == socket.AF_INET:
                    ip = address.address

            traffic = counters.get(name)

            sent = traffic.bytes_sent / (1024 * 1024) if traffic else 0
            received = traffic.bytes_recv / (1024 * 1024) if traffic else 0

            card = ctk.CTkFrame(
                self.page,
                fg_color="#162238",
                corner_radius=12
            )

            card.grid(
                row=row, column=0, columnspan=2,
                sticky="ew", pady=8
            )

            info = (
                f"Interface: {name}\n"
                f"Status: Connected\n"
                f"IPv4: {ip}\n"
                f"Link speed: {interface.speed} Mbps\n"
                f"Data sent: {sent:.2f} MB\n"
                f"Data received: {received:.2f} MB"
            )

            ctk.CTkLabel(
                card,
                text=info,
                font=("Arial", 14),
                justify="left"
            ).pack(anchor="w", padx=20, pady=18)

            row += 1

        if row == 2:
            ctk.CTkLabel(
                self.page,
                text="No active network interfaces found."
            ).grid(row=2, column=0, columnspan=2)

    def show_history_page(self):

        self.clear_page()

        ctk.CTkLabel(
            self.page,
            text="Speed Test Analytics",
            font=("Arial", 25, "bold")
        ).grid(
            row=0, column=0, columnspan=2,
            sticky="w", pady=(10, 5)
        )

        ctk.CTkLabel(
            self.page,
            text="Download and upload performance over previous tests.",
            font=("Arial", 13),
            text_color="#94A3B8"
        ).grid(
            row=1, column=0, columnspan=2,
            sticky="w", pady=(0, 15)
        )

        records = self.get_history(30)

        if not records:

            ctk.CTkLabel(
                self.page,
                text="No test history yet. Run your first speed test!",
                font=("Arial", 16),
                text_color="#94A3B8"
            ).grid(row=2, column=0, columnspan=2, pady=60)

            return

        records = list(reversed(records))

        downloads = [r[0] for r in records]
        uploads = [r[1] for r in records]

        test_numbers = list(range(1, len(records) + 1))

        chart_frame = ctk.CTkFrame(
            self.page,
            fg_color="#162238",
            corner_radius=15
        )

        chart_frame.grid(
            row=2, column=0, columnspan=2,
            sticky="ew", pady=10
        )

        figure = Figure(
            figsize=(9, 4),
            dpi=100,
            facecolor="#162238"
        )

        ax = figure.add_subplot(111)
        ax.set_facecolor("#162238")

        ax.plot(
            test_numbers,
            downloads,
            color="#38BDF8",
            marker="o",
            linewidth=2.5,
            label="Download"
        )

        ax.plot(
            test_numbers,
            uploads,
            color="#A78BFA",
            marker="o",
            linewidth=2.5,
            label="Upload"
        )

        ax.set_title(
            "Internet Speed History",
            color="white",
            fontsize=15,
            pad=15
        )

        ax.set_xlabel("Test Number", color="#CBD5E1")
        ax.set_ylabel("Speed (Mbps)", color="#CBD5E1")

        ax.tick_params(colors="#CBD5E1")
        ax.grid(alpha=0.2, linestyle="--")

        for spine in ax.spines.values():
            spine.set_color("#334155")

        ax.legend(
            facecolor="#24334B",
            edgecolor="#334155",
            labelcolor="white"
        )

        figure.tight_layout()

        canvas = FigureCanvasTkAgg(
            figure,
            master=chart_frame
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        ctk.CTkLabel(
            self.page,
            text="PREVIOUS TEST RECORDS",
            font=("Arial", 15, "bold"),
            text_color="#94A3B8"
        ).grid(
            row=3, column=0, columnspan=2,
            sticky="w", pady=(20, 10)
        )

        row = 4

        for record in reversed(records):

            download, upload, ping, jitter, loss, server, location, time = record

            card = ctk.CTkFrame(
                self.page,
                fg_color="#162238",
                corner_radius=12
            )

            card.grid(
                row=row, column=0, columnspan=2,
                sticky="ew", pady=7
            )

            info = (
                f"DOWNLOAD: {download:.2f} Mbps     "
                f"UPLOAD: {upload:.2f} Mbps\n"
                f"PING: {ping if ping is not None else 'N/A'} ms     "
                f"JITTER: {jitter if jitter is not None else 'N/A'} ms\n"
                f"PACKET LOSS: {loss if loss is not None else 'N/A'}\n"
                f"SERVER: {server}, {location}\n"
                f"DATE: {time}"
            )

            ctk.CTkLabel(
                card,
                text=info,
                font=("Arial", 13),
                justify="left"
            ).pack(anchor="w", padx=20, pady=15)

            row += 1


    def show_settings_page(self):

        self.clear_page()

        ctk.CTkLabel(
            self.page,
            text="Application Settings",
            font=("Arial", 23, "bold")
        ).grid(row=0, column=0, columnspan=2, pady=20)

        settings = [
            ("Application", "Campus Wi-Fi Analyzer"),
            ("Version", "2.1"),
            ("Programming Language", "Python"),
            ("GUI Framework", "CustomTkinter"),
            ("Database", "SQLite"),
            ("Speed Engine", "Ookla Speedtest CLI"),
            ("Graph Engine", "Matplotlib"),
            ("Platform", "Windows")
        ]

        for index, (key, value) in enumerate(settings):

            card = ctk.CTkFrame(
                self.page,
                fg_color="#162238",
                corner_radius=10
            )

            card.grid(
                row=index + 1, column=0, columnspan=2,
                sticky="ew", pady=6
            )

            ctk.CTkLabel(
                card,
                text=f"{key}:  {value}",
                font=("Arial", 14)
            ).pack(anchor="w", padx=20, pady=15)

if __name__ == "__main__":

    app = WiFiAnalyzer()
    app.mainloop()

