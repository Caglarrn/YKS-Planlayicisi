# data_manager.py
import json
import os

class DataManager:
    def __init__(self, tasks_file, topics_file, trials_file, studied_file, config_file):
        self.files = {
            'tasks': tasks_file,
            'topics': topics_file,
            'trials': trials_file,
            'studied': studied_file,
            'config': config_file,
        }

    def load_data(self, key, is_dict=False):
        filename = self.files.get(key)
        if not filename:
            raise KeyError(f"'{key}' is not a valid data key.")
            
        default_value = {} if is_dict else []
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                return default_value if data is None else data
        except (FileNotFoundError, json.JSONDecodeError):
            return default_value

    def save_data(self, key, data):
        filename = self.files.get(key)
        if not filename:
            raise KeyError(f"'{key}' is not a valid data key.")

        temp_filename = filename + ".tmp"
        try:
            with open(temp_filename, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            os.replace(temp_filename, filename)
        except Exception as e:
            print(f"Veri kaydedilirken hata oluştu: {e}")
            if os.path.exists(temp_filename):
                os.remove(temp_filename)

    def load_config(self):
        try:
            with open(self.files['config'], "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save_config(self, config_data):
        self.save_data('config', config_data)