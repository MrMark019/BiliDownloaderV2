import os
from moviepy import VideoFileClip

def convert_to_mov(input_file, output_file=None):
    if output_file is None:
        base_name = os.path.splitext(input_file)[0]
        output_file = f"{base_name}.mov"
    
    if not os.path.exists(input_file):
        print(f"错误: 文件不存在 - {input_file}")
        return False
    
    try:
        print(f"正在转换: {input_file} -> {output_file}")
        print("这可能需要一些时间，请耐心等待...")
        
        clip = VideoFileClip(input_file)
        
        clip.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )
        
        clip.close()
        
        file_size = os.path.getsize(output_file) / (1024 * 1024)
        print(f"\n✓ 转换成功!")
        print(f"  输出文件: {output_file}")
        print(f"  文件大小: {file_size:.2f} MB")
        
        return True
        
    except Exception as e:
        print(f"\n✗ 转换失败: {e}")
        return False

def main():
    print("=== 视频格式转换工具 (MP4 -> MOV) ===")
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    mp4_files = [f for f in os.listdir(current_dir) if f.endswith('.mp4')]
    
    if not mp4_files:
        print("\n当前目录中没有找到MP4文件")
        return
    
    print("\n找到以下MP4文件:")
    for i, file in enumerate(mp4_files, 1):
        file_size = os.path.getsize(os.path.join(current_dir, file)) / (1024 * 1024)
        print(f"{i}. {file} ({file_size:.2f} MB)")
    
    print("\n请选择要转换的文件:")
    print("1. 转换所有MP4文件")
    print("2. 转换指定文件")
    
    choice = input("\n请选择 (1-2): ").strip()
    
    if choice == '1':
        for mp4_file in mp4_files:
            input_path = os.path.join(current_dir, mp4_file)
            convert_to_mov(input_path)
            print()
    
    elif choice == '2':
        try:
            idx = int(input("请输入文件序号: ")) - 1
            if 0 <= idx < len(mp4_files):
                input_path = os.path.join(current_dir, mp4_files[idx])
                convert_to_mov(input_path)
            else:
                print("无效的序号")
        except ValueError:
            print("输入无效")
    
    else:
        print("无效的选择")

if __name__ == '__main__':
    main()
