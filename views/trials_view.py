# views/trials_view.py
import customtkinter as ctk
from tkinter import messagebox, Toplevel
import datetime
from datetime import timedelta
from collections import Counter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Projenin ana klasöründeki sabitleri içeri aktarıyoruz
from constants import *

class TrialsView(ctk.CTkFrame):
    def __init__(self, master, app_instance):
        super().__init__(master, fg_color="transparent")
        self.app = app_instance # Ana uygulama sınıfına erişim için
        
        # Bu view'e özel değişkenler
        self.analysis_exam_type_var = ctk.StringVar(value="TYT")
        self.analysis_graph_var = ctk.StringVar(value="Toplam Net")
        self.analysis_wrong_subject_var = ctk.StringVar(value="Tüm Dersler")
        self.analysis_time_filter_var = ctk.StringVar(value="Tüm Zamanlar")
        self.analysis_comparison_subject_var = ctk.StringVar(value="Toplam Net")
        self.selected_trial_ids_for_analysis = {t['deneme_id'] for t in self.app.trials}
        self.analysis_trial_vars = {}
        
        # Grafik değişkenleri
        self.analysis_canvas = None
        self.analysis_ax = None
        self.analysis_fig = None
        self.comparison_canvas = None
        self.comparison_ax = None
        self.comparison_fig = None
        self.wrong_summary_container = None
        self.analysis_points = []
        self.annot = None

        self.create_widgets()

    def create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=0, column=0, sticky="nsew")
        self.tabview.add("Deneme İnceleme")
        self.tabview.add("Genel Analiz")
        
        self.setup_trial_review_tab()
        self.setup_general_analysis_tab()

    def setup_trial_review_tab(self):
        tab_1 = self.tabview.tab("Deneme İnceleme")
        tab_1.grid_columnconfigure(1, weight=3); tab_1.grid_rowconfigure(0, weight=1)

        trials_list_frame = ctk.CTkFrame(tab_1)
        trials_list_frame.grid(row=0, column=0, sticky="nsew", padx=(0,10), pady=0)
        trials_list_frame.grid_rowconfigure(1, weight=1)
        
        add_buttons_frame = ctk.CTkFrame(trials_list_frame)
        add_buttons_frame.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        add_buttons_frame.grid_columnconfigure(0, weight=1)
        add_buttons_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(add_buttons_frame, text="➕ Genel Deneme Ekle", command=self.open_add_general_trial_window).grid(row=0, column=0, padx=(0,5), sticky="ew")
        ctk.CTkButton(add_buttons_frame, text="➕ Branş Denemesi Ekle", command=self.open_add_branch_trial_window).grid(row=0, column=1, padx=(5,0), sticky="ew")

        self.trials_scroll_frame = ctk.CTkScrollableFrame(trials_list_frame, label_text="Kaydedilen Denemeler")
        self.trials_scroll_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0,10))

        self.trial_detail_frame = ctk.CTkScrollableFrame(tab_1, label_text="Deneme Detayları")
        self.trial_detail_frame.grid(row=0, column=1, sticky="nsew", pady=0)
        
    def clear_trial_details(self):
        for widget in self.trial_detail_frame.winfo_children(): widget.destroy()
        ctk.CTkLabel(self.trial_detail_frame, text="İncelemek için soldaki listeden bir deneme seçin.", font=(APP_FONT[0], 16)).pack(pady=50, padx=20)
        
    def setup_general_analysis_tab(self):
        tab_2 = self.tabview.tab("Genel Analiz")
        tab_2.grid_columnconfigure(0, weight=1)
        tab_2.grid_rowconfigure(1, weight=1)

        main_analysis_frame = ctk.CTkScrollableFrame(tab_2, label_text="Genel Analiz")
        main_analysis_frame.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        main_analysis_frame.grid_columnconfigure(0, weight=1)

        settings_frame = ctk.CTkFrame(tab_2)
        settings_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=10)
        settings_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(settings_frame, text="Analiz Ayarları", font=(APP_FONT[0], 16, "bold")).grid(row=0, column=0, columnspan=5, padx=10, pady=(5,10), sticky="w")
        
        ctk.CTkLabel(settings_frame, text="Sınav Türü:").grid(row=1, column=0, padx=(10,5), pady=5, sticky="w")
        ctk.CTkComboBox(settings_frame, variable=self.analysis_exam_type_var, values=["Tümü", "TYT", "AYT"], command=lambda _: self.render_general_analysis_tab()).grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        ctk.CTkLabel(settings_frame, text="Yanlış Konu Zaman Aralığı:").grid(row=1, column=2, padx=(20,5), pady=5, sticky="w")
        ctk.CTkComboBox(settings_frame, variable=self.analysis_time_filter_var, values=["Tüm Zamanlar", "Son 30 Gün", "Son 7 Gün"], command=lambda _: self.render_general_analysis_tab()).grid(row=1, column=3, padx=5, pady=5, sticky="ew")

        self.select_trials_button = ctk.CTkButton(settings_frame, text="", command=self.open_trial_selector_for_analysis)
        self.select_trials_button.grid(row=1, column=4, rowspan=2, padx=10, pady=5, sticky="ns")
        self.update_select_trials_button_text()

        all_subjects_for_filter = sorted(list(set(YKS_TOPICS['TYT'].keys()) | set(YKS_TOPICS['AYT'].keys())))
        graph_options = ["Toplam Net", "Doğru Sayısı", "Yanlış Sayısı", "Boş Sayısı"] + all_subjects_for_filter
        
        ctk.CTkLabel(settings_frame, text="Net Değişim Grafiği Verisi:").grid(row=2, column=0, padx=(10,5), pady=5, sticky="w")
        ctk.CTkComboBox(settings_frame, variable=self.analysis_graph_var, values=graph_options, command=lambda _: self.render_general_analysis_tab()).grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        ctk.CTkLabel(settings_frame, text="Yanlış Konu Ders Filtresi:").grid(row=2, column=2, padx=(20,5), pady=5, sticky="w")
        ctk.CTkComboBox(settings_frame, variable=self.analysis_wrong_subject_var, values=["Tüm Dersler"] + all_subjects_for_filter, command=lambda _: self.render_general_analysis_tab()).grid(row=2, column=3, padx=5, pady=5, sticky="ew")

        self.analysis_fig, self.analysis_ax = plt.subplots(figsize=(10, 4), dpi=100)
        self.analysis_canvas = FigureCanvasTkAgg(self.analysis_fig, master=main_analysis_frame)
        self.analysis_canvas.get_tk_widget().pack(fill="x", expand=True, padx=10, pady=10)
        self.analysis_fig.canvas.mpl_connect("motion_notify_event", self._on_graph_hover)
        self.analysis_fig.canvas.mpl_connect("button_press_event", self._on_graph_click)
        
        comparison_frame = ctk.CTkFrame(main_analysis_frame)
        comparison_frame.pack(fill="x", expand=True, padx=10, pady=10)
        comparison_frame.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(comparison_frame, text="Yayın Karşılaştırma Verisi:").grid(row=0, column=0, padx=10, pady=10)
        ctk.CTkComboBox(comparison_frame, variable=self.analysis_comparison_subject_var, values=["Toplam Net"] + all_subjects_for_filter, command=lambda _: self.render_general_analysis_tab()).grid(row=0, column=1, padx=10, pady=10, sticky="w")

        self.comparison_fig, self.comparison_ax = plt.subplots(figsize=(10, 4), dpi=100)
        self.comparison_canvas = FigureCanvasTkAgg(self.comparison_fig, master=comparison_frame)
        self.comparison_canvas.get_tk_widget().grid(row=1, column=0, columnspan=2, sticky="ew")

        ctk.CTkLabel(main_analysis_frame, text="En Çok Yanlış Yapılan Konular", font=(APP_FONT[0], 16, "bold")).pack(anchor="w", padx=10, pady=(20,5))
        self.wrong_summary_container = ctk.CTkFrame(main_analysis_frame)
        self.wrong_summary_container.pack(fill="x", expand=True, padx=10, pady=10)

    def _update_annot(self, line, ind):
        x, y = line.get_data()
        point_index = ind["ind"][0]
        self.annot.xy = (x[point_index], y[point_index])

        point_info = self.analysis_points[point_index]
        graph_data_key = self.analysis_graph_var.get()
        
        if graph_data_key in ["Doğru Sayısı", "Yanlış Sayısı", "Boş Sayısı"]:
            value_str = f"{graph_data_key}: {int(point_info['value'])}"
        else:
            value_str = f"Net: {point_info['value']:.2f}"
            
        text = (f"Deneme: {point_info['name']}\n"
                f"Tarih: {point_info['date'].strftime('%d.%m.%Y')}\n"
                f"{value_str}")
        self.annot.set_text(text)

        ax_width = self.analysis_ax.get_window_extent().width
        x_coord_display, _ = self.analysis_ax.transData.transform((x[point_index], y[point_index]))
        
        if x_coord_display > ax_width * 0.7:
            self.annot.xytext = (-130, 25)
        else:
            self.annot.xytext = (20, 25)
        
        if self.app.color_mode == 'dark':
            self.annot.get_bbox_patch().set_facecolor('#343638')
            self.annot.get_bbox_patch().set_edgecolor('#cce5ff')
            self.annot.set_color('#cce5ff')
        else:
            self.annot.get_bbox_patch().set_facecolor('#FFFFE0')
            self.annot.get_bbox_patch().set_edgecolor('black')
            self.annot.set_color('black')

    def _on_graph_hover(self, event):
        if event.inaxes == self.analysis_ax:
            for line in self.analysis_ax.get_lines():
                cont, ind = line.contains(event)
                if cont:
                    self._update_annot(line, ind)
                    self.annot.set_visible(True)
                    self.analysis_fig.canvas.draw_idle()
                    return
        
        if self.annot and self.annot.get_visible():
            self.annot.set_visible(False)
            self.analysis_fig.canvas.draw_idle()

    def _on_graph_click(self, event):
        if not event.dblclick or event.inaxes != self.analysis_ax:
            return

        for line in self.analysis_ax.get_lines():
            cont, ind = line.contains(event)
            if cont:
                point_index = ind["ind"][0]
                trial_id = self.analysis_points[point_index].get('id')
                if trial_id:
                    trial_data = next((t for t in self.app.trials if t['deneme_id'] == trial_id), None)
                    if trial_data:
                        self.open_trial_details_popup(trial_data)
                break
    
    def open_trial_details_popup(self, trial_data):
        popup = ctk.CTkToplevel(self)
        popup.title(f"Deneme Detayı: {trial_data.get('isim')}")
        popup.transient(self)
        popup.grab_set()
        self.app._center_toplevel(popup, 600, 500)

        scroll_frame = ctk.CTkScrollableFrame(popup)
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(scroll_frame, text=trial_data.get('isim'), font=(APP_FONT[0], 20, "bold")).pack(pady=(5,10), anchor="w", padx=10)
        
        summary_frame = ctk.CTkFrame(scroll_frame)
        summary_frame.pack(fill="x", padx=10, pady=(0,15))
        ctk.CTkLabel(summary_frame, text=f"Tarih: {trial_data.get('tarih')}", font=(APP_FONT[0], 14)).pack(side="left", padx=10)
        ctk.CTkLabel(summary_frame, text=f"Toplam Net: {trial_data.get('toplam_net', 0):.2f}", font=(APP_FONT[0], 16, "bold")).pack(side="left", padx=20)

        dersler_frame = ctk.CTkFrame(scroll_frame)
        dersler_frame.pack(fill="x", padx=10, pady=(0, 15))
        dersler_frame.grid_columnconfigure(list(range(5)), weight=1)
        
        for i, header in enumerate(["Ders", "Doğru", "Yanlış", "Boş", "Net"]):
            ctk.CTkLabel(dersler_frame, text=header, font=(APP_FONT[0], APP_FONT[1], "bold")).grid(row=0, column=i, pady=5)

        for i, (ders, sonuclar) in enumerate(trial_data.get('dersler', {}).items(), start=1):
            ctk.CTkLabel(dersler_frame, text=ders).grid(row=i, column=0, pady=3, sticky="w", padx=5)
            ctk.CTkLabel(dersler_frame, text=sonuclar.get('D', 0)).grid(row=i, column=1)
            ctk.CTkLabel(dersler_frame, text=sonuclar.get('Y', 0)).grid(row=i, column=2)
            ctk.CTkLabel(dersler_frame, text=sonuclar.get('B', 0)).grid(row=i, column=3)
            ctk.CTkLabel(dersler_frame, text=f"{sonuclar.get('Net', 0):.2f}", font=(APP_FONT[0], APP_FONT[1], "bold")).grid(row=i, column=4)

        yanlislar = trial_data.get('yanlis_analizi', [])
        if yanlislar:
            ctk.CTkLabel(scroll_frame, text="Bu Denemedeki Hataların", font=(APP_FONT[0], 16, "bold", "underline")).pack(pady=(10,5), anchor="w", padx=10)
            
            yanlislar_by_ders = {}
            for y in yanlislar:
                yanlislar_by_ders.setdefault(y['ders'], []).append(y['konu'])
            
            for ders, konular in yanlislar_by_ders.items():
                ctk.CTkLabel(scroll_frame, text=ders, font=(APP_FONT[0], APP_FONT[1], "bold")).pack(anchor="w", padx=20, pady=(5,0))
                for konu in konular:
                    ctk.CTkLabel(scroll_frame, text=f"• {konu}").pack(anchor="w", padx=40)

    def render_trials_list(self):
        for widget in self.trials_scroll_frame.winfo_children(): widget.destroy()
        if not self.app.trials:
            ctk.CTkLabel(self.trials_scroll_frame, text="Henüz deneme eklenmemiş.").pack(pady=20)
            return
            
        for trial in sorted(self.app.trials, key=lambda x: x.get('tarih', '0'), reverse=True):
            trial_text = f"{trial.get('isim', 'İsimsiz')}\n{trial.get('tarih', 'N/A')} - Net: {trial.get('toplam_net', 0):.2f}"
            btn = ctk.CTkButton(self.trials_scroll_frame, text=trial_text, command=lambda t_id=trial['deneme_id']: self.render_trial_details(t_id))
            btn.pack(fill="x", padx=5, pady=5)
            btn.bind("<Double-Button-1>", lambda e, t_id=trial['deneme_id']: self.open_edit_trial_window(t_id))
            
    def render_trial_details(self, trial_id):
        for widget in self.trial_detail_frame.winfo_children(): widget.destroy()
        trial = next((t for t in self.app.trials if t['deneme_id'] == trial_id), None)
        if not trial:
            self.clear_trial_details()
            return
        
        ctk.CTkLabel(self.trial_detail_frame, text=trial.get('isim'), font=(APP_FONT[0], 20, "bold")).pack(pady=(10,15), anchor="w", padx=10)
        
        summary_frame = ctk.CTkFrame(self.trial_detail_frame)
        summary_frame.pack(fill="x", padx=10, pady=(0,15))
        ctk.CTkLabel(summary_frame, text=f"Tarih: {trial.get('tarih')}", font=(APP_FONT[0], 14)).pack(side="left", padx=10)
        ctk.CTkLabel(summary_frame, text=f"Toplam Net: {trial.get('toplam_net', 0):.2f}", font=(APP_FONT[0], 16, "bold")).pack(side="left", padx=20)

        dersler_frame = ctk.CTkFrame(self.trial_detail_frame)
        dersler_frame.pack(fill="x", padx=10, pady=(0, 15))
        dersler_frame.grid_columnconfigure(list(range(5)), weight=1)
        
        for i, header in enumerate(["Ders", "Doğru", "Yanlış", "Boş", "Net"]):
            ctk.CTkLabel(dersler_frame, text=header, font=(APP_FONT[0], APP_FONT[1], "bold")).grid(row=0, column=i, pady=5)

        for i, (ders, sonuclar) in enumerate(trial.get('dersler', {}).items(), start=1):
            ctk.CTkLabel(dersler_frame, text=ders).grid(row=i, column=0, pady=3, sticky="w", padx=5)
            ctk.CTkLabel(dersler_frame, text=sonuclar.get('D', 0)).grid(row=i, column=1)
            ctk.CTkLabel(dersler_frame, text=sonuclar.get('Y', 0)).grid(row=i, column=2)
            ctk.CTkLabel(dersler_frame, text=sonuclar.get('B', 0)).grid(row=i, column=3)
            ctk.CTkLabel(dersler_frame, text=f"{sonuclar.get('Net', 0):.2f}", font=(APP_FONT[0], APP_FONT[1], "bold")).grid(row=i, column=4)

        yanlislar = trial.get('yanlis_analizi', [])
        if yanlislar:
            ctk.CTkLabel(self.trial_detail_frame, text="Bu Denemedeki Hataların", font=(APP_FONT[0], 16, "bold", "underline")).pack(pady=(10,5), anchor="w", padx=10)
            
            expected_desc = f"'{trial.get('isim')}' denemesindeki yanlıştan otomatik oluşturuldu."
            added_tasks_for_this_trial = {
                (task['subject'], task['topic'])
                for task in self.app.tasks
                if task.get('description') == expected_desc
            }

            yanlislar_by_ders = {}
            for y in yanlislar:
                yanlislar_by_ders.setdefault(y['ders'], []).append(y['konu'])
            
            for ders, konular in yanlislar_by_ders.items():
                ctk.CTkLabel(self.trial_detail_frame, text=ders, font=(APP_FONT[0], APP_FONT[1], "bold")).pack(anchor="w", padx=20, pady=(5,0))
                for konu in konular:
                    is_task_added = (ders, konu) in added_tasks_for_this_trial
                    display_text = f"• {konu}"
                    if is_task_added:
                        display_text += "  [✅ Göreve Eklendi]"
                    
                    label = ctk.CTkLabel(self.trial_detail_frame, text=display_text)
                    if is_task_added:
                        label.configure(text_color=("#3E8E41", "#6CCB5F"))
                    
                    label.pack(anchor="w", padx=40)

    def render_general_analysis_tab(self):
        if not self.analysis_canvas or not self.comparison_canvas: return

        exam_filter = self.analysis_exam_type_var.get()
        base_filtered_trials = [t for t in self.app.trials 
                                if (exam_filter == "Tümü" or t.get('tur', '').startswith(exam_filter))
                                and t['deneme_id'] in self.selected_trial_ids_for_analysis]
        
        self.update_analysis_graph(base_filtered_trials)
        self.update_publisher_comparison_graph(base_filtered_trials)

        time_filter = self.analysis_time_filter_var.get()
        final_filtered_trials = base_filtered_trials
        if time_filter != "Tüm Zamanlar":
            days_to_subtract = 30 if time_filter == "Son 30 Gün" else 7
            start_date = datetime.date.today() - timedelta(days=days_to_subtract)
            final_filtered_trials = [
                t for t in base_filtered_trials 
                if datetime.datetime.strptime(t['tarih'], DATE_FORMAT).date() >= start_date
            ]
        self.update_wrong_topic_summary(final_filtered_trials)

    def update_analysis_graph(self, trials_data):
        self.analysis_ax.clear()
        self.analysis_points.clear()

        graph_data_key = self.analysis_graph_var.get()
        
        for trial in sorted(trials_data, key=lambda x: x.get('tarih', '0')):
            try:
                date = datetime.datetime.strptime(trial['tarih'], DATE_FORMAT).date()
                value_to_plot = None

                if graph_data_key == "Toplam Net":
                    value_to_plot = trial.get('toplam_net', 0)
                elif graph_data_key in ["Doğru Sayısı", "Yanlış Sayısı", "Boş Sayısı"]:
                    key_to_sum = {'Doğru Sayısı': 'D', 'Yanlış Sayısı': 'Y', 'Boş Sayısı': 'B'}[graph_data_key]
                    total_count = sum(ders.get(key_to_sum, 0) for ders in trial.get('dersler', {}).values())
                    value_to_plot = total_count
                else: 
                    value_to_plot = trial.get('dersler', {}).get(graph_data_key, {}).get('Net')
                
                if value_to_plot is not None:
                    self.analysis_points.append({'date': date, 'value': value_to_plot, 'name': trial.get('isim', 'İsimsiz'), 'id': trial['deneme_id']})
            except (ValueError, KeyError):
                continue
        
        if len(self.analysis_points) >= 1:
            x_values = range(len(self.analysis_points))
            y_values = [p['value'] for p in self.analysis_points]
            
            line_color = '#3a7ebf' if self.app.color_mode == "light" else '#1f6aa5'
            fill_color = '#cce5ff' if self.app.color_mode == "light" else '#1f538d'
            
            self.analysis_ax.plot(x_values, y_values, marker='o', linestyle='-', color=line_color, 
                                  linewidth=2.5, markersize=8, markerfacecolor='white', label=graph_data_key)
            self.analysis_ax.fill_between(x_values, y_values, alpha=0.3, color=fill_color, interpolate=True)
            
            self.analysis_ax.set_xticks([]) 
            self.analysis_ax.spines['right'].set_visible(False)
            self.analysis_ax.spines['top'].set_visible(False)   
        else:
            self.analysis_ax.text(0.5, 0.5, f"'{graph_data_key}' grafiği için en az 1 deneme verisi gereklidir.",
                                  ha="center", va="center", transform=self.analysis_ax.transAxes, fontsize=12)

        self.analysis_ax.set_title(f"'{graph_data_key}' Değişim Grafiği", fontsize=14, weight='bold')
        self.analysis_ax.set_ylabel(graph_data_key, fontsize=12)
        
        if self.analysis_points:
            min_val = min(p['value'] for p in self.analysis_points) if self.analysis_points else 0
            max_val = max(p['value'] for p in self.analysis_points) if self.analysis_points else 10
            padding = (max_val - min_val) * 0.1 if max_val > min_val else 5
            self.analysis_ax.set_ylim(max(0, min_val - padding - 5), max_val + padding + 5)
        
        self.annot = self.analysis_ax.annotate("", xy=(0,0), xytext=(20,20),
            textcoords="offset points",
            bbox=dict(boxstyle="round", fc="w", alpha=0.9),
            arrowprops=dict(arrowstyle="->"))
        self.annot.set_visible(False)

        self.analysis_fig.tight_layout()
        self.analysis_canvas.draw()

    def update_publisher_comparison_graph(self, trials_data):
        self.comparison_ax.clear()
        
        subject_to_compare = self.analysis_comparison_subject_var.get()
        publisher_data = {}

        for trial in trials_data:
            isim = trial.get("isim")
            if not isim: continue
            
            publisher = isim.split()[0] 
            
            if publisher not in publisher_data:
                publisher_data[publisher] = {}

            if subject_to_compare == "Toplam Net":
                net = trial.get("toplam_net")
                if net is not None:
                    publisher_data[publisher].setdefault("Toplam Net", []).append(net)
            else:
                net = trial.get("dersler", {}).get(subject_to_compare, {}).get("Net")
                if net is not None:
                    publisher_data[publisher].setdefault(subject_to_compare, []).append(net)
        
        avg_data = {}
        for publisher, subjects in publisher_data.items():
            if subject_to_compare in subjects and subjects[subject_to_compare]:
                avg = sum(subjects[subject_to_compare]) / len(subjects[subject_to_compare])
                avg_data[publisher] = avg
        
        if not avg_data or len(avg_data) < 2:
            self.comparison_ax.text(0.5, 0.5, f"'{subject_to_compare}' karşılaştırması için\nen az 2 farklı yayından deneme verisi gereklidir.",
                                    ha="center", va="center", transform=self.comparison_ax.transAxes, fontsize=12)
        else:
            publishers = list(avg_data.keys())
            avg_nets = list(avg_data.values())
            
            bars = self.comparison_ax.bar(publishers, avg_nets, color='#3a7ebf')
            self.comparison_ax.set_title(f"Yayınlara Göre '{subject_to_compare}' Net Ortalamaları", fontsize=14, weight='bold')
            self.comparison_ax.set_ylabel("Ortalama Net")
            self.comparison_ax.bar_label(bars, fmt='%.2f')

        self.comparison_fig.tight_layout()
        self.comparison_canvas.draw()

    def update_wrong_topic_summary(self, trials_data):
        for widget in self.wrong_summary_container.winfo_children():
            widget.destroy()

        ders_filter = self.analysis_wrong_subject_var.get()
        all_wrongs = [f"{w['ders']} - {w['konu']}" for t in trials_data for w in t.get('yanlis_analizi', []) if ders_filter == "Tüm Dersler" or w.get('ders') == ders_filter]

        if not all_wrongs:
            ctk.CTkLabel(self.wrong_summary_container, text="Filtreye uygun yanlış konu bulunamadı.", font=(APP_FONT[0], 14)).pack(pady=20)
            return
            
        for i, (konu, sayi) in enumerate(Counter(all_wrongs).most_common(15)):
            row_frame = ctk.CTkFrame(self.wrong_summary_container, fg_color="transparent")
            row_frame.pack(fill="x", padx=10, pady=2)
            
            is_studied = konu in self.app.studied_wrong_topics
            check_var = ctk.BooleanVar(value=is_studied)
            
            label_font = ctk.CTkFont(family=APP_FONT[0], size=APP_FONT[1], overstrike=is_studied)
            label = ctk.CTkLabel(row_frame, text=f"{konu} ({sayi} kez)", font=label_font)
            
            checkbox = ctk.CTkCheckBox(row_frame, text="", variable=check_var, 
                                       command=lambda k=konu, lbl=label: self.toggle_studied_topic(k, lbl))
            checkbox.pack(side="left")
            label.pack(side="left")

    def toggle_studied_topic(self, topic_str, label):
        is_checked = topic_str in self.app.studied_wrong_topics
        if not is_checked:
            self.app.studied_wrong_topics.append(topic_str)
            label.configure(font=ctk.CTkFont(family=APP_FONT[0], size=APP_FONT[1], overstrike=True))
        else:
            self.app.studied_wrong_topics.remove(topic_str)
            label.configure(font=ctk.CTkFont(family=APP_FONT[0], size=APP_FONT[1], overstrike=False))

    def update_select_trials_button_text(self):
        total_trials = len(self.app.trials)
        selected_count = len(self.selected_trial_ids_for_analysis)
        self.select_trials_button.configure(text=f"Deneme Seç\n({selected_count}/{total_trials})")
        
    def open_trial_selector_for_analysis(self):
        selector_window = ctk.CTkToplevel(self)
        selector_window.title("Analiz Edilecek Denemeleri Seç")
        selector_window.transient(self)
        selector_window.grab_set()
        self.app._center_toplevel(selector_window, 500, 600)

        tab_view = ctk.CTkTabview(selector_window)
        tab_view.pack(fill="both", expand=True, padx=10, pady=10)
        tab_view.add("Genel Denemeler")
        tab_view.add("Branş Denemeleri")

        general_frame = ctk.CTkScrollableFrame(tab_view.tab("Genel Denemeler"), label_text="Genel Deneme Listesi")
        general_frame.pack(fill="both", expand=True)
        branch_frame = ctk.CTkScrollableFrame(tab_view.tab("Branş Denemeleri"), label_text="Branş Denemesi Listesi")
        branch_frame.pack(fill="both", expand=True)

        self.analysis_trial_vars.clear()
        
        has_general = False
        has_branch = False
        
        for trial in sorted(self.app.trials, key=lambda x: x.get('tarih', '0'), reverse=True):
            var = ctk.BooleanVar(value=(trial['deneme_id'] in self.selected_trial_ids_for_analysis))
            self.analysis_trial_vars[trial['deneme_id']] = var
            
            text = f"{trial['tarih']} - {trial['isim']}"
            if trial.get("sub_tur"):
                text += f" ({trial['sub_tur']})"

            parent_frame = branch_frame if trial.get("sub_tur") else general_frame
            if trial.get("sub_tur"): has_branch = True
            else: has_general = True
                
            cb = ctk.CTkCheckBox(parent_frame, text=text, variable=var)
            cb.pack(anchor="w", padx=10, pady=5)

        if not has_general: ctk.CTkLabel(general_frame, text="Kayıtlı genel deneme bulunamadı.").pack(pady=20, padx=10)
        if not has_branch: ctk.CTkLabel(branch_frame, text="Kayıtlı branş denemesi bulunamadı.").pack(pady=20, padx=10)
            
        def save_selection():
            self.selected_trial_ids_for_analysis = {trial_id for trial_id, var in self.analysis_trial_vars.items() if var.get()}
            self.update_select_trials_button_text()
            self.render_general_analysis_tab()
            selector_window.destroy()
        
        save_button = ctk.CTkButton(selector_window, text="Kaydet ve Analizi Güncelle", command=save_selection)
        save_button.pack(pady=15, padx=15, fill="x")

    def open_add_general_trial_window(self):
        self.open_trial_form_window(form_mode='general')

    def open_add_branch_trial_window(self):
        self.open_trial_form_window(form_mode='branch')
    
    def open_edit_trial_window(self, trial_id):
        self.open_trial_form_window(trial_id_to_edit=trial_id)
        
    def open_trial_form_window(self, trial_id_to_edit=None, form_mode=None):
        is_edit_mode = trial_id_to_edit is not None
        trial_to_edit = next((t for t in self.app.trials if t['deneme_id'] == trial_id_to_edit), {}) if is_edit_mode else {}

        window = ctk.CTkToplevel(self)
        window.title("Denemeyi Düzenle" if is_edit_mode else "Yeni Deneme Ekle")
        window.transient(self); window.grab_set()
        self.app._center_toplevel(window, 800, 700)

        main_content_frame = ctk.CTkScrollableFrame(window, label_text="Deneme Bilgileri")
        main_content_frame.pack(fill="both", expand=True)

        form_data = self._create_trial_form_widgets(main_content_frame, trial_to_edit, is_edit_mode, form_mode)
        
        self._setup_trial_form_logic(form_data, trial_to_edit)
        
        buttons_frame = ctk.CTkFrame(window)
        buttons_frame.pack(fill="x", padx=20, pady=(10, 20))
        
        save_command = lambda: self._save_trial_data(form_data, trial_to_edit, is_edit_mode, window)
        ctk.CTkButton(buttons_frame, text="Kaydet" if not is_edit_mode else "Değişiklikleri Kaydet", command=save_command, height=40).pack(side="left", expand=True, padx=5)

        if is_edit_mode:
            delete_command = lambda: self._delete_trial_data(trial_to_edit, window)
            ctk.CTkButton(buttons_frame, text="Denemeyi Sil", command=delete_command, height=40, fg_color="#D32F2F", hover_color="#B71C1C").pack(side="left", expand=True, padx=5)

    def _create_trial_form_widgets(self, parent, trial_data, is_edit_mode, form_mode):
        form_frame = ctk.CTkFrame(parent); form_frame.pack(fill="x", padx=10, pady=10)
        form_frame.grid_columnconfigure(1, weight=1)

        name_entry = ctk.CTkEntry(form_frame, placeholder_text="Örn: 3D TYT Simülasyon #1"); name_entry.insert(0, trial_data.get("isim", "")); name_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        date_entry = ctk.CTkEntry(form_frame, placeholder_text="YYYY-AA-GG"); date_entry.insert(0, trial_data.get("tarih", datetime.date.today().strftime(DATE_FORMAT))); date_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        if is_edit_mode:
            tur = trial_data.get("tur", "TYT")
            type_string = f"{tur} Branş" if trial_data.get("sub_tur") else f"{tur} (GENEL)" if tur == "TYT" else "AYT (SAYISAL)"
            type_var = ctk.StringVar(value=type_string); type_menu_values = [type_string]
        elif form_mode == 'general':
            type_menu_values = ["TYT (GENEL)", "AYT (SAYISAL)"]; type_var = ctk.StringVar(value=type_menu_values[0])
        else: # branch
            type_menu_values = ["TYT Branş", "AYT Branş (Sayısal)"]; type_var = ctk.StringVar(value=type_menu_values[0])

        type_menu = ctk.CTkComboBox(form_frame, values=type_menu_values, variable=type_var, state="disabled" if is_edit_mode else "readonly"); type_menu.grid(row=2, column=1, sticky="ew", padx=10, pady=5)
        
        sub_type_var = ctk.StringVar(value=trial_data.get("sub_tur", ""));
        sub_type_menu = ctk.CTkComboBox(form_frame, variable=sub_type_var, state="disabled" if is_edit_mode else "readonly"); sub_type_menu.grid(row=3, column=1, sticky="ew", padx=10, pady=5)
        
        ctk.CTkLabel(form_frame, text="Deneme Adı:").grid(row=0, column=0, sticky="w", padx=10, pady=5); ctk.CTkLabel(form_frame, text="Tarih:").grid(row=1, column=0, sticky="w", padx=10, pady=5)
        ctk.CTkLabel(form_frame, text="Deneme Türü:").grid(row=2, column=0, sticky="w", padx=10, pady=5); sub_type_label = ctk.CTkLabel(form_frame, text="Branş Seçimi:"); sub_type_label.grid(row=3, column=0, sticky="w", padx=10, pady=5)

        results_frame = ctk.CTkFrame(parent); results_frame.pack(fill="both", expand=True, padx=10, pady=10); results_frame.grid_columnconfigure(list(range(5)), weight=1)
        
        wrong_analysis_frame = ctk.CTkFrame(parent); wrong_analysis_frame.pack(fill="x", padx=10, pady=10)
        wrong_analysis_frame.grid_columnconfigure(3, weight=1)
        ctk.CTkLabel(wrong_analysis_frame, text="Yanlış Yapılan Konular:", font=(APP_FONT[0], APP_FONT[1], "bold")).grid(row=0, column=0, columnspan=4, sticky="w", padx=10, pady=(5,0))
        ders_var = ctk.StringVar(); konu_var = ctk.StringVar()
        ders_menu = ctk.CTkComboBox(wrong_analysis_frame, variable=ders_var, state="readonly"); ders_menu.grid(row=1, column=0, padx=(10,5), pady=5)
        konu_menu = ctk.CTkComboBox(wrong_analysis_frame, variable=konu_var, state="disabled", width=200); konu_menu.grid(row=1, column=1, padx=5, pady=5)
        
        added_wrongs = trial_data.get("yanlis_analizi", []).copy()
        textbox = ctk.CTkTextbox(wrong_analysis_frame, height=80, state="disabled"); textbox.grid(row=0, column=3, rowspan=2, sticky="nsew", padx=10, pady=5)
        
        buttons_sub_frame = ctk.CTkFrame(wrong_analysis_frame, fg_color="transparent"); buttons_sub_frame.grid(row=1, column=2, padx=5, pady=5, sticky="w")
        
        return {
            "name_entry": name_entry, "date_entry": date_entry, "type_var": type_var, "sub_type_var": sub_type_var,
            "sub_type_menu": sub_type_menu, "sub_type_label": sub_type_label, "results_frame": results_frame,
            "ders_entries": {}, "ders_var": ders_var, "konu_var": konu_var, "ders_menu": ders_menu, "konu_menu": konu_menu,
            "added_wrongs": added_wrongs, "wrong_textbox": textbox, "wrong_buttons_frame": buttons_sub_frame
        }
    
    def _setup_trial_form_logic(self, form_data, trial_data):
        vcmd = (self.winfo_toplevel().register(self.app.views['planner']._validate_numeric_input), '%P')
        
        def update_net_for_ders(ders_name):
            try:
                d = int(form_data['ders_entries'][ders_name]['d_var'].get() or 0)
                y = int(form_data['ders_entries'][ders_name]['y_var'].get() or 0)
                soru_sayisi = form_data['ders_entries'][ders_name]['soru_sayisi']
                b_label, net_label = form_data['ders_entries'][ders_name]['b_label'], form_data['ders_entries'][ders_name]['net_label']
                
                if d + y > soru_sayisi:
                    b_label.configure(text="HATA!", text_color="red"); net_label.configure(text="-")
                    return
                
                b = soru_sayisi - (d + y)
                net = d - (y / 4.0)
                b_label.configure(text=str(b), text_color=ctk.ThemeManager.theme["CTkLabel"]["text_color"])
                net_label.configure(text=f"{net:.2f}")
            except (ValueError, TypeError, KeyError): pass
        
        def setup_ders_entries(exam_type_str, sub_type=None):
            for w in form_data['results_frame'].winfo_children(): w.destroy()
            form_data['ders_entries'].clear()
            
            ders_listesi = {}
            if exam_type_str == "TYT (GENEL)": ders_listesi = TYT_SORU_SAYILARI
            elif exam_type_str == "AYT (SAYISAL)": ders_listesi = AYT_SAYISAL_SORU_SAYILARI
            elif "Branş" in exam_type_str:
                base_type = "TYT" if "TYT" in exam_type_str else "AYT"
                if sub_type == "Fen Bilimleri": 
                    ders_listesi = {"Fizik": 7, "Kimya": 7, "Biyoloji": 6} if base_type == "TYT" else {"Fizik": 14, "Kimya": 13, "Biyoloji": 13}
                elif sub_type == "Sosyal Bilimler" and base_type == "TYT": 
                    ders_listesi = {"Tarih": 5, "Coğrafya": 5, "Felsefe": 5, "Din Kültürü ve Ahlak Bilgisi": 5}
                elif sub_type: 
                    ders_listesi = {sub_type: BRANS_SORU_SAYILARI.get(f"{base_type} {sub_type}", 0)}

            for i, h in enumerate(["Ders", "Doğru", "Yanlış", "Boş", "Net"]): 
                ctk.CTkLabel(form_data['results_frame'], text=h, font=(APP_FONT[0], APP_FONT[1], "bold")).grid(row=0, column=i, pady=5)
            
            for i, (ders, soru_sayisi) in enumerate(ders_listesi.items(), start=1):
                d_var, y_var = ctk.StringVar(), ctk.StringVar()
                if ders in trial_data.get("dersler", {}):
                    d_var.set(str(trial_data["dersler"][ders].get("D", ""))); y_var.set(str(trial_data["dersler"][ders].get("Y", "")))
                
                ctk.CTkLabel(form_data['results_frame'], text=ders).grid(row=i, column=0, sticky="w", padx=5)
                d_entry = ctk.CTkEntry(form_data['results_frame'], width=70, textvariable=d_var, validate="key", validatecommand=vcmd); d_entry.grid(row=i, column=1, padx=5)
                y_entry = ctk.CTkEntry(form_data['results_frame'], width=70, textvariable=y_var, validate="key", validatecommand=vcmd); y_entry.grid(row=i, column=2, padx=5)
                b_label = ctk.CTkLabel(form_data['results_frame'], text="-"); b_label.grid(row=i, column=3)
                net_label = ctk.CTkLabel(form_data['results_frame'], text="-", font=(APP_FONT[0], APP_FONT[1], "bold")); net_label.grid(row=i, column=4)
                form_data['ders_entries'][ders] = {'d_var': d_var, 'y_var': y_var, 'b_label': b_label, 'net_label': net_label, 'soru_sayisi': soru_sayisi}
                d_var.trace_add("write", lambda n, i, m, dn=ders: update_net_for_ders(dn))
                y_var.trace_add("write", lambda n, i, m, dn=ders: update_net_for_ders(dn))
                update_net_for_ders(ders)
            update_menus_for_wrong_analysis()

        def on_trial_type_change(selected_type):
            if "Branş" in selected_type:
                form_data['sub_type_label'].grid(); form_data['sub_type_menu'].grid()
                options = TYT_BRANS_DERSLERI if selected_type == "TYT Branş" else AYT_SAYISAL_BRANS_DERSLERI
                form_data['sub_type_menu'].configure(values=options)
                if form_data['sub_type_var'].get() not in options: form_data['sub_type_var'].set(options[0])
            else:
                form_data['sub_type_label'].grid_remove(); form_data['sub_type_menu'].grid_remove(); form_data['sub_type_var'].set("")
            setup_ders_entries(selected_type, form_data['sub_type_var'].get())

        def update_konu_menu(selected_ders):
            if selected_ders:
                exam_type_key = form_data['type_var'].get().split(" ")[0]
                konular = YKS_TOPICS.get(exam_type_key,{}).get(selected_ders,[])
                form_data['konu_menu'].configure(values=konular, state="readonly")
                if konular: form_data['konu_var'].set(konular[0])
                else: form_data['konu_var'].set("")
            else:
                form_data['konu_menu'].configure(values=[], state="disabled"); form_data['konu_var'].set("")
                
        def update_menus_for_wrong_analysis(*args):
            dersler = list(form_data['ders_entries'].keys())
            form_data['ders_menu'].configure(values=dersler if dersler else [""])
            if dersler:
                current_ders = form_data['ders_var'].get()
                if current_ders not in dersler: form_data['ders_var'].set(dersler[0])
                else: update_konu_menu(current_ders)
            else: 
                form_data['ders_var'].set(""); update_konu_menu("")
        
        form_data['type_var'].trace_add("write", lambda n,i,m: on_trial_type_change(form_data['type_var'].get()))
        form_data['sub_type_var'].trace_add("write", lambda n,i,m: setup_ders_entries(form_data['type_var'].get(), form_data['sub_type_var'].get()))
        form_data['ders_var'].trace_add("write", lambda n,i,m: update_konu_menu(form_data['ders_var'].get()))
        
        def update_wrong_textbox():
            form_data['wrong_textbox'].configure(state="normal"); form_data['wrong_textbox'].delete("1.0", "end")
            form_data['wrong_textbox'].insert("1.0", "\n".join([f"• {w['ders']} - {w['konu']}" for w in form_data['added_wrongs']])); form_data['wrong_textbox'].configure(state="disabled")
        def add_wrong():
            ders, konu = form_data['ders_var'].get(), form_data['konu_var'].get()
            if ders and konu and {"ders": ders, "konu": konu} not in form_data['added_wrongs']:
                form_data['added_wrongs'].append({"ders": ders, "konu": konu}); update_wrong_textbox()
        def remove_last_wrong():
            if form_data['added_wrongs']: form_data['added_wrongs'].pop(); update_wrong_textbox()
        
        ctk.CTkButton(form_data['wrong_buttons_frame'], text="Ekle", width=50, command=add_wrong).pack(side="left")
        ctk.CTkButton(form_data['wrong_buttons_frame'], text="Geri Al", width=60, command=remove_last_wrong).pack(side="left", padx=(5,0))
        
        on_trial_type_change(form_data['type_var'].get())
        update_wrong_textbox()

    def _save_trial_data(self, form_data, trial_to_edit, is_edit_mode, window):
        is_new = not is_edit_mode
        trial_id = trial_to_edit.get("deneme_id") if is_edit_mode else self.app.trial_id_counter + 1
        trial = {"deneme_id": trial_id}
        
        try:
            datetime.datetime.strptime(form_data['date_entry'].get(), DATE_FORMAT)
        except ValueError:
            return messagebox.showerror("Hata", f"Tarih formatı {DATE_FORMAT} şeklinde olmalıdır.", parent=window)

        trial.update({"isim": form_data['name_entry'].get(), "tarih": form_data['date_entry'].get(), "tur": form_data['type_var'].get().split(" ")[0], "sub_tur": form_data['sub_type_var'].get()})
        if not trial["isim"] or not trial["tarih"]: return messagebox.showerror("Hata", "Deneme adı ve tarih boş bırakılamaz.", parent=window)
        
        ders_data, toplam_net = {}, 0
        for ders, data in form_data['ders_entries'].items():
            try:
                d, y = int(data['d_var'].get() or 0), int(data['y_var'].get() or 0)
                soru_sayisi = data['soru_sayisi']
                if d + y > soru_sayisi: return messagebox.showerror("Hata", f"'{ders}' dersinde Doğru+Yanlış ({d+y}), toplam soru sayısını ({soru_sayisi}) geçemez.", parent=window)
                b, net = soru_sayisi - (d + y), d - (y / 4.0)
                ders_data[ders], toplam_net = {"D": d, "Y": y, "B": b, "Net": net}, toplam_net + net
            except ValueError: return messagebox.showerror("Hata", f"'{ders}' dersi için lütfen sayısal değerler girin.", parent=window)
        
        trial.update({"dersler": ders_data, "toplam_net": toplam_net, "yanlis_analizi": form_data['added_wrongs']})
        
        if is_new:
            self.app.trial_id_counter += 1
            self.app.trials.append(trial)
            self.selected_trial_ids_for_analysis.add(trial['deneme_id'])
        else:
            self.app.trials = [trial if t['deneme_id'] == trial_id else t for t in self.app.trials]

        self.render_trials_list(); self.render_general_analysis_tab()
        self.update_select_trials_button_text()
        if is_edit_mode: self.render_trial_details(trial_id)
        window.destroy()
        
        if trial.get("yanlis_analizi"):
            if messagebox.askyesno(
                "Otomatik Tekrar Görevi",
                f"{len(trial['yanlis_analizi'])} adet yanlış konu belirlediniz.\n\n"
                "Bu konular için otomatik olarak 'Tekrar' görevi oluşturulsun mu?",
                parent=self
            ):
                self.open_auto_task_planner_window(trial["yanlis_analizi"], trial.get("tur"), trial.get("isim"))

    def _delete_trial_data(self, trial_to_delete, window):
        trial_id = trial_to_delete['deneme_id']
        if messagebox.askyesno("Deneme Sil", f"'{trial_to_delete['isim']}' denemesini silmek istediğinizden emin misiniz?", parent=window):
            self.app.trials = [t for t in self.app.trials if t['deneme_id'] != trial_id]
            self.selected_trial_ids_for_analysis.discard(trial_id)
            self.render_trials_list(); self.render_general_analysis_tab(); self.clear_trial_details()
            self.update_select_trials_button_text()
            window.destroy()

    def open_auto_task_planner_window(self, wrong_topics, exam_type, trial_name):
        window = ctk.CTkToplevel(self)
        window.title("Otomatik Görev Planlama")
        window.transient(self)
        window.grab_set()
        self.app._center_toplevel(window, 600, 680)

        ctk.CTkLabel(window, text="Planlanacak Yanlış Konular", font=(APP_FONT[0], 16, "bold")).pack(pady=(10, 5))
        
        topics_frame = ctk.CTkScrollableFrame(window, height=150)
        topics_frame.pack(fill="x", padx=15, pady=5)
        for topic in wrong_topics:
            ctk.CTkLabel(topics_frame, text=f"• {topic['ders']} - {topic['konu']}").pack(anchor="w", padx=10)

        ctk.CTkLabel(window, text="Görevleri Dağıtmak İstediğiniz Günleri Seçin", font=(APP_FONT[0], 16, "bold")).pack(pady=(15, 5))
        
        days_frame = ctk.CTkFrame(window, fg_color="transparent")
        days_frame.pack(pady=5, padx=15, fill="x")
        
        daily_task_counts = {}
        today = datetime.date.today()
        next_seven_days_str = [(today + timedelta(days=i)).strftime(DATE_FORMAT) for i in range(7)]

        for task in self.app.tasks:
            task_date = task.get("date")
            if task_date in next_seven_days_str:
                daily_task_counts.setdefault(task_date, {'regular': 0, 'repeat': 0})
                if task.get("tag") == "Tekrar (Deneme)":
                    daily_task_counts[task_date]['repeat'] += 1
                else:
                    daily_task_counts[task_date]['regular'] += 1

        day_vars = {}
        for i in range(7):
            current_day = today + timedelta(days=i)
            date_str = current_day.strftime(DATE_FORMAT)
            
            planner_view = self.app.views['planner']
            day_name_tr = planner_view.day_names_tr[planner_view.days[current_day.weekday()]]
            date_str_formatted = f" ({current_day.day} {planner_view.months_tr[current_day.month]})"
            
            counts = daily_task_counts.get(date_str, {})
            count_texts = []
            if counts.get('regular', 0) > 0: count_texts.append(f"{counts['regular']} görev")
            if counts.get('repeat', 0) > 0: count_texts.append(f"{counts['repeat']} tekrar")
            
            count_str = f"  -> ({', '.join(count_texts)})" if count_texts else ""
            
            var = ctk.BooleanVar()
            ctk.CTkCheckBox(days_frame, text=day_name_tr + date_str_formatted + count_str, variable=var).pack(anchor="w", padx=5, pady=4)
            day_vars[date_str] = var
            
        ctk.CTkLabel(window, text="Görevler seçtiğiniz günlere sırayla ve dengeli bir şekilde dağıtılacaktır.", 
                     font=(APP_FONT[0], 12, "italic"), wraplength=550).pack(pady=10)
        
        plan_button = ctk.CTkButton(window, text="Planla", height=40,
                                      command=lambda: self._create_tasks_from_planner(wrong_topics, exam_type, day_vars, window, trial_name))
        plan_button.pack(pady=15, padx=15, fill="x")

    def _create_tasks_from_planner(self, wrong_topics, exam_type, day_vars, planner_window, trial_name):
        selected_dates = sorted([date for date, var in day_vars.items() if var.get()])

        if not selected_dates:
            messagebox.showerror("Hata", "Lütfen en az bir gün seçin.", parent=planner_window)
            return

        day_index = 0
        for topic_info in wrong_topics:
            task_date = selected_dates[day_index % len(selected_dates)]
            self.app.task_id_counter += 1
            
            new_task = {
                "id": self.app.task_id_counter, "date": task_date, "exam_type": exam_type,
                "subject": topic_info['ders'], "topic": topic_info['konu'], "tag": "Tekrar (Deneme)",
                "source": "", "duration": "", "question_count": "",
                "description": f"'{trial_name}' denemesindeki yanlıştan otomatik oluşturuldu.",
                "completed": False
            }
            self.app.tasks.append(new_task)
            day_index += 1
            
        planner_window.destroy()
        self.app.views['planner'].render_tasks()
        self.app.views['planner'].render_overdue_tasks()
        messagebox.showinfo("Başarılı", f"{len(wrong_topics)} adet tekrar görevi başarıyla planınıza eklendi.", parent=self)
