# type: ignore
"""
Excel Processor - модуль для обработки Excel файлов в RAG системе
"""
import pandas as pd
from typing import List, Dict, Any, Optional, Union
import os
from haystack import Document
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# Условный импорт openpyxl
try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
    logger.info(f"openpyxl доступен, версия: {openpyxl.__version__}")
except ImportError:
    OPENPYXL_AVAILABLE = False
    logger.warning("openpyxl не установлен. Установите: pip install openpyxl")
    # Создаем заглушку для избежания ошибок
    class openpyxl:
        __version__ = "0.0.0"
        @staticmethod
        def load_workbook(*args, **kwargs):
            raise ImportError("openpyxl не установлен")

# Условный импорт xlrd
try:
    import xlrd
    XLRD_AVAILABLE = True
except ImportError:
    XLRD_AVAILABLE = False
    logger.warning("xlrd не установлен. Установите: pip install xlrd")
"""
Excel Processor - модуль для обработки Excel файлов в RAG системе
"""

import pandas as pd
import openpyxl
from typing import List, Dict, Any, Optional, Union
import os
from haystack import Document
import logging
import tempfile
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class ExcelProcessor:
    """Класс для обработки Excel файлов в контексте RAG системы"""
    
    def __init__(self, data_dir: str = "data"):
        self.supported_extensions = ['.xlsx', '.xls', '.xlsm', '.xlsb']
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
    
    def is_excel_file(self, file_path: Union[str, Path]) -> bool:
        """Проверяет, является ли файл Excel файлом"""
        file_path = Path(file_path)
        return file_path.suffix.lower() in self.supported_extensions
    
    def read_excel_to_documents(self, file_path: Union[str, Path], 
                               sheet_name: Optional[str] = None,
                               max_rows: Optional[int] = 100) -> List[Document]:
        """
        Читает Excel файл и преобразует в список документов Haystack
        
        Args:
            file_path: Путь к Excel файлу
            sheet_name: Имя листа (если None, читает все листы)
            max_rows: Максимальное количество строк для чтения на лист
        
        Returns:
            List[Document]: Список документов для RAG системы
        """
        documents = []
        file_path = Path(file_path)
        
        try:
            if not file_path.exists():
                logger.error(f"Файл не найден: {file_path}")
                return documents
            
            # Определяем движок в зависимости от расширения
            suffix = file_path.suffix.lower()
            
            if sheet_name:
                # Читаем конкретный лист
                try:
                    if suffix == '.xls':
                        df = pd.read_excel(file_path, sheet_name=sheet_name, engine='xlrd')
                    else:
                        df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl')
                    
                    if max_rows:
                        df = df.head(max_rows)
                    
                    docs = self._dataframe_to_documents(df, file_path.name, sheet_name)
                    documents.extend(docs)
                    logger.info(f"Загружено {len(docs)} документов из листа '{sheet_name}'")
                    
                except Exception as e:
                    logger.error(f"Ошибка при чтении листа {sheet_name}: {e}")
            
            else:
                # Читаем все листы
                if suffix == '.xls':
                    excel_file = pd.ExcelFile(file_path, engine='xlrd')
                else:
                    excel_file = pd.ExcelFile(file_path, engine='openpyxl')
                
                for sheet in excel_file.sheet_names:
                    try:
                        df = pd.read_excel(file_path, sheet_name=sheet)
                        if max_rows:
                            df = df.head(max_rows)
                        
                        docs = self._dataframe_to_documents(df, file_path.name, sheet)
                        documents.extend(docs)
                        
                        logger.info(f"Лист '{sheet}': {len(df)} строк → {len(docs)} документов")
                        
                    except Exception as e:
                        logger.error(f"Ошибка при чтении листа {sheet}: {e}")
                        continue
            
            logger.info(f"Всего создано {len(documents)} документов из {file_path.name}")
            
        except Exception as e:
            logger.error(f"Ошибка при обработке Excel файла {file_path}: {e}")
        
        return documents
    
    def _dataframe_to_documents(self, df: pd.DataFrame, 
                               filename: str, 
                               sheet_name: str) -> List[Document]:
        """Преобразует DataFrame в документы для RAG системы"""
        documents = []
        
        # 1. Документ с метаинформацией о листе
        sheet_info = f"Лист Excel: {sheet_name}\n"
        sheet_info += f"Файл: {filename}\n"
        sheet_info += f"Количество строк: {len(df)}\n"
        sheet_info += f"Количество столбцов: {len(df.columns)}\n"
        sheet_info += "Столбцы:\n"
        
        for i, col in enumerate(df.columns, 1):
            sheet_info += f"{i}. {col}\n"
        
        # Определяем типы данных столбцов
        sheet_info += "\nТипы данных столбцов:\n"
        for col in df.columns:
            dtype = str(df[col].dtype)
            sample = df[col].dropna().iloc[0] if not df[col].dropna().empty else "Нет данных"
            sheet_info += f"- {col}: {dtype} (пример: {sample})\n"
        
        documents.append(Document(
            content=sheet_info,
            meta={
                "source": "excel_metadata",
                "file": filename,
                "sheet": sheet_name,
                "type": "metadata",
                "rows": len(df),
                "columns": len(df.columns)
            }
        ))
        
        # 2. Документ со структурой данных (первые 5 строк)
        if len(df) > 0:
            structure_info = f"Структура данных листа '{sheet_name}':\n\n"
            structure_info += "Первые 5 строк данных:\n\n"
            
            for idx, row in df.head(5).iterrows():
                structure_info += f"Строка {idx + 1}:\n"
                for col in df.columns:
                    value = row[col]
                    if pd.notna(value):
                        structure_info += f"  {col}: {value}\n"
                structure_info += "\n"
            
            documents.append(Document(
                content=structure_info,
                meta={
                    "source": "excel_structure",
                    "file": filename,
                    "sheet": sheet_name,
                    "type": "structure"
                }
            ))
        
        # 3. Документы с агрегированными данными (по группам)
        # Группируем по 5 строк для уменьшения количества документов
        batch_size = 5
        for i in range(0, len(df), batch_size):
            batch_df = df.iloc[i:i+batch_size]
            batch_content = f"Данные из листа '{sheet_name}', строки {i+1}-{i+len(batch_df)}:\n\n"
            
            for idx, row in batch_df.iterrows():
                batch_content += f"Строка {idx + 1}:\n"
                for col in df.columns:
                    value = row[col]
                    if pd.notna(value):
                        batch_content += f"  {col}: {value}\n"
                batch_content += "\n"
            
            documents.append(Document(
                content=batch_content,
                meta={
                    "source": "excel_data",
                    "file": filename,
                    "sheet": sheet_name,
                    "type": "batch_data",
                    "start_row": i + 1,
                    "end_row": i + len(batch_df)
                }
            ))
        
        # 4. Документ с аналитической информацией (если есть числовые данные)
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            analysis_info = f"Аналитическая информация по листу '{sheet_name}':\n\n"
            
            for col in numeric_cols:
                analysis_info += f"Колонка '{col}':\n"
                analysis_info += f"  Минимум: {df[col].min():.2f}\n"
                analysis_info += f"  Максимум: {df[col].max():.2f}\n"
                analysis_info += f"  Среднее: {df[col].mean():.2f}\n"
                analysis_info += f"  Сумма: {df[col].sum():.2f}\n\n"
            
            documents.append(Document(
                content=analysis_info,
                meta={
                    "source": "excel_analysis",
                    "file": filename,
                    "sheet": sheet_name,
                    "type": "analysis"
                }
            ))
        
        return documents
    
    def extract_excel_context(self, question: str, 
                            file_path: Optional[Union[str, Path]] = None) -> str:
        """
        Извлекает релевантный контекст из Excel файлов на основе вопроса
        
        Args:
            question: Вопрос пользователя
            file_path: Путь к конкретному файлу (опционально)
        
        Returns:
            str: Контекст для RAG системы
        """
        context_parts = []
        
        # Анализ вопроса для определения что нужно
        question_lower = question.lower()
        
        # Проверяем, упоминается ли конкретный файл
        target_files = []
        if file_path:
            target_files.append(Path(file_path))
        else:
            # Ищем все Excel файлы в data директории
            for ext in self.supported_extensions:
                target_files.extend(list(self.data_dir.glob(f"*{ext}")))
        
        if not target_files:
            return "Excel файлы не найдены в директории data."
        
        for excel_file in target_files:
            if not excel_file.exists():
                continue
            
            file_info = f"Файл: {excel_file.name}\n"
            
            # Определяем тип запроса
            if any(word in question_lower for word in ["структур", "колонк", "столбц", "поля"]):
                # Запрос о структуре
                try:
                    if excel_file.suffix == '.xls':
                        excel_data = pd.ExcelFile(excel_file, engine='xlrd')
                    else:
                        excel_data = pd.ExcelFile(excel_file, engine='openpyxl')
                    
                    for sheet in excel_data.sheet_names:
                        df = pd.read_excel(excel_file, sheet_name=sheet, nrows=1)
                        file_info += f"  Лист '{sheet}': {len(df.columns)} столбцов\n"
                        file_info += f"    Столбцы: {', '.join(df.columns.tolist())}\n"
                    
                    context_parts.append(file_info)
                    
                except Exception as e:
                    logger.error(f"Ошибка при анализе структуры {excel_file}: {e}")
            
            elif any(word in question_lower for word in ["данн", "информац", "содерж"]):
                # Запрос о содержимом
                try:
                    if excel_file.suffix == '.xls':
                        excel_data = pd.ExcelFile(excel_file, engine='xlrd')
                    else:
                        excel_data = pd.ExcelFile(excel_file, engine='openpyxl')
                    
                    for sheet in excel_data.sheet_names[:2]:  # Ограничиваем первыми 2 листами
                        df = pd.read_excel(excel_file, sheet_name=sheet, nrows=3)
                        file_info += f"\n  Лист '{sheet}' (первые 3 строки):\n"
                        
                        for idx, row in df.iterrows():
                            file_info += f"    Строка {idx+1}: "
                            values = [f"{col}={row[col]}" for col in df.columns if pd.notna(row[col])]
                            file_info += "; ".join(values[:3])  # Ограничиваем 3 значениями
                            if len(values) > 3:
                                file_info += "..."
                            file_info += "\n"
                    
                    context_parts.append(file_info)
                    
                except Exception as e:
                    logger.error(f"Ошибка при чтении данных {excel_file}: {e}")
            
            elif any(word in question_lower for word in ["поиск", "найди", "ищи"]):
                # Поисковый запрос
                search_terms = []
                for word in question_lower.split():
                    if word not in ["поиск", "найди", "ищи", "в", "файле", "excel", "таблице"]:
                        search_terms.append(word)
                
                if search_terms:
                    search_query = " ".join(search_terms)
                    results = self._search_in_excel(excel_file, search_query)
                    
                    if results:
                        file_info += f"  Результаты поиска '{search_query}':\n"
                        for result in results[:3]:  # Ограничиваем 3 результатами
                            file_info += f"    Лист '{result['sheet']}', строка {result['row']}: "
                            file_info += f"{result['match']}\n"
                        
                        context_parts.append(file_info)
            
            else:
                # Общая информация о файле
                try:
                    file_size = excel_file.stat().st_size / 1024
                    
                    if excel_file.suffix == '.xls':
                        excel_data = pd.ExcelFile(excel_file, engine='xlrd')
                    else:
                        excel_data = pd.ExcelFile(excel_file, engine='openpyxl')
                    
                    file_info += f"  Размер: {file_size:.1f} KB\n"
                    file_info += f"  Листов: {len(excel_data.sheet_names)}\n"
                    file_info += f"  Имена листов: {', '.join(excel_data.sheet_names[:3])}"
                    if len(excel_data.sheet_names) > 3:
                        file_info += f"... (и еще {len(excel_data.sheet_names) - 3})"
                    
                    context_parts.append(file_info)
                    
                except Exception as e:
                    logger.error(f"Ошибка при получении информации о {excel_file}: {e}")
        
        if context_parts:
            return "\n\n".join(context_parts)
        else:
            return "Не удалось извлечь информацию из Excel файлов."
    
    def _search_in_excel(self, file_path: Path, query: str) -> List[Dict[str, Any]]:
        """Поиск текста в Excel файле"""
        results = []
        
        try:
            if file_path.suffix == '.xls':
                excel_file = pd.ExcelFile(file_path, engine='xlrd')
            else:
                excel_file = pd.ExcelFile(file_path, engine='openpyxl')
            
            for sheet in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet)
                
                # Преобразуем все в строки для поиска
                df_str = df.astype(str)
                
                # Ищем совпадения
                for idx, row in df_str.iterrows():
                    for col in df_str.columns:
                        if query.lower() in str(row[col]).lower():
                            results.append({
                                "sheet": sheet,
                                "row": idx + 1,
                                "column": col,
                                "value": row[col],
                                "match": f"{col}={row[col]}"
                            })
                            break  # Одно совпадение на строку достаточно
                    
                    if len(results) >= 10:  # Ограничиваем результаты
                        break
                
                if len(results) >= 10:
                    break
        
        except Exception as e:
            logger.error(f"Ошибка при поиске в {file_path}: {e}")
        
        return results
    
    def load_all_excel_documents(self, max_rows_per_sheet: int = 50) -> List[Document]:
        """
        Загружает все Excel файлы из директории data
        
        Args:
            max_rows_per_sheet: Максимальное количество строк на лист
        
        Returns:
            List[Document]: Все документы из Excel файлов
        """
        all_documents = []
        
        for ext in self.supported_extensions:
            excel_files = list(self.data_dir.glob(f"*{ext}"))
            
            for excel_file in excel_files:
                try:
                    documents = self.read_excel_to_documents(
                        excel_file, 
                        max_rows=max_rows_per_sheet
                    )
                    all_documents.extend(documents)
                    logger.info(f"Загружено {len(documents)} документов из {excel_file.name}")
                    
                except Exception as e:
                    logger.error(f"Ошибка при загрузке {excel_file}: {e}")
        
        logger.info(f"Всего загружено {len(all_documents)} документов из Excel файлов")
        return all_documents


# Глобальный экземпляр процессора
excel_processor = ExcelProcessor()