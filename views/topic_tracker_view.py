# views/topic_tracker_view.py
import customtkinter as ctk
from tkinter import messagebox
import datetime
from datetime import timedelta

# Projenin ana klasöründeki sabitleri içeri aktarıyoruz
from constants import *

class TopicTrackerView(ctk.CTkFrame):
    def __init__(self, master, app_instance):
        super().__init__(master, fg_color="transparent")
        self.app = app_instance  # Ana uygulama sınıfına erişim için

        # Bu view'e özel değişkenler
        self.topic_filter_var = ctk.StringVar(value="Ders Seçin")

        self.create_widgets()

    def create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        topic_header_frame = ctk.CTkFrame(self)
        topic_header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(topic_header_frame, text="Ders Seçin:").pack(side="left", padx=10)
        
        all_subjects = [f"TYT - {s}" for s in sorted(YKS_TOPICS['TYT'].keys())] + [f"AYT - {s}" for s in sorted(YKS_TOPICS['AYT'].keys())]
        self.topic_filter_menu = ctk.CTkComboBox(topic_header_frame, variable=self.topic_filter_var, values=["Ders Seçin"] + all_subjects, command=lambda _: self.render_topic_list())
        self.topic_filter_menu.pack(side="left", padx=10, pady=10)
        
        self.progress_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.progress_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=5)
        self.progress_frame.grid_columnconfigure(0, weight=1)
        
        self.topic_scroll_frame = ctk.CTkScrollableFrame(self, label_text="Konu Takip Listesi")
        self.topic_scroll_frame.grid(row=2, column=0, sticky="nsew")

    def render_topic_list(self):
        for widget in self.topic_scroll_frame.winfo_children(): widget.destroy()
        for widget in self.progress_frame.winfo_children(): widget.destroy()

        selected_filter = self.topic_filter_var.get()
        if selected_filter == "Ders Seçin":
            ctk.CTkLabel(self.topic_scroll_frame, text="Lütfen yukarıdan bir ders seçin.", font=(APP_FONT[0], 16)).pack(pady=50)
            return
            
        exam_type, subject = selected_filter.split(" - ")
        topics = YKS_TOPICS.get(exam_type, {}).get(subject, [])
        total_topics = len(topics)
        completed_count = 0
        
        if total_topics > 0:
            for topic in topics:
                topic_key = f"{exam_type}|{subject}|{topic}"
                if self.app.topic_status_data.get(topic_key, {}).get("status") == "Bitirildi":
                    completed_count += 1
            
            progress_value = completed_count / total_topics if total_topics > 0 else 0
            progress_percent = int(progress_value * 100)
            progress_label_text = f"{subject} İlerleme: {completed_count}/{total_topics} Konu Tamamlandı ({progress_percent}%)"
            
            progress_label = ctk.CTkLabel(self.progress_frame, text=progress_label_text)
            progress_label.grid(row=0, column=0, sticky="w", padx=10)
            progress_bar = ctk.CTkProgressBar(self.progress_frame)
            progress_bar.set(progress_value)
            progress_bar.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 5))
            
        for topic in topics:
            topic_key = f"{exam_type}|{subject}|{topic}"
            topic_data = self.app.topic_status_data.get(topic_key, {})
            item_frame = ctk.CTkFrame(self.topic_scroll_frame)
            item_frame.pack(fill="x", padx=10, pady=5)
            item_frame.grid_columnconfigure(0, weight=1)
            item_frame.grid_columnconfigure((1, 2, 3, 4), weight=0) 
            
            ctk.CTkLabel(item_frame, text=topic, anchor="w").grid(row=0, column=0, rowspan=2, padx=10, pady=10, sticky="w")
            
            status_var = ctk.StringVar(value=topic_data.get("status", "Başlanmadı"))
            status_menu = ctk.CTkComboBox(item_frame, width=140, values=STATUS_OPTIONS, variable=status_var)
            status_menu.grid(row=0, column=1, rowspan=2, padx=(20, 10), pady=10, sticky="e")
            
            ctk.CTkLabel(item_frame, text="Başlama Tarihi", font=(APP_FONT[0], 11)).grid(row=0, column=2, padx=5, pady=(5,0), sticky="ew")
            ctk.CTkLabel(item_frame, text="Bitirme Tarihi", font=(APP_FONT[0], 11)).grid(row=0, column=3, padx=5, pady=(5,0), sticky="ew")
            ctk.CTkLabel(item_frame, text="Tekrar Tarihi", font=(APP_FONT[0], 11)).grid(row=0, column=4, padx=5, pady=(5,0), sticky="ew")

            start_date_entry = ctk.CTkEntry(item_frame, placeholder_text="GG.AA.YYYY", width=120)
            start_date_entry.insert(0, topic_data.get("startDate", ""))
            start_date_entry.grid(row=1, column=2, padx=5, pady=(0,10))
            
            end_date_entry = ctk.CTkEntry(item_frame, placeholder_text="GG.AA.YYYY", width=120)
            end_date_entry.insert(0, topic_data.get("endDate", ""))
            end_date_entry.grid(row=1, column=3, padx=5, pady=(0,10))
            
            review_date_entry = ctk.CTkEntry(item_frame, placeholder_text="GG.AA.YYYY", width=120)
            review_date_entry.insert(0, topic_data.get("reviewDate", ""))
            review_date_entry.grid(row=1, column=4, padx=5, pady=(0,10))
            
            entry_widgets = {"start": start_date_entry, "end": end_date_entry, "review": review_date_entry}
            status_menu.configure(command=lambda new_status, k=topic_key, w=entry_widgets, t=topic: self._on_status_change(k, new_status, w, t))
            
            start_date_entry.bind("<KeyRelease>", lambda e, k=topic_key, s=status_var, w=entry_widgets: self._save_topic_data(k, s.get(), w))
            end_date_entry.bind("<KeyRelease>", lambda e, k=topic_key, s=status_var, w=entry_widgets: self._save_topic_data(k, s.get(), w))
            review_date_entry.bind("<KeyRelease>", lambda e, k=topic_key, s=status_var, w=entry_widgets: self._save_topic_data(k, s.get(), w))
            
            self._update_entry_states(status_var.get(), entry_widgets)

    def _on_status_change(self, topic_key, new_status, entry_widgets, topic_name):
        today = datetime.date.today().strftime("%d.%m.%Y")
        
        topic_data = self.app.topic_status_data.get(topic_key, {})
        old_status = topic_data.get('status')
        topic_data['status'] = new_status
        
        if new_status == "Çalışılıyor" and not topic_data.get('startDate'):
            topic_data['startDate'] = today
            entry_widgets['start'].delete(0, 'end')
            entry_widgets['start'].insert(0, today)
        
        elif new_status == "Bitirildi":
            if not topic_data.get('startDate'):
                topic_data['startDate'] = today
                entry_widgets['start'].delete(0, 'end')
                entry_widgets['start'].insert(0, today)
            if not topic_data.get('endDate'):
                topic_data['endDate'] = today
                entry_widgets['end'].delete(0, 'end')
                entry_widgets['end'].insert(0, today)

        elif new_status == "Başlanmadı":
            for key in ['startDate', 'endDate', 'reviewDate']:
                topic_data.pop(key, None)
            for widget in entry_widgets.values():
                widget.delete(0, 'end')
        
        self.app.topic_status_data[topic_key] = topic_data
        
        self._update_entry_states(new_status, entry_widgets)
        self.render_topic_list() 

        if new_status == "Bitirildi" and old_status != "Bitirildi":
            if messagebox.askyesno(
                "Akıllı Tekrar",
                f"'{topic_name}' konusu için akıllı tekrar görevleri oluşturulsun mu?\n\n(Öneri: 3, 10 ve 30 gün sonrası için)",
                parent=self
            ):
                self._create_spaced_repetition_tasks(topic_key)

    def _create_spaced_repetition_tasks(self, topic_key):
        try:
            exam_type, subject, topic = topic_key.split("|")
        except ValueError:
            return

        repetition_intervals = [
            {"days": 3, "label": "3 Gün"},
            {"days": 10, "label": "10 Gün"},
            {"days": 30, "label": "30 Gün"}
        ]
        
        today = datetime.date.today()

        for interval in repetition_intervals:
            self.app.task_id_counter += 1
            task_date = today + timedelta(days=interval["days"])
            
            new_task = {
                "id": self.app.task_id_counter,
                "date": task_date.strftime(DATE_FORMAT),
                "exam_type": exam_type,
                "subject": subject,
                "topic": topic,
                "tag": "Tekrar (Akıllı)",
                "source": "",
                "duration": "",
                "question_count": "",
                "description": f"{topic} - {interval['label']} Tekrarı",
                "completed": False
            }
            self.app.tasks.append(new_task)
            
        if self.app.views.get('planner'):
            self.app.views['planner'].render_tasks()
            self.app.views['planner'].render_overdue_tasks()
            
        messagebox.showinfo("Başarılı", f"'{topic}' konusu için 3 adet tekrar görevi başarıyla planınıza eklendi.", parent=self)

    def _update_entry_states(self, status, entry_widgets):
        start_state = "disabled"; end_state = "disabled"; review_state = "disabled"
        if status == "Çalışılıyor": start_state = "normal"
        elif status == "Bitirildi": start_state = "normal"; end_state = "normal"
        elif status == "Tekrar Edilecek": start_state = "normal"; end_state = "normal"; review_state = "normal"
        
        entry_widgets["start"].configure(state=start_state)
        entry_widgets["end"].configure(state=end_state)
        entry_widgets["review"].configure(state=review_state)

    def _save_topic_data(self, topic_key, status, entry_widgets):
        if topic_key not in self.app.topic_status_data: self.app.topic_status_data[topic_key] = {}
        self.app.topic_status_data[topic_key]['status'] = status
        self.app.topic_status_data[topic_key]['startDate'] = entry_widgets["start"].get()
        self.app.topic_status_data[topic_key]['endDate'] = entry_widgets["end"].get()
        self.app.topic_status_data[topic_key]['reviewDate'] = entry_widgets["review"].get()
        self.render_topic_list()
