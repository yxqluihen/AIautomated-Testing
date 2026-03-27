"""
原型和网页爬取工具 - 增强版
支持截图、UI元素提取、OCR识别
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
import base64
from pathlib import Path

class PrototypeCrawlerEnhanced:
    """原型爬取器增强版（支持墨刀、Axure RP、截图、UI元素提取）"""
    
    def __init__(self):
        self.chrome_options = webdriver.ChromeOptions()
        self.chrome_options.add_argument('--headless')  # 无头模式
        self.chrome_options.add_argument('--no-sandbox')
        self.chrome_options.add_argument('--disable-dev-shm-usage')
        self.chrome_options.add_argument('--disable-gpu')
        self.chrome_options.add_argument('--window-size=1920,1080')
        
        # macOS Chrome路径
        self.chrome_options.binary_location = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
        
        self.driver = None
    
    def _init_driver(self):
        """初始化浏览器驱动"""
        if self.driver is None:
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                ChromeDriverManager().install()
                self.driver = webdriver.Chrome(options=self.chrome_options)
            except Exception as e:
                print(f"初始化浏览器失败: {e}")
                self.driver = None
        return self.driver
    
    def is_prototype_url(self, url: str) -> bool:
        """判断是否为原型URL"""
        prototype_domains = [
            'modao.io', 'modao.cn', 'maicoo.cn',  # 墨刀
            'axure.com', 'axure.cloud', 'lab.atlassian.com',  # Axure
            'figma.com',  # Figma
            'sketch.com'  # Sketch
        ]
        
        url_lower = url.lower()
        for domain in prototype_domains:
            if domain in url_lower:
                return True
        return False
    
    def fetch_prototype(self, url: str) -> Dict[str, Any]:
        """抓取原型页面"""
        driver = None
        try:
            # 初始化浏览器
            driver = webdriver.Chrome(options=self.chrome_options)
            driver.set_window_size(1920, 1080)
            driver.get(url)
            
            # 等待页面加载
            WebDriverWait(driver, 15).until(
                EC.presence_of_element_located(('css selector', 'body'))
            )
            time.sleep(5)  # 等待动态内容
            
            # 获取页面源码
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # 提取文本
            text_content = self._extract_text(soup)
            
            # 截图
            screenshot_base64 = driver.get_screenshot_as_base64()
            
            # 提取UI元素
            ui_elements = self._extract_ui_elements(driver)
            
            # 分析交互
            interactions = self._analyze_interactions(soup)
            
            return {
                'url': url,
                'text_content': text_content,
                'screenshot': screenshot_base64,
                'ui_elements': ui_elements,
                'interactions': interactions,
                'page_title': driver.title,
                'extracted_at': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            
        except Exception as e:
            print(f"原型抓取失败: {e}")
            return {
                'url': url,
                'text_content': f"抓取失败: {str(e)}",
                'screenshot': None,
                'ui_elements': [],
                'interactions': [],
                'page_title': '',
                'extracted_at': time.strftime('%Y-%m-%d %H:%M:%S')
            }
        finally:
            if driver:
                driver.quit()
    
    def _extract_text(self, soup: BeautifulSoup) -> str:
        """提取页面文本"""
        # 移除脚本和样式
        for script in soup(['script', 'style', 'noscript']):
            script.decompose()
        
        text = soup.get_text(separator='\n')
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return '\n'.join(lines)
    
    def _extract_ui_elements(self, driver) -> List[Dict[str, Any]]:
        """提取UI元素"""
        elements = []
        
        try:
            # 按钮
            buttons = driver.find_elements(By.TAG_NAME, 'button')
            for btn in buttons[:30]:  # 限制数量
                if btn.is_displayed() and btn.text.strip():
                    elements.append({
                        'type': 'button',
                        'text': btn.text.strip(),
                        'id': btn.get_attribute('id') or '',
                        'class': btn.get_attribute('class') or ''
                    })
            
            # 输入框
            inputs = driver.find_elements(By.TAG_NAME, 'input')
            for inp in inputs[:30]:
                if inp.is_displayed():
                    elements.append({
                        'type': 'input',
                        'input_type': inp.get_attribute('type') or 'text',
                        'placeholder': inp.get_attribute('placeholder') or '',
                        'name': inp.get_attribute('name') or '',
                        'id': inp.get_attribute('id') or ''
                    })
            
            # 链接
            links = driver.find_elements(By.TAG_NAME, 'a')
            for link in links[:30]:
                if link.is_displayed() and link.text.strip():
                    href = link.get_attribute('href') or ''
                    if not href.startswith('javascript:'):
                        elements.append({
                            'type': 'link',
                            'text': link.text.strip(),
                            'href': href
                        })
            
            # 下拉框
            selects = driver.find_elements(By.TAG_NAME, 'select')
            for sel in selects[:20]:
                if sel.is_displayed():
                    elements.append({
                        'type': 'select',
                        'name': sel.get_attribute('name') or '',
                        'id': sel.get_attribute('id') or ''
                    })
        
        except Exception as e:
            print(f"UI元素提取失败: {e}")
        
        return elements
    
    def _analyze_interactions(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """分析交互元素"""
        interactions = []
        
        # 按钮
        for btn in soup.find_all('button')[:20]:
            text = btn.get_text(strip=True)
            if text:
                interactions.append({
                    'type': 'button',
                    'text': text,
                    'action': 'click'
                })
        
        # 链接
        for link in soup.find_all('a')[:20]:
            text = link.get_text(strip=True)
            href = link.get('href', '')
            if text and href and not href.startswith('javascript:'):
                interactions.append({
                    'type': 'link',
                    'text': text,
                    'href': href,
                    'action': 'navigate'
                })
        
        return interactions
    
    def fetch_web_content(self, url: str) -> str:
        """抓取普通网页内容"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.encoding = response.apparent_encoding
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 移除脚本和样式
            for script in soup(['script', 'style', 'noscript']):
                script.decompose()
            
            text = soup.get_text(separator='\n')
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            return '\n'.join(lines)
            
        except Exception as e:
            return f"抓取失败: {str(e)}"
    
    def close(self):
        """关闭浏览器"""
        if self.driver:
            self.driver.quit()
            self.driver = None