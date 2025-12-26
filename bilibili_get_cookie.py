import os
import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

class BilibiliCookieGetter:
    def __init__(self):
        self.cookie_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilibili_cookie.txt')
        self.cookie_netscape_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilibili_cookie_netscape.txt')
        self.cookie_json_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilibili_cookie.json')
        self.driver = None
    
    def setup_driver(self):
        chrome_options = Options()
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
                'source': '''
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    })
                '''
            })
            return True
        except Exception as e:
            print(f"启动浏览器失败: {e}")
            print("请确保已安装Chrome浏览器")
            return False
    
    def get_cookie(self):
        print("=== B站Cookie自动获取工具 ===")
        print("\n即将打开浏览器，请完成以下步骤:")
        print("1. 在打开的浏览器中登录B站账号")
        print("2. 登录成功后，按回车键继续")
        print("3. 程序将自动获取Cookie并保存\n")
        
        if not self.setup_driver():
            return False
        
        try:
            print("正在打开B站登录页面...")
            self.driver.get("https://www.bilibili.com")
            
            input("\n登录完成后，请按回车键继续...")
            
            cookies = self.driver.get_cookies()
            
            if not cookies:
                print("未找到Cookie，请确保已登录")
                return False
            
            cookie_string = "; ".join([f"{cookie['name']}={cookie['value']}" for cookie in cookies])
            
            self.save_cookie(cookie_string, cookies)
            
            print(f"\n✓ Cookie已成功保存!")
            print(f"  文本格式: {self.cookie_file}")
            print(f"  JSON格式: {self.cookie_json_file}")
            print(f"  Cookie数量: {len(cookies)}")
            
            return True
            
        except Exception as e:
            print(f"获取Cookie失败: {e}")
            return False
        finally:
            if self.driver:
                print("\n3秒后关闭浏览器...")
                time.sleep(3)
                self.driver.quit()
    
    def save_cookie(self, cookie_string, cookies):
        try:
            with open(self.cookie_file, 'w', encoding='utf-8') as f:
                f.write(cookie_string)
            
            with open(self.cookie_json_file, 'w', encoding='utf-8') as f:
                json.dump(cookies, f, ensure_ascii=False, indent=2)
            
            self.save_netscape_cookie(cookies)
            
            print("Cookie已保存到文件")
        except Exception as e:
            print(f"保存Cookie失败: {e}")
    
    def save_netscape_cookie(self, cookies):
        try:
            netscape_content = "# Netscape HTTP Cookie File\n"
            netscape_content += "# This is a generated file! Do not edit.\n\n"
            
            for cookie in cookies:
                domain = cookie.get('domain', '.bilibili.com')
                domain_specified = "TRUE" if domain.startswith('.') else "FALSE"
                path = cookie.get('path', '/')
                secure = "TRUE" if cookie.get('secure', False) else "FALSE"
                expiration = str(cookie.get('expiry', 9999999999))
                name = cookie.get('name', '')
                value = cookie.get('value', '')
                
                netscape_content += f"{domain}\t{domain_specified}\t{path}\t{secure}\t{expiration}\t{name}\t{value}\n"
            
            with open(self.cookie_netscape_file, 'w', encoding='utf-8') as f:
                f.write(netscape_content)
            
            print(f"Netscape格式Cookie已保存: {self.cookie_netscape_file}")
        except Exception as e:
            print(f"保存Netscape格式Cookie失败: {e}")
    
    def check_cookie(self):
        if os.path.exists(self.cookie_netscape_file):
            print(f"\n✓ 已存在Netscape格式Cookie文件: {self.cookie_netscape_file}")
            with open(self.cookie_netscape_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                cookie_count = len([line for line in lines if line.strip() and not line.startswith('#')])
                print(f"  Cookie数量: {cookie_count}")
            return True
        elif os.path.exists(self.cookie_file):
            print(f"\n✓ 已存在旧格式Cookie文件: {self.cookie_file}")
            print("  建议重新获取Cookie以获得Netscape格式")
            return True
        else:
            print(f"\n✓ 尚未设置Cookie")
            return False
    
    def clear_cookie(self):
        if os.path.exists(self.cookie_file):
            os.remove(self.cookie_file)
            print(f"✓ 已删除: {self.cookie_file}")
        
        if os.path.exists(self.cookie_netscape_file):
            os.remove(self.cookie_netscape_file)
            print(f"✓ 已删除: {self.cookie_netscape_file}")
        
        if os.path.exists(self.cookie_json_file):
            os.remove(self.cookie_json_file)
            print(f"✓ 已删除: {self.cookie_json_file}")

def main():
    getter = BilibiliCookieGetter()
    
    while True:
        print("\n=== B站Cookie获取工具 ===")
        print("1. 自动获取Cookie")
        print("2. 查看Cookie状态")
        print("3. 清除Cookie")
        print("4. 退出")
        
        choice = input("\n请选择操作 (1-4): ").strip()
        
        if choice == '1':
            getter.get_cookie()
        
        elif choice == '2':
            getter.check_cookie()
        
        elif choice == '3':
            confirm = input("确定要清除Cookie吗? (y/n): ").strip().lower()
            if confirm == 'y':
                getter.clear_cookie()
        
        elif choice == '4':
            print("已退出程序")
            break
        
        else:
            print("无效选项，请重新选择")

if __name__ == '__main__':
    main()