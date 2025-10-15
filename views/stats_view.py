# views/stats_view.py
import customtkinter as ctk
import datetime
from datetime import timedelta
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Projenin ana klasöründeki sabitleri içeri aktarıyoruz
from constants import *

class StatsView(ctk.CTkFrame):
    def __init__(self, master, app_instance):
        super().__init__(master, fg_color="transparent")
        self.app = app_instance # Ana uygulama sınıfına erişim için
        
        # Bu view'e özel değişkenler
        self.day_names_tr = {0: "Pazartesi", 1: "Salı", 2: "Çarşamba", 3: "Perşembe", 4: "Cuma", 5: "Cumartesi", 6: "Pazar"}

        self.create_widgets()

    def create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.charts_frame = ctk.CTkScrollableFrame(self, label_text="📈 İlerleme Grafikleri")
        self.charts_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=(0,10))
        self.charts_frame.grid_columnconfigure(0, weight=1)
        
        self.report_frame = ctk.CTkFrame(self, corner_radius=10)
        self.report_frame.grid(row=1, column=0, sticky="ew", padx=0, pady=(0, 0))
        
        ctk.CTkLabel(self.report_frame, text="📊 Haftalık Özet Raporu", font=(APP_FONT[0], 16, "bold")).pack(pady=(10, 5))
        self.report_label = ctk.CTkLabel(self.report_frame, text="", font=APP_FONT, justify="left")
        self.report_label.pack(pady=(5, 10), padx=20)

    def create_stats_charts(self):
        # Grafik çerçevesini temizle
        for widget in self.charts_frame.winfo_children(): 
            widget.destroy()

        # Ana app'ten o anki haftanın görevlerini al
        week_tasks = self.app.views['planner'].get_tasks_for_current_week()
        completed_tasks = [task for task in week_tasks if task.get('completed')]

        if not completed_tasks:
            ctk.CTkLabel(self.charts_frame, text="Bu hafta için tamamlanmış bir görev yok.", font=(APP_FONT[0], 20)).pack(expand=True)
            return

        # Grafik 1: Günlere Göre Çalışma Süresi (Bar Chart)
        daily_duration = {i: 0 for i in range(7)}
        for task in completed_tasks:
            try:
                task_date = datetime.datetime.strptime(task['date'], DATE_FORMAT).date()
                day_index = task_date.weekday() 
                if task.get("duration") and task.get("duration").isdigit(): 
                    daily_duration[day_index] += int(task['duration'])
            except (ValueError, TypeError): 
                continue
        
        fig1, ax1 = plt.subplots(figsize=(8, 4), dpi=100)
        days_tr_list = list(self.day_names_tr.values())
        durations_hours = [daily_duration[i] / 60 for i in range(7)] # Dakikayı saate çevir
        
        ax1.bar(days_tr_list, durations_hours, color='#3a7ebf')
        ax1.set_title('Haftalık Günlere Göre Toplam Çalışma Süresi (Saat)')
        ax1.set_ylabel('Toplam Saat')
        ax1.tick_params(axis='x', rotation=45)
        fig1.tight_layout()
        
        canvas1 = FigureCanvasTkAgg(fig1, master=self.charts_frame)
        canvas1.draw()
        canvas1.get_tk_widget().pack(pady=10, fill="x", expand=False)
        
        # Grafik 2: Derslere Göre Çalışma Dağılımı (Pie Chart)
        subject_duration = {}
        for task in completed_tasks:
            try:
                if task.get("duration") and task.get("duration").isdigit():
                    subject = task.get("subject")
                    duration = int(task["duration"])
                    subject_duration[subject] = subject_duration.get(subject, 0) + duration
            except (ValueError, TypeError): 
                continue
        
        # Süresi 0 olan dersleri grafikten çıkar
        subject_duration = {k: v for k, v in subject_duration.items() if v > 0} 
        
        if subject_duration:
            fig2, ax2 = plt.subplots(figsize=(6, 4), dpi=100)
            labels = subject_duration.keys()
            sizes = subject_duration.values()
            ax2.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
            ax2.axis('equal') # Pastayı daire şeklinde yapar
            ax2.set_title('Derslere Göre Çalışma Süresi Dağılımı')
            fig2.tight_layout()
            
            canvas2 = FigureCanvasTkAgg(fig2, master=self.charts_frame)
            canvas2.draw()
            canvas2.get_tk_widget().pack(pady=10, fill="x", expand=False)

    def generate_and_display_report(self):
        week_tasks = self.app.views['planner'].get_tasks_for_current_week()
        completed_tasks = [task for task in week_tasks if task.get('completed')]

        if not week_tasks:
            self.report_label.configure(text="Bu hafta için henüz görev eklenmemiş.")
            return
            
        total_minutes = self._calculate_total_duration(completed_tasks)
        duration_str = self._format_duration(total_minutes) if total_minutes > 0 else "0 dakika"
        
        subject_duration = {}
        total_questions = 0
        for task in completed_tasks:
            try:
                if task.get("duration") and task.get("subject") and task.get("duration").isdigit():
                    duration = int(task["duration"])
                    subject_duration[task["subject"]] = subject_duration.get(task["subject"], 0) + duration
                if task.get("question_count") and task.get("question_count").isdigit():
                    total_questions += int(task["question_count"])
            except (ValueError, TypeError): 
                continue
            
        most_focused_subject = "Henüz süre girilen bir ders yok"
        if subject_duration: 
            most_focused_subject = max(subject_duration, key=subject_duration.get)
            
        total_count = len(week_tasks)
        completed_count = len(completed_tasks)
        rate = int((completed_count / total_count) * 100) if total_count > 0 else 0
        
        report_text = (f"● Bu hafta toplam {duration_str} çalıştın.\n\n"
                       f"● Toplam {total_questions} soru çözdün.\n\n"
                       f"● En çok zamanı '{most_focused_subject}' dersine ayırdın.\n\n"
                       f"● Haftalık görev tamamlama başarı oranın: %{rate}")
        self.report_label.configure(text=report_text)

    def _calculate_total_duration(self, task_list):
        return sum(int(task.get('duration', '0') or '0') for task in task_list if task.get('duration', '').isdigit())

    def _format_duration(self, total_minutes):
        if total_minutes < 60: 
            return f"{total_minutes} dakika"
        hours, minutes = divmod(total_minutes, 60)
        return f"{hours} saat, {minutes} dakika"
