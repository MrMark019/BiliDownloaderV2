import os

def convert_cookie_to_netscape(cookie_string, output_file):
    cookie_dict = {}
    
    pairs = cookie_string.split(';')
    for pair in pairs:
        pair = pair.strip()
        if '=' in pair:
            name, value = pair.split('=', 1)
            cookie_dict[name.strip()] = value.strip()
    
    netscape_content = "# Netscape HTTP Cookie File\n"
    netscape_content += "# This is a generated file! Do not edit.\n\n"
    
    domain = ".bilibili.com"
    domain_specified = "TRUE"
    path = "/"
    secure = "TRUE"
    expiration = "9999999999"
    
    for name, value in cookie_dict.items():
        netscape_content += f"{domain}\t{domain_specified}\t{path}\t{secure}\t{expiration}\t{name}\t{value}\n"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(netscape_content)
    
    print(f"已转换Cookie为Netscape格式: {output_file}")
    print(f"共转换 {len(cookie_dict)} 个Cookie")

if __name__ == '__main__':
    cookie_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilibili_cookie.txt')
    netscape_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bilibili_cookie_netscape.txt')
    
    if os.path.exists(cookie_file):
        with open(cookie_file, 'r', encoding='utf-8') as f:
            cookie_string = f.read().strip()
        
        convert_cookie_to_netscape(cookie_string, netscape_file)
    else:
        print(f"未找到Cookie文件: {cookie_file}")