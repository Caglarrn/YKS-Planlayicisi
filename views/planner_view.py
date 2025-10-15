# views/planner_view.py
import customtkinter as ctk
from tkinter import messagebox, Toplevel
import datetime
from datetime import timedelta

# Projenin ana klasöründeki sabitleri ve yardımcı fonksiyonları içeri aktarıyoruz
from constants import *
from utils import resource_path

class PlannerView(ctk.CTkFrame):
    def __init__(self, master, app_instance):
        super().__init__(master, fg_color="transparent")
        self.app = app_instance  # Ana uygulama sınıfına erişim için

        # Bu view'e özel değişkenler
        self.days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        self.day_names_tr = {
            "monday": "Pazartesi", "tuesday": "Salı", "wednesday": "Çarşamba", 
            "thursday": "Perşembe", "friday": "Cuma", "saturday": "Cumartesi", "sunday": "Pazar"
        }
        self.months_tr = {
            1: "Oca", 2: "Şub", 3: "Mar", 4: "Nis", 5: "May", 6: "Haz", 
            7: "Tem", 8: "Ağu", 9: "Eyl", 10: "Eki", 11: "Kas", 12: "Ara"
        }
        
        self.selected_days_indices = []
        self.day_checkbox_vars = {}
        self.hide_completed = ctk.BooleanVar(value=False)
        self.filter_subject_var = ctk.StringVar(value="Tüm Dersler")
        self.filter_tag_var = ctk.StringVar(value="Tüm Etiketler")
        self.current_view = "weekly"

        self.create_widgets()
        
        # Başlangıçta formu gizli yapalım
        self.form_frame.pack_forget()
        self.toggle_button.configure(text="📝 Yeni Görev Ekle (Göster ▶)")

    def create_widgets(self):
        toggle_frame = ctk.CTkFrame(self)
        toggle_frame.pack(pady=(0,10), padx=0, fill="x")
        self.toggle_button = ctk.CTkButton(toggle_frame, text="📝 Yeni Görev Ekle (Gizle ▼)", command=self.toggle_form_visibility)
        self.toggle_button.pack(fill="x", expand=True)

        self.form_frame = ctk.CTkFrame(self, corner_radius=10)
        
        self.overdue_tasks_main_frame = ctk.CTkFrame(self)
        self.overdue_tasks_main_frame.grid_columnconfigure(0, weight=1)
        self.overdue_toggle_button = ctk.CTkButton(self.overdue_tasks_main_frame, text="", command=self.toggle_overdue_visibility, anchor="w")
        self.overdue_toggle_button.grid(row=0, column=0, sticky="ew")
        self.overdue_tasks_content_frame = ctk.CTkFrame(self.overdue_tasks_main_frame)
        self.overdue_tasks_content_frame.grid(row=1, column=0, sticky="ew")
        self.overdue_tasks_scroll_frame = ctk.CTkScrollableFrame(self.overdue_tasks_content_frame, label_text="Geçmişten Kalan Tamamlanmamış Görevler")
        self.overdue_tasks_scroll_frame.pack(fill="both", expand=True, padx=5, pady=5)
        self.overdue_tasks_content_frame.grid_remove()
        
        self.week_nav_frame = ctk.CTkFrame(self, corner_radius=10)
        
        self.filter_frame = ctk.CTkFrame(self, corner_radius=10)
        self.stats_frame = ctk.CTkFrame(self, corner_radius=10)
        self.tasks_container = ctk.CTkFrame(self, corner_radius=10)
        self.view_buttons_frame = ctk.CTkFrame(self.tasks_container)
        
        self.overdue_tasks_main_frame.pack_forget() # Başlangıçta gizli
        self.week_nav_frame.pack(pady=10, padx=0, fill="x")
        self.filter_frame.pack(pady=(0, 10), padx=0, fill="x")
        self.stats_frame.pack(pady=10, padx=0, fill="x")
        self.tasks_container.pack(pady=10, padx=0, fill="both", expand=True)
        self.view_buttons_frame.pack(pady=(0,10), padx=10, fill="x")
        
        self.setup_form()
        self.setup_week_navigation()
        self.setup_filter_widgets()
        self.setup_stats()
        self.setup_view_buttons()  
        self.hide_completed_checkbox = ctk.CTkCheckBox(self.tasks_container, text="✅ Tamamlananları Gizle", variable=self.hide_completed, command=self.render_tasks)
        self.hide_completed_checkbox.pack(anchor="w", padx=10, pady=(5,0))
        self.tasks_scroll_frame = ctk.CTkScrollableFrame(self.tasks_container, label_text="📊 Haftalık Görünüm")
        self.tasks_scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def setup_form(self):
        self.form_frame.grid_columnconfigure(1, weight=1)
        self.form_frame.grid_columnconfigure(3, weight=1)
        vcmd = (self.register(self._validate_numeric_input), '%P')
        
        ctk.CTkLabel(self.form_frame, text="Sınav Türü:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        self.exam_type_var = ctk.StringVar(value="TYT")
        self.exam_type_menu = ctk.CTkComboBox(self.form_frame, values=["TYT", "AYT"], variable=self.exam_type_var, command=self.update_subjects)
        self.exam_type_menu.grid(row=0, column=1, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Ders:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.subject_var = ctk.StringVar()
        self.subject_menu = ctk.CTkComboBox(self.form_frame, variable=self.subject_var, command=self.update_topics, state="disabled")
        self.subject_menu.grid(row=1, column=1, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Konu:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.topic_var = ctk.StringVar()
        self.topic_menu = ctk.CTkComboBox(self.form_frame, variable=self.topic_var, state="disabled")
        self.topic_menu.grid(row=2, column=1, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Etiket:").grid(row=0, column=2, padx=(20,10), pady=5, sticky="w")
        self.tag_var = ctk.StringVar(value="Etiket Seçin")
        self.tag_menu = ctk.CTkComboBox(self.form_frame, values=["Etiket Seçin", "Video", "Soru", "Deneme", "Günlük", "Tekrar (Deneme)", "Tekrar (Akıllı)"], variable=self.tag_var)
        self.tag_menu.grid(row=0, column=3, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Kaynak/Yayın:").grid(row=1, column=2, padx=(20,10), pady=5, sticky="w")
        self.source_entry = ctk.CTkEntry(self.form_frame)
        self.source_entry.grid(row=1, column=3, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Açıklama:").grid(row=2, column=2, padx=(20,10), pady=5, sticky="w")
        self.desc_entry = ctk.CTkEntry(self.form_frame)
        self.desc_entry.grid(row=2, column=3, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Süre (dk):").grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.duration_entry = ctk.CTkEntry(self.form_frame, validate="key", validatecommand=vcmd)
        self.duration_entry.grid(row=3, column=1, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Soru Sayısı:").grid(row=4, column=0, padx=10, pady=5, sticky="w")
        self.question_count_entry = ctk.CTkEntry(self.form_frame, validate="key", validatecommand=vcmd)
        self.question_count_entry.grid(row=4, column=1, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(self.form_frame, text="Uygulanacak Günler:").grid(row=3, column=2, padx=(20,10), pady=5, sticky="w")
        self.day_select_button = ctk.CTkButton(self.form_frame, text="Gün Seç", command=self.open_day_selector)
        self.day_select_button.grid(row=3, column=3, padx=10, pady=5, sticky="ew")

        add_task_button = ctk.CTkButton(self.form_frame, text="✅ Görevi Ekle", command=self.add_task, height=40)
        add_task_button.grid(row=4, column=2, columnspan=2, padx=10, pady=10, sticky="ew")

        self.update_subjects()
    
    def toggle_form_visibility(self):
        if self.form_frame.winfo_ismapped():
            self.form_frame.pack_forget()
            self.toggle_button.configure(text="📝 Yeni Görev Ekle (Göster ▶)")
        else:
            if self.overdue_tasks_main_frame.winfo_ismapped():
                self.form_frame.pack(pady=10, padx=0, fill="x", before=self.overdue_tasks_main_frame)
            else:
                self.form_frame.pack(pady=10, padx=0, fill="x", before=self.week_nav_frame)
            self.toggle_button.configure(text="📝 Yeni Görev Ekle (Gizle ▼)")
    
    def toggle_overdue_visibility(self):
        if self.overdue_tasks_content_frame.winfo_ismapped():
            self.overdue_tasks_content_frame.grid_remove()
            self.overdue_toggle_button.configure(text=self.overdue_toggle_button.cget("text").replace("▼", "▶"))
        else:
            self.overdue_tasks_content_frame.grid()
            self.overdue_toggle_button.configure(text=self.overdue_toggle_button.cget("text").replace("▶", "▼"))

    def setup_week_navigation(self):
        self.week_nav_frame.grid_columnconfigure(1, weight=1)
        prev_week_button = ctk.CTkButton(self.week_nav_frame, text="<< Önceki Hafta", command=lambda: self.change_week(-7))
        prev_week_button.grid(row=0, column=0, padx=10, pady=10)
        self.week_label = ctk.CTkLabel(self.week_nav_frame, text="", font=(APP_FONT[0], 16, "bold"))
        self.week_label.grid(row=0, column=1, pady=10)
        today_button = ctk.CTkButton(self.week_nav_frame, text="Bugün", command=self.go_to_today)
        today_button.grid(row=0, column=2, padx=10, pady=10)
        next_week_button = ctk.CTkButton(self.week_nav_frame, text="Sonraki Hafta >>", command=lambda: self.change_week(7))
        next_week_button.grid(row=0, column=3, padx=10, pady=10)
        
    def change_week(self, days_delta):
        self.app.current_date += timedelta(days=days_delta)
        self.render_tasks()

    def go_to_today(self):
        self.app.current_date = datetime.date.today()
        self.render_tasks()

    def setup_filter_widgets(self):
        self.filter_frame.grid_columnconfigure((1, 3), weight=1)
        ctk.CTkLabel(self.filter_frame, text="🔍 Derse Göre Filtrele:", font=(APP_FONT[0], APP_FONT[1], "bold")).grid(row=0, column=0, padx=(10,0), pady=10, sticky="w")
        all_subjects = sorted(list(set(YKS_TOPICS['TYT'].keys()) | set(YKS_TOPICS['AYT'].keys())))
        self.filter_subject_menu = ctk.CTkComboBox(self.filter_frame, values=["Tüm Dersler"] + all_subjects, variable=self.filter_subject_var, command=lambda _: self.render_tasks())
        self.filter_subject_menu.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        ctk.CTkLabel(self.filter_frame, text="Etikete Göre Filtrele:", font=(APP_FONT[0], APP_FONT[1], "bold")).grid(row=0, column=2, padx=(20,0), pady=10, sticky="w")
        all_tags = ["Tüm Etiketler", "Video", "Soru", "Deneme", "Günlük", "Tekrar (Deneme)", "Tekrar (Akıllı)"]
        self.filter_tag_menu = ctk.CTkComboBox(self.filter_frame, values=all_tags, variable=self.filter_tag_var, command=lambda _: self.render_tasks())
        self.filter_tag_menu.grid(row=0, column=3, padx=10, pady=10, sticky="ew")
        clear_filter_button = ctk.CTkButton(self.filter_frame, text="Filtreyi Temizle", command=self.clear_filters)
        clear_filter_button.grid(row=0, column=4, padx=(10,10), pady=10)
        
    def clear_filters(self):
        self.filter_subject_var.set("Tüm Dersler")
        self.filter_tag_var.set("Tüm Etiketler")
        self.render_tasks()

    def setup_stats(self):
        self.stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self.total_tasks_label = ctk.CTkLabel(self.stats_frame, text="Haftalık Görev\n0", font=(APP_FONT[0], 16))
        self.total_tasks_label.grid(row=0, column=0, pady=10)
        self.completed_tasks_label = ctk.CTkLabel(self.stats_frame, text="Tamamlanan\n0", font=(APP_FONT[0], 16))
        self.completed_tasks_label.grid(row=0, column=1, pady=10)
        self.pending_tasks_label = ctk.CTkLabel(self.stats_frame, text="Bekleyen\n0", font=(APP_FONT[0], 16))
        self.pending_tasks_label.grid(row=0, column=2, pady=10)
        self.rate_label = ctk.CTkLabel(self.stats_frame, text="Başarı Oranı\n0%", font=(APP_FONT[0], 16))
        self.rate_label.grid(row=0, column=3, pady=10)

    def setup_view_buttons(self):
        self.view_buttons = {}
        self.view_buttons_frame.grid_columnconfigure(list(range(9)), weight=1)
        for i, day in enumerate(self.days):
            day_button = ctk.CTkButton(self.view_buttons_frame, text=self.day_names_tr[day], command=lambda d=day: self.change_view(d))
            day_button.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
            self.view_buttons[day] = day_button
        weekly_button = ctk.CTkButton(self.view_buttons_frame, text="Haftalık Görünüm", command=lambda: self.change_view("weekly"))
        weekly_button.grid(row=0, column=7, padx=5, pady=5, sticky="ew")
        self.view_buttons["weekly"] = weekly_button
        all_tasks_button = ctk.CTkButton(self.view_buttons_frame, text="Tüm Görevler", command=lambda: self.change_view("all"))
        all_tasks_button.grid(row=0, column=8, padx=5, pady=5, sticky="ew")
        self.view_buttons["all"] = all_tasks_button
        self.update_view_buttons_style()
        
    def change_view(self, new_view):
        self.current_view = new_view
        self.update_view_buttons_style()
        self.render_tasks()

    def update_view_buttons_style(self):
        for view, button in self.view_buttons.items():
            if view == self.current_view:
                button.configure(fg_color=("#3a7ebf", "#1f538d"))  
            else:
                button.configure(fg_color=("#3b8ed0", "#1f6aa5"))  

    def add_task(self):
        subject = self.subject_var.get()
        topic = self.topic_var.get()
        tag = self.tag_var.get()
        if tag == "Etiket Seçin": tag = ""

        if not self.selected_days_indices:
            messagebox.showerror("Hata", "Lütfen en az bir gün seçin.", parent=self)
            return

        start_of_week = self.app.current_date - timedelta(days=self.app.current_date.weekday())
        
        for day_index in self.selected_days_indices:
            self.app.task_id_counter += 1
            task_date = start_of_week + timedelta(days=day_index)
            
            new_task = {
                "id": self.app.task_id_counter,
                "date": task_date.strftime(DATE_FORMAT),
                "exam_type": self.exam_type_var.get(),
                "subject": subject,
                "topic": topic,
                "tag": tag,
                "source": self.source_entry.get(),
                "duration": self.duration_entry.get(),
                "question_count": self.question_count_entry.get(),
                "description": self.desc_entry.get(),
                "completed": False
            }
            self.app.tasks.append(new_task)

        self.render_tasks()
        self.render_overdue_tasks()
        
        self.desc_entry.delete(0, 'end'); self.source_entry.delete(0, 'end');
        self.duration_entry.delete(0, 'end'); self.question_count_entry.delete(0, 'end');
        self.selected_days_indices = []
        self.day_select_button.configure(text="Gün Seç")

    def toggle_complete(self, task_id):
        for task in self.app.tasks:
            if task['id'] == task_id:
                task['completed'] = not task['completed']
                break
        self.render_tasks()
        self.render_overdue_tasks()

    def delete_task(self, task_id):
        if messagebox.askyesno("Görev Sil", "Bu görevi silmek istediğinizden emin misiniz?", parent=self):
            self.app.tasks = [task for task in self.app.tasks if task['id'] != task_id]
            self.render_tasks()
            self.render_overdue_tasks()

    def render_tasks(self):
        for widget in self.tasks_scroll_frame.winfo_children():
            widget.destroy()

        self.update_weekly_stats()

        start_of_week = self.app.current_date - timedelta(days=self.app.current_date.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        self.week_label.configure(text=f"{start_of_week.day} {self.months_tr[start_of_week.month]} - {end_of_week.day} {self.months_tr[end_of_week.month]} {end_of_week.year}")
        
        subject_filter = self.filter_subject_var.get()
        tag_filter = self.filter_tag_var.get()
        hide_completed = self.hide_completed.get()

        filtered_tasks = [
            task for task in self.app.tasks
            if (not hide_completed or not task.get('completed', False)) and
               (subject_filter == "Tüm Dersler" or task.get('subject') == subject_filter) and
               (tag_filter == "Tüm Etiketler" or task.get('tag') == tag_filter)
        ]

        tasks_to_display = []
        if self.current_view == 'all':
            self.tasks_scroll_frame.configure(label_text="Tüm Görevler")
            tasks_to_display = sorted(filtered_tasks, key=lambda x: x.get('date', '0'))
        else:
            if self.current_view == 'weekly':
                self.tasks_scroll_frame.configure(label_text="Haftalık Görünüm")
                for task in filtered_tasks:
                    try:
                        task_date = datetime.datetime.strptime(task['date'], DATE_FORMAT).date()
                        if start_of_week <= task_date <= end_of_week:
                            tasks_to_display.append(task)
                    except (ValueError, KeyError):
                        continue
            else:
                day_index = self.days.index(self.current_view)
                view_date = start_of_week + timedelta(days=day_index)
                self.tasks_scroll_frame.configure(label_text=f"{self.day_names_tr[self.current_view]} - {view_date.day} {self.months_tr[view_date.month]}")
                for task in filtered_tasks:
                    if task.get('date') == view_date.strftime(DATE_FORMAT):
                        tasks_to_display.append(task)

        tasks_by_day = {}
        for task in sorted(tasks_to_display, key=lambda x: x.get('date', '0')):
            date_str = task.get('date')
            if not date_str: continue
            if date_str not in tasks_by_day:
                tasks_by_day[date_str] = []
            tasks_by_day[date_str].append(task)

        if not tasks_by_day:
            ctk.CTkLabel(self.tasks_scroll_frame, text="Gösterilecek görev bulunamadı.", font=(APP_FONT[0], 16)).pack(pady=20)
            return

        for date_str, tasks_on_day in tasks_by_day.items():
            try:
                task_date = datetime.datetime.strptime(date_str, DATE_FORMAT).date()
                day_name = self.day_names_tr[self.days[task_date.weekday()]]
                ctk.CTkLabel(self.tasks_scroll_frame, text=f"{day_name} - {task_date.day} {self.months_tr[task_date.month]}", font=(APP_FONT[0], 17, "bold")).pack(anchor="w", padx=5, pady=(15, 5))
            except (ValueError, KeyError):
                continue
            
            for task in tasks_on_day:
                is_completed = task.get('completed', False)
                task_frame = ctk.CTkFrame(self.tasks_scroll_frame, fg_color=("#d4edda", "#2a3f2b") if is_completed else ("#f0f0f0", "#343638"))
                task_frame.pack(fill="x", padx=5, pady=3)
                task_frame.grid_columnconfigure(1, weight=1)

                completed_var = ctk.BooleanVar(value=is_completed)
                checkbox = ctk.CTkCheckBox(task_frame, text="", variable=completed_var, command=lambda task_id=task['id']: self.toggle_complete(task_id))
                checkbox.grid(row=0, column=0, rowspan=2, padx=10, pady=10)
                
                title_text = f"{task.get('subject', 'N/A')} - {task.get('topic', 'N/A')}"
                
                title_label_font = ctk.CTkFont(family=APP_FONT[0], size=15, weight="bold", overstrike=is_completed)
                title_label = ctk.CTkLabel(task_frame, text=title_text, font=title_label_font, anchor="w", cursor="hand2")
                title_label.grid(row=0, column=1, padx=10, pady=(5,0), sticky="w")
                title_label.bind("<Double-Button-1>", lambda e, task_id=task['id']: self.open_edit_task_window(task_id))

                details_frame = ctk.CTkFrame(task_frame, fg_color="transparent")
                details_frame.grid(row=1, column=1, padx=10, pady=(0,5), sticky="w")
                
                detail_items = [
                    ("🏷️", task.get('tag'), ""), ("📖", task.get('source'), ""),
                    ("⏰", task.get('duration'), " dk"), ("❓", task.get('question_count'), " soru"),
                    ("💬", task.get('description'), "")
                ]
                for icon, value, suffix in detail_items:
                    if value:
                        ctk.CTkLabel(details_frame, text=f"{icon} {value}{suffix}", font=(APP_FONT[0], 12)).pack(side="left", padx=(0, 15))

                delete_button = ctk.CTkButton(task_frame, text="🗑️", width=30, command=lambda task_id=task['id']: self.delete_task(task_id))
                delete_button.grid(row=0, column=2, rowspan=2, padx=10, pady=10)

    def open_edit_task_window(self, task_id):
        task_to_edit = next((task for task in self.app.tasks if task['id'] == task_id), None)
        if not task_to_edit: return

        edit_window = ctk.CTkToplevel(self)
        edit_window.title("Görevi Düzenle")
        edit_window.transient(self)
        edit_window.grab_set()
        
        self.app._center_toplevel(edit_window, 600, 500)
        edit_window.grid_columnconfigure(1, weight=1)

        def _update_subjects_menu(exam_type_str):
            subjects = list(YKS_TOPICS.get(exam_type_str, {}).keys())
            subject_menu.configure(values=subjects)
            current_subject = subject_var.get()
            if subjects:
                if current_subject in subjects: subject_var.set(current_subject)
                else: subject_var.set(subjects[0])
                _update_topics_menu(subject_var.get())
            else:
                subject_var.set(""); _update_topics_menu("")

        def _update_topics_menu(subject_str):
            exam_type_str = exam_type_var.get()
            topics = YKS_TOPICS.get(exam_type_str, {}).get(subject_str, [])
            topic_menu.configure(values=topics)
            current_topic = topic_var.get()
            if topics:
                if current_topic in topics: topic_var.set(current_topic)
                else: topic_var.set(topics[0])
            else:
                topic_var.set("")

        ctk.CTkLabel(edit_window, text="Sınav Türü:").grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        exam_type_var = ctk.StringVar(value=task_to_edit.get("exam_type", "TYT"))
        exam_type_menu = ctk.CTkComboBox(edit_window, values=["TYT", "AYT"], variable=exam_type_var, command=_update_subjects_menu)
        exam_type_menu.grid(row=0, column=1, padx=20, pady=(20, 10), sticky="ew")

        ctk.CTkLabel(edit_window, text="Ders:").grid(row=1, column=0, padx=20, pady=10, sticky="w")
        subject_var = ctk.StringVar(value=task_to_edit.get("subject", ""))
        subject_menu = ctk.CTkComboBox(edit_window, variable=subject_var, command=_update_topics_menu)
        subject_menu.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(edit_window, text="Konu:").grid(row=2, column=0, padx=20, pady=10, sticky="w")
        topic_var = ctk.StringVar(value=task_to_edit.get("topic", ""))
        topic_menu = ctk.CTkComboBox(edit_window, variable=topic_var)
        topic_menu.grid(row=2, column=1, padx=20, pady=10, sticky="ew")

        _update_subjects_menu(exam_type_var.get())
        _update_topics_menu(subject_var.get())
        
        fields = [("Etiket:", task_to_edit.get("tag", "Etiket Seçin"), ["Etiket Seçin", "Video", "Soru", "Deneme", "Günlük", "Tekrar (Deneme)", "Tekrar (Akıllı)"]),
                  ("Kaynak/Yayın:", task_to_edit.get("source", ""), None),
                  ("Süre (dk):", task_to_edit.get("duration", ""), None),
                  ("Soru Sayısı:", task_to_edit.get("question_count", ""), None),
                  ("Açıklama:", task_to_edit.get("description", ""), None)]
        
        entries = {}
        vcmd = (self.register(self._validate_numeric_input), '%P')
        for i, (label, value, options) in enumerate(fields, start=3):
            ctk.CTkLabel(edit_window, text=label).grid(row=i, column=0, padx=20, pady=10, sticky="w")
            if options:
                var = ctk.StringVar(value=value if value else options[0])
                widget = ctk.CTkComboBox(edit_window, values=options, variable=var)
                entries[label] = var
            else:
                widget = ctk.CTkEntry(edit_window)
                if "Süre" in label or "Soru" in label:
                    widget.configure(validate="key", validatecommand=vcmd)
                widget.insert(0, str(value))
                entries[label] = widget
            widget.grid(row=i, column=1, padx=20, pady=10, sticky="ew")

        def save_changes():
            for task in self.app.tasks:
                if task['id'] == task_id:
                    task.update({
                        'exam_type': exam_type_var.get(), 'subject': subject_var.get(),
                        'topic': topic_var.get(), 'tag': entries["Etiket:"].get() if entries["Etiket:"].get() != "Etiket Seçin" else "",
                        'source': entries["Kaynak/Yayın:"].get(), 'duration': entries["Süre (dk):"].get(),
                        'question_count': entries["Soru Sayısı:"].get(), 'description': entries["Açıklama:"].get()
                    })
                    break
            self.render_tasks()
            self.render_overdue_tasks()
            edit_window.destroy()

        buttons_frame = ctk.CTkFrame(edit_window, fg_color="transparent")
        buttons_frame.grid(row=len(fields)+3, column=0, columnspan=2, pady=20)
        ctk.CTkButton(buttons_frame, text="Değişiklikleri Kaydet", command=save_changes).pack(side="left", padx=10)
        ctk.CTkButton(buttons_frame, text="İptal", command=edit_window.destroy, fg_color=("#A9A9A9", "#505050")).pack(side="left", padx=10)

    def _validate_numeric_input(self, P):
        return P.isdigit() or P == ""

    def update_subjects(self, event=None):
        exam_type = self.exam_type_var.get()
        subjects = list(YKS_TOPICS[exam_type].keys())
        self.subject_menu.configure(values=subjects, state="readonly")
        if subjects: self.subject_var.set(subjects[0])
        self.update_topics()

    def update_topics(self, event=None):
        exam_type = self.exam_type_var.get()
        subject = self.subject_var.get()
        if subject:
            topics = YKS_TOPICS[exam_type].get(subject, [])
            self.topic_menu.configure(values=topics, state="readonly")
            if topics: self.topic_var.set(topics[0])
            else: self.topic_var.set("")
        else:
            self.topic_menu.configure(values=[], state="disabled")
            self.topic_var.set("")

    def open_day_selector(self):
        day_selector_window = ctk.CTkToplevel(self)
        day_selector_window.title("Gün Seçimi")
        day_selector_window.transient(self) 
        day_selector_window.grab_set()

        self.app._center_toplevel(day_selector_window, 300, 400)

        self.day_checkbox_vars = {}
        for i, day in enumerate(self.days):
            var = ctk.BooleanVar(value=(i in self.selected_days_indices))
            checkbox = ctk.CTkCheckBox(day_selector_window, text=self.day_names_tr[day], variable=var)
            checkbox.pack(anchor="w", padx=20, pady=10)
            self.day_checkbox_vars[i] = var

        def save_selection():
            self.selected_days_indices = [i for i, var in self.day_checkbox_vars.items() if var.get()]
            selected_days_str = ", ".join([self.day_names_tr[self.days[i]] for i in self.selected_days_indices])
            if not selected_days_str:
                selected_days_str = "Gün Seç"
            self.day_select_button.configure(text=selected_days_str)
            day_selector_window.destroy()

        save_button = ctk.CTkButton(day_selector_window, text="Kaydet", command=save_selection)
        save_button.pack(pady=20)
        
    def get_tasks_for_current_week(self):
        start_of_week = self.app.current_date - timedelta(days=self.app.current_date.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        return [task for task in self.app.tasks if 'date' in task and task['date'] and start_of_week <= datetime.datetime.strptime(task['date'], DATE_FORMAT).date() <= end_of_week]

    def update_weekly_stats(self):
        week_tasks = self.get_tasks_for_current_week()
        total_count = len(week_tasks)
        completed_count = sum(1 for task in week_tasks if task.get('completed'))
        rate = (completed_count / total_count * 100) if total_count > 0 else 0
        self.total_tasks_label.configure(text=f"Haftalık Görev\n{total_count}")
        self.completed_tasks_label.configure(text=f"Tamamlanan\n{completed_count}")
        self.pending_tasks_label.configure(text=f"Bekleyen\n{total_count - completed_count}")
        self.rate_label.configure(text=f"Başarı Oranı\n%{int(rate)}")

    def render_overdue_tasks(self):
        for widget in self.overdue_tasks_scroll_frame.winfo_children():
            widget.destroy()

        today_str = datetime.date.today().strftime(DATE_FORMAT)
        overdue_tasks = sorted(
            [task for task in self.app.tasks if not task.get('completed') and task.get('date') < today_str],
            key=lambda x: x.get('date', '0')
        )

        if not overdue_tasks:
            self.overdue_tasks_main_frame.pack_forget()
            return
        
        self.overdue_tasks_main_frame.pack(pady=10, padx=0, fill="x", before=self.week_nav_frame)
        self.overdue_toggle_button.configure(text=f"🗓️ Gecikmiş Görevler ({len(overdue_tasks)}) (Göster ▶)", font=(APP_FONT[0], 15, "bold"))

        for task in overdue_tasks:
            task_frame = ctk.CTkFrame(self.overdue_tasks_scroll_frame, fg_color=("#FADBD8", "#5B2C2A"))
            task_frame.pack(fill="x", padx=5, pady=3)
            task_frame.grid_columnconfigure(0, weight=1)

            try:
                task_date_obj = datetime.datetime.strptime(task['date'], DATE_FORMAT)
                date_text = f"({task_date_obj.strftime('%d %b %Y')} tarihinden kaldı)"
            except (ValueError, TypeError):
                date_text = "(Geçmiş bir tarihten kaldı)"

            title_text = f"{task.get('subject', 'N/A')} - {task.get('topic', 'N/A')}"
            
            main_info_frame = ctk.CTkFrame(task_frame, fg_color="transparent")
            main_info_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(5,0))
            
            ctk.CTkLabel(main_info_frame, text=title_text, font=(APP_FONT[0], 15, "bold")).pack(side="left")
            ctk.CTkLabel(main_info_frame, text=date_text, font=(APP_FONT[0], 12, "italic")).pack(side="left", padx=10)

            actions_frame = ctk.CTkFrame(task_frame, fg_color="transparent")
            actions_frame.grid(row=0, column=1, sticky="e", padx=10, pady=5)
            
            btn_today = ctk.CTkButton(actions_frame, text="Bugüne Taşı", width=100, command=lambda t_id=task['id']: self.reschedule_task(t_id, 'today'))
            btn_today.pack(side="left", padx=5)
            
            btn_reschedule = ctk.CTkButton(actions_frame, text="Yeniden Planla", width=120, command=lambda t_id=task['id']: self.open_reschedule_window(t_id))
            btn_reschedule.pack(side="left", padx=5)
            
            btn_delete = ctk.CTkButton(actions_frame, text="Sil", width=50, fg_color="#D32F2F", hover_color="#B71C1C", command=lambda t_id=task['id']: self.delete_task(t_id))
            btn_delete.pack(side="left", padx=5)

    def reschedule_task(self, task_id, new_date_str):
        if new_date_str == 'today':
            new_date = datetime.date.today().strftime(DATE_FORMAT)
        else:
            new_date = new_date_str
            
        for task in self.app.tasks:
            if task['id'] == task_id:
                task['date'] = new_date
                break
        
        self.render_tasks()
        self.render_overdue_tasks()

    def open_reschedule_window(self, task_id):
        window = ctk.CTkToplevel(self)
        window.title("Görevi Yeniden Planla")
        window.transient(self)
        window.grab_set()
        
        self.app._center_toplevel(window, 550, 150)

        label = ctk.CTkLabel(window, text="Bu haftanın hangi gününe taşımak istersiniz?", font=APP_FONT)
        label.pack(pady=20)

        buttons_frame = ctk.CTkFrame(window, fg_color="transparent")
        buttons_frame.pack(pady=10)
        buttons_frame.grid_columnconfigure(list(range(7)), weight=1)

        start_of_week = self.app.current_date - timedelta(days=self.app.current_date.weekday())
        
        def set_new_date(day_index):
            new_date = start_of_week + timedelta(days=day_index)
            self.reschedule_task(task_id, new_date.strftime(DATE_FORMAT))
            window.destroy()

        for i, day_key in enumerate(self.days):
            day_name = self.day_names_tr[day_key]
            btn = ctk.CTkButton(buttons_frame, text=day_name, command=lambda idx=i: set_new_date(idx))
            btn.grid(row=0, column=i, padx=5, pady=5, sticky="ew")
