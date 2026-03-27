"""
文件处理器
"""
from pathlib import Path
from typing import Dict, Any
import PyPDF2
import docx
import openpyxl
import json

class FileProcessor:
    """文件处理器类"""
    
    def __init__(self):
        self.supported_formats = {
            'pdf': self._read_pdf,
            'docx': self._read_docx,
            'doc': self._read_docx,
            'xlsx': self._read_xlsx,
            'xls': self._read_xlsx,
            'xmind': self._read_xmind,
            'txt': self._read_text,  # 添加文本文件支持
            'md': self._read_text    # 添加Markdown文件支持
        }
    
    def read_file(self, file_path: str) -> str:
        """读取文件内容"""
        path = Path(file_path)
        file_suffix = path.suffix.lower()[1:]  # 去掉点
        
        if file_suffix not in self.supported_formats:
            raise ValueError(f"不支持的文件格式: {file_suffix}")
        
        reader = self.supported_formats[file_suffix]
        return reader(file_path)
    
    def _read_pdf(self, file_path: str) -> str:
        """读取PDF文件"""
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            return text.strip()
    
    def _read_docx(self, file_path: str) -> str:
        """读取Word文件"""
        doc = docx.Document(file_path)
        paragraphs = [para.text for para in doc.paragraphs]
        return "\n".join(paragraphs)
    
    def _read_xlsx(self, file_path: str) -> str:
        """读取Excel文件"""
        wb = openpyxl.load_workbook(file_path)
        ws = wb.active
        
        text = []
        for row in ws.iter_rows(values_only=True):
            row_text = "\t".join([str(cell) if cell else "" for cell in row])
            text.append(row_text)
        
        return "\n".join(text)
    
    def _read_xmind(self, file_path: str) -> str:
        """读取Xmind文件（使用简单解析）"""
        try:
            # 尝试导入 xmindparser
            try:
                from xmindparser import parse_xmind
                xmind_data = parse_xmind(file_path)
                return self._xmind_to_text(xmind_data)
            except ImportError:
                # 如果 xmindparser 不可用，使用备用方案
                return self._xmind_to_text_simple(file_path)
        except Exception as e:
            # 如果都不行，返回简单提示
            return f"Xmind文件内容解析失败: {str(e)}"
    
    def _xmind_to_text(self, xmind_data: Dict, level: int = 0) -> str:
        """将Xmind数据转换为文本"""
        text = []
        indent = "  " * level
        
        if isinstance(xmind_data, dict):
            for key, value in xmind_data.items():
                if key == 'title':
                    text.append(f"{indent}{value}")
                elif key == 'topics':
                    for topic in value:
                        text.append(self._xmind_to_text(topic, level + 1))
                else:
                    if isinstance(value, (dict, list)):
                        text.append(self._xmind_to_text(value, level))
                    else:
                        text.append(f"{indent}{key}: {value}")
        elif isinstance(xmind_data, list):
            for item in xmind_data:
                text.append(self._xmind_to_text(item, level))
        
        return "\n".join(text)
    
    def _xmind_to_text_simple(self, file_path: str) -> str:
        """简单的Xmind文本解析（备用方案）"""
        # Xmind 本质上是 ZIP 文件，包含 content.xml
        import zipfile
        text = []
        
        try:
            with zipfile.ZipFile(file_path, 'r') as zip_file:
                if 'content.xml' in zip_file.namelist():
                    # 读取 content.xml
                    with zip_file.open('content.xml') as f:
                        import xml.etree.ElementTree as ET
                        content = f.read().decode('utf-8')
                        
                        # 简单提取文本内容
                        lines = content.split('\n')
                        for line in lines:
                            if '<text>' in line and '</text>' in line:
                                # 简单提取 <text>...</text> 中的内容
                                import re
                                matches = re.findall(r'<text>(.*?)</text>', line)
                                for match in matches:
                                    text.append(match)
        
        except Exception as e:
            text.append(f"无法解析Xmind文件: {str(e)}")
        
        return "\n".join(text) if text else "Xmind文件内容，请使用Xmind软件查看"
    
    def _read_text(self, file_path: str) -> str:
        """读取纯文本文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read().strip()
