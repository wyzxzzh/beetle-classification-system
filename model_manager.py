import joblib
import os
from datetime import datetime
import json


class ModelManager:
    def __init__(self, model_dir='models'):
        self.model_dir = model_dir
        self.model_metadata = {}

        if not os.path.exists(model_dir):
            os.makedirs(model_dir)

    def save_model(self, model, model_name, metrics, params=None):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        accuracy = metrics.get('准确率', 0)
        filename = f"{model_name.lower().replace(' ', '_')}_acc_{accuracy:.2f}_{timestamp}.joblib"
        filepath = os.path.join(self.model_dir, filename)

        joblib.dump(model, filepath)

        metadata = {
            'model_name': model_name,
            'filename': filename,
            'filepath': filepath,
            'saved_at': timestamp,
            'metrics': metrics,
            'params': params if params else {},
            'file_size': os.path.getsize(filepath)
        }

        self._save_metadata(metadata)

        return filepath, metadata

    def load_model(self, filepath):
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"模型文件不存在: {filepath}")

        model = joblib.load(filepath)
        metadata = self._load_metadata_by_filepath(filepath)

        return model, metadata

    def list_models(self):
        models = []
        if os.path.exists(self.model_dir):
            for filename in os.listdir(self.model_dir):
                if filename.endswith('.joblib'):
                    filepath = os.path.join(self.model_dir, filename)
                    metadata = self._load_metadata_by_filepath(filepath)
                    if metadata:
                        models.append(metadata)
                    else:
                        models.append({
                            'filename': filename,
                            'filepath': filepath,
                            'model_name': 'Unknown',
                            'saved_at': 'Unknown',
                            'metrics': {},
                            'file_size': os.path.getsize(filepath)
                        })
        return sorted(models, key=lambda x: x.get('saved_at', ''), reverse=True)

    def delete_model(self, filepath):
        if os.path.exists(filepath):
            os.remove(filepath)
            self._remove_metadata(filepath)
            return True
        return False

    def _save_metadata(self, metadata):
        metadata_file = os.path.join(self.model_dir, 'metadata.json')
        
        existing_metadata = {}
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r', encoding='utf-8') as f:
                existing_metadata = json.load(f)

        existing_metadata[metadata['filepath']] = metadata

        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(existing_metadata, f, indent=2, ensure_ascii=False)

    def _load_metadata_by_filepath(self, filepath):
        metadata_file = os.path.join(self.model_dir, 'metadata.json')
        
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata_dict = json.load(f)
                return metadata_dict.get(filepath)
        return None

    def _remove_metadata(self, filepath):
        metadata_file = os.path.join(self.model_dir, 'metadata.json')
        
        if os.path.exists(metadata_file):
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata_dict = json.load(f)
            
            if filepath in metadata_dict:
                del metadata_dict[filepath]
                
                with open(metadata_file, 'w', encoding='utf-8') as f:
                    json.dump(metadata_dict, f, indent=2, ensure_ascii=False)

    def export_model_info(self, filepath, export_format='txt'):
        model, metadata = self.load_model(filepath)
        
        if export_format == 'txt':
            info = f"""
模型信息
{'='*50}
模型名称: {metadata.get('model_name', 'Unknown')}
文件名: {metadata.get('filename', 'Unknown')}
保存时间: {metadata.get('saved_at', 'Unknown')}
文件大小: {metadata.get('file_size', 0)} bytes

评估指标
{'='*50}
"""
            for metric_name, value in metadata.get('metrics', {}).items():
                info += f"{metric_name}: {value:.4f}\n"

            info += f"""
模型参数
{'='*50}
"""
            for param_name, value in metadata.get('params', {}).items():
                info += f"{param_name}: {value}\n"

            return info
        elif export_format == 'json':
            return json.dumps(metadata, indent=2, ensure_ascii=False)
        else:
            raise ValueError(f"不支持的导出格式: {export_format}")
