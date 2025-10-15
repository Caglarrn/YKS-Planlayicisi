# main.py
import customtkinter as ctk
import datetime
from tkinter import messagebox
import matplotlib.pyplot as plt
import sys # <-- 1. DÜZELTME: BU SATIRI EKLEDİK

# Diğer dosyalarımızdan gerekli sınıfları ve fonksiyonları içeri aktarıyoruz
from utils import resource_path
from data_manager import DataManager
from views.planner_view import PlannerView
from views.topic_tracker_view import TopicTrackerView
from views.trials_view import TrialsView
from views.stats_view import StatsView

class YKSPlannerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("YKS Çalışma Planlayıcısı")
        try:
            # .ico dosyanızın adının "unnamed.ico" olduğundan emin olun
            self.iconbitmap(resource_path("unnamed.ico")) 
        except Exception as e:
            print(f"İkon dosyası yüklenemedi: {e}")
            
        self.geometry("1350x900")
        self.minsize(1200, 800)

        self.YKS_DATE = datetime.datetime(2026, 6, 21, 10, 15, 0)
        self.countdown_job_id = None
        
        # Veri yöneticisini başlatıyoruz. Tüm JSON işlemleri artık bu nesne üzerinden yapılacak.
        self.data_manager = DataManager(
            tasks_file="yks_tasks.json",
            topics_file="konu_takip.json",
            trials_file="denemeler.json",
            studied_file="studied_wrong_topics.json",
            config_file="config.json"
        )
        
        self._load_config_and_set_mode()
        self._load_data_files()
        
        self.current_date = datetime.date.today()
        self.current_view_name = None # Başlangıçta boş
        self.current_view_frame = None # Başlangıçta boş

        self.create_widgets()
        self.show_view("planner")

        self.update_countdown()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def _load_config_and_set_mode(self):
        config = self.data_manager.load_config()
        self.color_mode = config.get("color_mode", "light")
        self._apply_theme()

    def _load_data_files(self):
        self.tasks = self.data_manager.load_data("tasks")
        self.topic_status_data = self.data_manager.load_data("topics", is_dict=True)
        self.trials = self.data_manager.load_data("trials")
        self.studied_wrong_topics = self.data_manager.load_data("studied")
        
        # ID sayaçlarını başlat
        self.task_id_counter = self._get_latest_id(self.tasks, id_key="id")
        self.trial_id_counter = self._get_latest_id(self.trials, id_key="deneme_id")

    def _get_latest_id(self, data_list, id_key="id"):
        if not data_list: return 0
        return max(item.get(id_key, 0) for item in data_list)

    def _apply_theme(self):
        ctk.set_appearance_mode(self.color_mode)
        ctk.set_default_color_theme("blue")
        
        if self.color_mode == "dark":
            plt.style.use('dark_background')
        else:
            plt.style.use('seaborn-v0_8-whitegrid')

    def toggle_color_mode(self):
        self.color_mode = "dark" if self.theme_switch_var.get() == "on" else "light"
        self._apply_theme()
        self.data_manager.save_config({"color_mode": self.color_mode})
        
        # Aktif view'deki grafikleri yenile
        if hasattr(self, 'views'):
            if self.current_view_name == 'stats':
                self.views['stats'].create_stats_charts()
            elif self.current_view_name == 'trials':
                self.views['trials'].render_general_analysis_tab()
            
    def create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._setup_navigation_frame()

        # View'leri (sayfaları) oluştur ama gösterme
        self.views = {
            "planner": PlannerView(self, self),
            "topic_tracker": TopicTrackerView(self, self),
            "trials": TrialsView(self, self),
            "stats": StatsView(self, self)
        }

    def _setup_navigation_frame(self):
        self.navigation_frame = ctk.CTkFrame(self, corner_radius=0)
        self.navigation_frame.grid(row=0, column=0, sticky="ew")
        self.navigation_frame.grid_columnconfigure(4, weight=1)
        
        buttons = [
            ("🗓️ Planlayıcı", lambda: self.show_view("planner")),
            ("✅ Konu Takibi", lambda: self.show_view("topic_tracker")),
            ("📝 Denemelerim", lambda: self.show_view("trials")),
            ("📈 İstatistikler", lambda: self.show_view("stats"))
        ]
        for i, (text, command) in enumerate(buttons):
            button = ctk.CTkButton(self.navigation_frame, text=text, command=command)
            button.grid(row=0, column=i, padx=10, pady=10)
        
        self.countdown_label = ctk.CTkLabel(self.navigation_frame, text="YKS'ye Kalan Süre...", font=("Segoe UI", 15, "bold"))
        self.countdown_label.grid(row=0, column=4, padx=20, pady=10, sticky="e")

        self.theme_switch_var = ctk.StringVar(value="on" if self.color_mode == "dark" else "off")
        theme_switch = ctk.CTkSwitch(self.navigation_frame, text="Açık/Koyu Tema", variable=self.theme_switch_var, onvalue="on", offvalue="off", command=self.toggle_color_mode)
        theme_switch.grid(row=0, column=5, padx=20, pady=10, sticky="e")

    def show_view(self, view_name):
        # Eğer aktif view zaten gösterilmek istenen ise hiçbir şey yapma
        if self.current_view_name == view_name:
            return

        # Varsa bir önceki view'i gizle
        if self.current_view_frame:
            self.current_view_frame.grid_forget()

        self.current_view_name = view_name
        self.current_view_frame = self.views[view_name]
        self.current_view_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        
        # Her sayfa açıldığında içeriğinin güncel olmasını sağla
        if view_name == 'planner':
            self.current_view_frame.render_tasks()
            self.current_view_frame.render_overdue_tasks()
        elif view_name == 'topic_tracker':
            self.current_view_frame.render_topic_list()
        elif view_name == 'stats':
            self.current_view_frame.create_stats_charts()
            self.current_view_frame.generate_and_display_report()
        elif view_name == 'trials':
            self.current_view_frame.render_trials_list()
            self.current_view_frame.render_general_analysis_tab()
            if not hasattr(self.current_view_frame, 'initial_detail_cleared'):
                self.current_view_frame.clear_trial_details()
                self.current_view_frame.initial_detail_cleared = True
    
    def _center_toplevel(self, toplevel_window, width, height):
        toplevel_window.update_idletasks()
        main_x, main_y = self.winfo_x(), self.winfo_y()
        main_width, main_height = self.winfo_width(), self.winfo_height()
        x_pos = main_x + (main_width // 2) - (width // 2)
        y_pos = main_y + (main_height // 2) - (height // 2) - 50
        toplevel_window.geometry(f"{width}x{height}+{x_pos}+{y_pos}")

    def update_countdown(self):
        now = datetime.datetime.now()
        remaining = self.YKS_DATE - now
        if remaining.total_seconds() > 0:
            days = remaining.days
            hours, remainder = divmod(remaining.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            self.countdown_label.configure(text=f"YKS'ye Kalan Süre: {days} gün, {hours} sa, {minutes} dk, {seconds} sn")
        else:
            self.countdown_label.configure(text="Sınav Zamanı Geldi!")
        
        self.countdown_job_id = self.after(1000, self.update_countdown)
        
    def on_closing(self):
        try:
            self.data_manager.save_data("tasks", self.tasks)
            self.data_manager.save_data("topics", self.topic_status_data)
            self.data_manager.save_data("trials", self.trials)
            self.data_manager.save_data("studied", self.studied_wrong_topics)
        except Exception as e:
            messagebox.showwarning("Kaydetme Hatası", f"Veriler kaydedilirken bir sorun oluştu:\n{e}")
        finally:
            if self.countdown_job_id:
                self.after_cancel(self.countdown_job_id)
            self.destroy()
            # <-- 2. DÜZELTME: BU YENİ SATIR, PROGRAMIN TAMAMEN SONLANMASINI GARANTİLER
            sys.exit(0) 

if __name__ == "__main__":
    app = YKSPlannerApp()
    app.mainloop()
