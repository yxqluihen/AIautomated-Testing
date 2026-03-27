"""
原型和网页爬取工具
"""
from typing import Dict, Any, List
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import requests
from pathlib import Path
from webdriver_manager.chrome import ChromeDriverManager

class PrototypeCrawler:
    """原型爬取器（支持墨刀、Axure RP）"""
    
    def __init__(self):
        self.chrome_options = webdriver.ChromeOptions()
        self.chrome_options.add_argument('--headless')  # 无头模式
        self.chrome_options.add_argument('--no-sandbox')
        self.chrome_options.add_argument('--disable-dev-shm-usage')
        self.chrome_options.add_argument('--disable-gpu')
        self.chrome_options.binary_location = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

        # 使用 webdriver-manager 自动管理 ChromeDriver
        try:
            ChromeDriverManager().install()
            self.driver = webdriver.Chrome(options=self.chrome_options)
        except Exception as e:
            print(f"Using default Chrome driver: {e}")
            self.driver = None
    
    def is_prototype_url(self, url: str) -> bool:
        """判断是否为原型URL"""
        prototype_domains = ['modao.io', 'modao.cn', 'maicoo.cn',  # 墨刀
                           'axure.com', 'axure.cloud', 'lab.atlassian.com']  # Axure
        
        for domain in prototype_domains:
            if domain in url.lower():
                return True
        return False
    
    def fetch_prototype(self, url: str) -> Dict[str, Any]:
        """抓取原型页面（使用 Selenium 处理动态加载）"""
        driver = None
        try:
            # 初始化 Selenium WebDriver
            driver = webdriver.Chrome(options=self.chrome_options)
            driver.set_window_size(1920, 1080)  # 设置窗口大小
            driver.get(url)

            # 等待页面加载完成
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located(('css selector', 'body'))
            )
            time.sleep(5)  # 额外等待动态内容加载

            # 获取页面 HTML
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')

            # 提取文本内容
            text_content = self._extract_text_content(soup)
            
            # 截图并转为base64
            screenshot_base64 = driver.get_screenshot_as_base64()
            
            # 提取UI元素
            ui_elements = self._extract_ui_elements(driver)
            
            # 分析交互元素
            interactions = self._analyze_interactions(soup, page_source)

            return {
                'url': url,
                'text_content': text_content,
                'screenshot': screenshot_base64,
                'ui_elements': ui_elements,
                'interactions': interactions,
                'extracted_at': time.strftime('%Y-%m-%d %H:%M:%S')
            }

        except Exception as e:
            return {
                'url': url,
                'text_content': f"页面抓取失败: {str(e)}",
                'screenshot': None,
                'ui_elements': [],
                'interactions': [],
                'extracted_at': time.strftime('%Y-%m-%d %H:%M:%S')
            }
        finally:
            if driver:
                driver.quit()
    
    def _extract_text_content(self, soup: BeautifulSoup) -> str:
        """提取文本内容"""
        # 移除script和style标签
        for script in soup(['script', 'style']):
            script.decompose()
        
        text = soup.get_text()
        
        # 清理空白
        lines = [line.strip() for line in text.splitlines()]
        text = '\n'.join(line for line in lines if line)
        
        return text
    
    def _capture_screenshots(self, url: str) -> List[Dict[str, Any]]:
        """截取原型图片（简化版本）"""
        # 在实际实现中，需要使用Selenium截取特定元素
        return [
            {
                'url': url,
                'screenshot_url': f"{url}_screenshot.png",
                'elements_count': 0  # 未来可以统计页面元素数量
            }
        ]
    
    def _analyze_interactions(self, soup: BeautifulSoup, page_source: str) -> List[Dict[str, Any]]:
        """分析交互元素"""
        interactions = []
        
        # 查找按钮
        buttons = soup.find_all(['button', 'input'], {'type': ['button', 'submit', 'image']})
        for btn in buttons:
            interactions.append({
                'type': 'button',
                'text': btn.get('value') or btn.get_text() or '未知按钮',
                'id': btn.get('id'),
                'class': btn.get('class')
            })
        
        # 查找链接
        links = soup.find_all('a')
        for link in links:
            href = link.get('href')
            if href and not href.startswith('javascript:'):
                interactions.append({
                    'type': 'link',
                    'text': link.get_text(),
                    'href': href
                })
        
        return interactions
    
    def fetch_web_content(self, url: str) -> str:
        """抓取普通网页内容"""
        try:
            response = requests.get(url, timeout=10)
            response.encoding = response.apparent_encoding
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 移除script和style
            for script in soup(['script', 'style']):
                script.decompose()
            
            text = soup.get_text()
            lines = [line.strip() for line in text.splitlines()]
            text = '\n'.join(line for line in lines if line)
            
            return text
            
        except Exception as e:
            return f"抓取网页失败: {str(e)}"
    
    def extract原型_elements(self, page_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """提取原型元素（UI元素）"""
        elements = []
        
        # 从截图中提取（未来可以使用OCR）
        # 从HTML中提取
        if 'interactions' in page_data:
            for interaction in page_data['interactions']:
                if interaction['type'] == 'button':
                    elements.append({
                        'type': 'button',
                        'name': interaction['text'],
                        'position': 'unknown',
                        'actions': ['click']
                    })
                elif interaction['type'] == 'link':
                    elements.append({
                        'type': 'link',
                        'name': interaction['text'],
                        'position': 'unknown',
                        'actions': ['click']
                    })
        
        return elements
    
    def analyze箭头指向(self, page_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分析箭头指向关系（简化版本）"""
        # 在实际实现中，需要分析原型图片中的箭头方向
        # 这里返回示例数据
        return [
            {
                'from': '登录按钮',
                'to': '首页',
                'label': '点击跳转',
                'type': 'page_flow'
            }
        ]
    
    def build流程图(self, page_data: Dict[str, Any]) -> Dict[str, Any]:
        """构建流程图"""
        flow_chart = {
            'start': '首页',
            'pages': ['首页', '登录页', '个人中心'],
            'transitions': self.analyze箭头指向(page_data)
        }
        return flow_chart
