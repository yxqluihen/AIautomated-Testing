"""
Xmind导出工具
支持将测试点导出为Xmind格式
"""
import zipfile
import os
import tempfile
from xml.etree import ElementTree as ET
from xml.dom import minidom
from typing import Dict, Any, List
import json


class XmindExporter:
    """Xmind文件导出器"""
    
    def __init__(self):
        self.content_xml = None
        self.manifest_xml = None
        self.meta_xml = None
    
    def create_xmind(self, structure: Dict[str, Any], output_path: str) -> bool:
        """创建Xmind文件"""
        try:
            # 创建临时目录
            with tempfile.TemporaryDirectory() as tmpdir:
                # 创建content.xml
                content_path = os.path.join(tmpdir, 'content.xml')
                self._create_content_xml(structure, content_path)
                
                # 创建manifest.xml
                manifest_path = os.path.join(tmpdir, 'META-INF', 'manifest.xml')
                os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
                self._create_manifest_xml(manifest_path)
                
                # 创建meta.xml
                meta_path = os.path.join(tmpdir, 'meta.xml')
                self._create_meta_xml(meta_path)
                
                # 打包成Xmind文件
                with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                    zf.write(content_path, 'content.xml')
                    zf.write(manifest_path, 'META-INF/manifest.xml')
                    zf.write(meta_path, 'meta.xml')
                
                return True
        
        except Exception as e:
            print(f"创建Xmind文件失败: {e}")
            return False
    
    def _create_content_xml(self, structure: Dict[str, Any], output_path: str):
        """创建content.xml"""
        # 创建根元素
        root = ET.Element('xmap-content')
        root.set('xmlns', 'urn:xmind:xmap:xmlns:content:2.0')
        root.set('xmlns:svg', 'http://www.w3.org/2000/svg')
        root.set('xmlns:xhtml', 'http://www.w3.org/1999/xhtml')
        root.set('xmlns:xlink', 'http://www.w3.org/1999/xlink')
        
        # 创建主题
        sheet = ET.SubElement(root, 'sheet')
        sheet.set('id', 'sheet_1')
        
        # 创建中心主题
        topic = ET.SubElement(sheet, 'topic')
        topic.set('id', 'topic_root')
        topic.set('timestamp', '0')
        
        # 中心主题文本
        text_elem = ET.SubElement(topic, 'text')
        text_elem.text = structure['root']['title']
        
        # 添加子主题
        children = ET.SubElement(topic, 'children')
        topics_container = ET.SubElement(children, 'topics')
        topics_container.set('type', 'attached')
        
        for i, child in enumerate(structure['root']['children'], 1):
            self._add_topic(topics_container, child, f'topic_{i}')
        
        # 格式化XML
        xml_str = ET.tostring(root, encoding='unicode')
        pretty_xml = minidom.parseString(xml_str).toprettyxml(indent='  ')
        
        # 移除空行
        lines = [line for line in pretty_xml.split('\n') if line.strip()]
        pretty_xml = '\n'.join(lines)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(pretty_xml)
    
    def _add_topic(self, parent: ET.Element, node: Dict[str, Any], topic_id: str):
        """添加主题节点"""
        topic = ET.SubElement(parent, 'topic')
        topic.set('id', topic_id)
        topic.set('timestamp', '0')
        
        # 添加文本
        text = ET.SubElement(topic, 'text')
        text.text = node['title']
        
        # 递归添加子节点
        if 'children' in node and node['children']:
            children = ET.SubElement(topic, 'children')
            topics_container = ET.SubElement(children, 'topics')
            topics_container.set('type', 'attached')
            
            for i, child in enumerate(node['children'], 1):
                self._add_topic(topics_container, child, f'{topic_id}_{i}')
    
    def _create_manifest_xml(self, output_path: str):
        """创建manifest.xml"""
        manifest = ET.Element('manifest')
        manifest.set('xmlns', 'urn:xmind:xmap:xmlns:manifest:1.0')
        
        # 添加文件条目
        entry1 = ET.SubElement(manifest, 'file-entry')
        entry1.set('full-path', '/')
        entry1.set('media-type', '')
        
        entry2 = ET.SubElement(manifest, 'file-entry')
        entry2.set('full-path', 'META-INF/')
        entry2.set('media-type', '')
        
        entry3 = ET.SubElement(manifest, 'file-entry')
        entry3.set('full-path', 'content.xml')
        entry3.set('media-type', 'text/xml')
        
        entry4 = ET.SubElement(manifest, 'file-entry')
        entry4.set('full-path', 'meta.xml')
        entry4.set('media-type', 'text/xml')
        
        xml_str = ET.tostring(manifest, encoding='unicode')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(xml_str)
    
    def _create_meta_xml(self, output_path: str):
        """创建meta.xml"""
        meta = ET.Element('meta')
        meta.set('xmlns', 'urn:xmind:xmap:xmlns:meta:2.0')
        
        author = ET.SubElement(meta, 'Author')
        author.text = 'AI Test Platform'
        
        version = ET.SubElement(meta, 'Version')
        version.text = '3.7.0'
        
        create_time = ET.SubElement(meta, 'Create')
        create_time.text = '2025-03-25'
        
        xml_str = ET.tostring(meta, encoding='unicode')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(xml_str)
    
    def testpoints_to_xmind(self, testpoints: List[Dict[str, Any]], output_path: str, title: str = "测试点清单") -> bool:
        """将测试点列表导出为Xmind文件"""
        # 构建Xmind结构
        structure = self._build_structure(testpoints, title)
        
        # 创建Xmind文件
        return self.create_xmind(structure, output_path)
    
    def _build_structure(self, testpoints: List[Dict[str, Any]], title: str) -> Dict[str, Any]:
        """构建Xmind树形结构"""
        # 按模块分组
        grouped = {}
        for tp in testpoints:
            module = tp.get('module', '未分类')
            if module not in grouped:
                grouped[module] = []
            grouped[module].append(tp)

        # 构建树形结构
        structure = {
            'root': {
                'title': title,
                'children': []
            }
        }

        for module, points in grouped.items():
            type_node = {
                'title': f"{module} ({len(points)}个)",
                'children': []
            }

            for point in points:
                priority = point.get('priority', 'medium')
                point_node = {
                    'title': f"[{priority.upper()}] {point.get('point_name', '')}",
                    'children': [
                        {'title': f"描述: {point.get('description', '无')}", 'children': []}
                    ]
                }
                type_node['children'].append(point_node)

            structure['root']['children'].append(type_node)

        # 如果没有数据，添加一个默认节点
        if not structure['root']['children']:
            structure['root']['children'].append({
                'title': '暂无测试点',
                'children': []
            })

        return structure


# 简单的JSON格式Xmind导出（备用）
def export_to_json_xmind(testpoints: List[Dict[str, Any]], title: str = "测试点清单") -> Dict[str, Any]:
    """
    导出为Xmind兼容的JSON格式
    可以在Xmind中导入
    """
    # 按测试类型分组
    grouped = {}
    for tp in testpoints:
        test_type = tp.get('test_type', '其他').split('-')[0]
        if test_type not in grouped:
            grouped[test_type] = []
        grouped[test_type].append(tp)
    
    # 构建JSON结构
    result = {
        "title": title,
        "structure": "map",
        "children": []
    }
    
    for test_type, points in grouped.items():
        type_node = {
            "title": f"{test_type} ({len(points)}个)",
            "children": []
        }
        
        for point in points:
            priority = point.get('priority', 'P2')
            point_node = {
                "title": f"[{priority}] {point.get('point_name', '')}",
                "children": [
                    {"title": f"模块: {point.get('module', '')}"},
                    {"title": f"描述: {point.get('description', '')}"},
                    {"title": f"场景: {point.get('test_scenario', '')}"}
                ]
            }
            type_node["children"].append(point_node)
        
        result["children"].append(type_node)
    
    return result