import requests
import re
import os
import subprocess
import sys
from pathlib import Path

class BilibiliDownloader:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.session = requests.Session()
        self.cookie = None
        self.cookie_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilibili_cookie.txt')
        self.yt_dlp_path = self.get_yt_dlp_path()
        self.load_cookie()
    
    def get_yt_dlp_path(self):
        try:
            result = subprocess.run([sys.executable, '-m', 'yt_dlp', '--version'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return [sys.executable, '-m', 'yt_dlp']
        except:
            pass
        return ['yt-dlp']
    
    def load_cookie(self):
        if os.path.exists(self.cookie_file):
            try:
                with open(self.cookie_file, 'r', encoding='utf-8') as f:
                    self.cookie = f.read().strip()
                if self.cookie:
                    print(f"已加载保存的Cookie")
            except Exception as e:
                print(f"加载Cookie失败: {e}")
    
    def save_cookie(self, cookie):
        try:
            with open(self.cookie_file, 'w', encoding='utf-8') as f:
                f.write(cookie)
            self.cookie = cookie
            print("Cookie已保存")
            return True
        except Exception as e:
            print(f"保存Cookie失败: {e}")
            return False
    
    def clear_cookie(self):
        self.cookie = None
        if os.path.exists(self.cookie_file):
            os.remove(self.cookie_file)
        print("Cookie已清除")
    
    def set_cookie(self):
        print("\n=== 设置B站Cookie ===")
        print("获取Cookie方法:")
        print("1. 在浏览器中登录B站")
        print("2. 按F12打开开发者工具")
        print("3. 切换到Network标签")
        print("4. 刷新页面，点击任意请求")
        print("5. 在Request Headers中找到Cookie")
        print("6. 复制完整的Cookie值")
        
        print("\n请输入Cookie (直接回车取消):")
        cookie = input().strip()
        
        if cookie:
            self.save_cookie(cookie)
            print("Cookie设置成功！现在可以下载高清视频了")
        else:
            print("已取消设置Cookie")
    
    def get_video_id(self, url):
        patterns = [
            r'bv/([a-zA-Z0-9]+)',
            r'BV([a-zA-Z0-9]+)',
            r'av=(\d+)',
            r'av/(\d+)'
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1) if 'BV' not in pattern else 'BV' + match.group(1)
        return None
    
    def get_video_info(self, video_id):
        try:
            api_url = f'https://api.bilibili.com/x/web-interface/view?bvid={video_id}'
            response = self.session.get(api_url, headers=self.headers, timeout=10)
            data = response.json()
            
            if (data['code'] == 0):
                return data['data']
            else:
                print(f"获取视频信息失败: {data['message']}")
                return None
        except Exception as e:
            print(f"网络错误: {e}")
            return None
    
    def get_available_formats(self, video_id):
        play_url = f'https://www.bilibili.com/video/{video_id}'
        try:
            command = self.yt_dlp_path + ['-F', play_url]
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return result.stdout
            else:
                print(f"获取清晰度列表失败: {result.stderr}")
                return None
        except Exception as e:
            print(f"获取清晰度列表时出错: {e}")
            return None
    
    def parse_formats(self, format_output):
        formats = []
        lines = format_output.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('[info]') or line.startswith('[download]'):
                continue
            
            if 'video only' in line or 'audio only' in line:
                continue
            
            match = re.match(r'^(\d+)\s+(\w+)\s+(\d+x\d+|\d+p|\d+)', line)
            if match:
                format_id = match.group(1)
                extension = match.group(2)
                resolution = match.group(3)
                
                note = line[match.end():].strip()
                
                formats.append({
                    'id': format_id,
                    'ext': extension,
                    'resolution': resolution,
                    'note': note
                })
        
        return formats
    
    def display_formats(self, formats):
        print("\n可用清晰度:")
        print("-" * 80)
        print(f"{'序号':<6}{'格式ID':<10}{'分辨率':<15}{'备注':<30}")
        print("-" * 80)
        
        for idx, fmt in enumerate(formats, 1):
            print(f"{idx:<6}{fmt['id']:<10}{fmt['resolution']:<15}{fmt['note']:<30}")
        print("-" * 80)
    
    def get_quality_selection(self, formats):
        print("\n请选择视频清晰度:")
        print("1. 最高清晰度 (推荐)")
        print("2. 1080P 高清")
        print("3. 720P 标清")
        print("4. 自定义选择")
        
        choice = input("请输入选项 (1-4): ").strip()
        
        if choice == '1':
            return 'best'
        elif choice == '2':
            for fmt in formats:
                if '1080' in fmt['resolution'] or '1920' in fmt['resolution']:
                    return fmt['id']
            return 'best'
        elif choice == '3':
            for fmt in formats:
                if '720' in fmt['resolution'] or '1280' in fmt['resolution']:
                    return fmt['id']
            return 'best'
        elif choice == '4':
            self.display_formats(formats)
            try:
                idx = int(input("请输入序号: ")) - 1
                if 0 <= idx < len(formats):
                    return formats[idx]['id']
                else:
                    print("无效的序号，使用最高清晰度")
                    return 'best'
            except ValueError:
                print("输入无效，使用最高清晰度")
                return 'best'
        else:
            print("无效选项，使用最高清晰度")
            return 'best'
    
    def download_video(self, url, output_dir=None, quality='best', output_format='mp4'):
        if output_dir is None:
            output_dir = os.path.dirname(os.path.abspath(__file__))
        
        print(f"正在处理链接: {url}")
        
        video_id = self.get_video_id(url)
        if not video_id:
            print("无法识别视频ID，请检查链接格式")
            return False
        
        print(f"视频ID: {video_id}")
        
        info = self.get_video_info(video_id)
        if not info:
            return False
        
        video_title = info.get('title', '未知视频')
        print(f"视频标题: {video_title}")
        
        Path(output_dir).mkdir(exist_ok=True)
        
        play_url = f'https://www.bilibili.com/video/{video_id}'
        print(f"视频链接: {play_url}")
        print(f"下载目录: {output_dir}")
        
        if quality == 'best':
            format_output = self.get_available_formats(video_id)
            if format_output:
                formats = self.parse_formats(format_output)
                if formats:
                    quality = self.get_quality_selection(formats)
                    print(f"\n选择的清晰度: {quality}")
        
        print(f"输出格式: {output_format}")
        print("开始下载视频...")
        
        try:
            output_template = os.path.join(output_dir, '%(title)s.%(ext)s')
            
            command = self.yt_dlp_path + ['-f', quality, '--merge-output-format', output_format, '-o', output_template, play_url]
            
            if self.cookie:
                cookie_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilibili_cookie_netscape.txt')
                if os.path.exists(cookie_file):
                    command.extend(['--cookies', cookie_file])
                    print("使用已保存的Cookie进行下载")
            
            result = subprocess.run(command, capture_output=True, text=True)
            
            if result.returncode == 0:
                print("✓ 视频下载成功！")
                return True
            else:
                error_msg = result.stderr
                print(f"✗ 下载失败: {error_msg}")
                
                if 'Requested format is not available' in error_msg or 'Requested format' in error_msg:
                    print("\n尝试使用最佳可用格式重新下载...")
                    command = self.yt_dlp_path + ['-f', 'bestvideo+bestaudio/best', '--merge-output-format', output_format, '-o', output_template, play_url]
                    result = subprocess.run(command, capture_output=True, text=True)
                    
                    if result.returncode == 0:
                        print("✓ 使用最佳可用格式下载成功！")
                        return True
                    else:
                        print(f"✗ 重试失败: {result.stderr}")
                
                print("请确保已安装 yt-dlp: pip install yt-dlp")
                return False
        except FileNotFoundError:
            print("✗ 未找到 yt-dlp 工具")
            print("请先安装: pip install --upgrade yt-dlp")
            return False
        except Exception as e:
            print(f"✗ 下载过程中出错: {e}")
            return False

def main():
    downloader = BilibiliDownloader()
    
    while True:
        print("\n=== B站视频下载器 ===")
        print("1. 下载视频")
        print("2. 自动获取Cookie (推荐)")
        print("3. 手动设置Cookie")
        print("4. 清除Cookie")
        print("5. 设置下载目录")
        print("6. 退出")
        
        choice = input("请选择操作 (1-6): ").strip()
        
        if choice == '1':
            url = input("请输入B站视频链接: ").strip()
            
            if not url:
                print("请输入有效的链接")
                continue
            
            print("\n请选择输出格式:")
            print("1. MP4 (推荐，通用性好)")
            print("2. MOV (QuickTime Player兼容)")
            print("3. MKV (高质量)")
            
            format_choice = input("请选择格式 (1-3，默认为MP4): ").strip()
            
            format_map = {
                '1': 'mp4',
                '2': 'mov',
                '3': 'mkv'
            }
            output_format = format_map.get(format_choice, 'mp4')
            
            output_dir = input("请输入下载目录 (直接回车使用当前目录): ").strip()
            if output_dir:
                downloader.download_video(url, output_dir, output_format=output_format)
            else:
                downloader.download_video(url, output_format=output_format)
        
        elif choice == '2':
            print("\n即将启动自动获取Cookie工具...")
            script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilibili_get_cookie.py')
            if os.path.exists(script_path):
                os.system(f'python "{script_path}"')
                print("\nCookie工具已关闭，重新加载Cookie...")
                downloader.load_cookie()
            else:
                print("未找到自动获取Cookie工具")
                print("请确保 bilibili_get_cookie.py 文件存在")
        
        elif choice == '3':
            downloader.set_cookie()
        
        elif choice == '4':
            confirm = input("确定要清除Cookie吗? (y/n): ").strip().lower()
            if confirm == 'y':
                downloader.clear_cookie()
        
        elif choice == '5':
            print(f"当前默认目录: {os.path.dirname(os.path.abspath(__file__))}")
            print("提示: 在下载时可以指定自定义目录")
        
        elif choice == '6':
            print("已退出程序")
            break
        
        else:
            print("无效选项，请重新选择")

if __name__ == '__main__':
    main()
