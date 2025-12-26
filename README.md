# B站视频下载器

## 功能特点

- 支持B站视频下载
- 多种清晰度选择（最高清晰度、1080P、720P、自定义）
- 自动获取Cookie（推荐）
- 手动设置Cookie
- 支持高清视频下载
- 自动合并视频和音频为MP4格式

## 安装依赖

```bash
pip install -r requirements.txt
pip install --upgrade yt-dlp
```

## 使用方法

### 1. 获取Cookie（推荐使用自动获取）

#### 自动获取Cookie

```bash
python bilibili_get_cookie.py
```

或者从主程序中选择"2. 自动获取Cookie"

步骤：
1. 程序会自动打开Chrome浏览器
2. 在浏览器中登录B站账号
3. 登录成功后，按回车键
4. 程序会自动提取并保存Cookie

#### 手动设置Cookie

1. 在浏览器中登录B站
2. 按F12打开开发者工具
3. 切换到Network标签
4. 刷新页面，点击任意请求
5. 在Request Headers中找到Cookie
6. 复制完整的Cookie值
7. 在主程序中选择"3. 手动设置Cookie"，粘贴Cookie

### 2. 下载视频

```bash
python bilibili.downloader.py
```

步骤：
1. 选择"1. 下载视频"
2. 输入B站视频链接（支持BV号和av号）
3. 选择视频清晰度
4. 等待下载完成

## 文件说明

- `bilibili.downloader.py` - 主程序，视频下载器
- `bilibili_get_cookie.py` - Cookie自动获取工具
- `bilibili_cookie.txt` - 保存的Cookie（文本格式）
- `bilibili_cookie.json` - 保存的Cookie（JSON格式）
- `requirements.txt` - Python依赖包

## 注意事项

1. 首次使用需要安装ChromeDriver
2. Cookie会保存在本地，请妥善保管
3. 某些高清视频需要登录账号才能下载
4. 建议定期更新Cookie以保持有效性

## ChromeDriver安装

如果自动获取Cookie时提示缺少ChromeDriver，可以：

1. 访问 https://chromedriver.chromium.org/downloads
2. 下载与Chrome浏览器版本匹配的ChromeDriver
3. 将ChromeDriver放到系统PATH中或指定路径

或者使用以下命令自动安装：

```bash
pip install webdriver-manager
```

然后在 `bilibili_get_cookie.py` 中修改导入：

```python
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

# 修改 setup_driver 方法
service = Service(ChromeDriverManager().install())
self.driver = webdriver.Chrome(service=service, options=chrome_options)
```