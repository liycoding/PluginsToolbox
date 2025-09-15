#!/usr/bin/env python3
import os
import subprocess
from PIL import Image

def create_icns(source_path, output_path):
    # 创建临时iconset目录
    iconset_path = "app.iconset"
    if not os.path.exists(iconset_path):
        os.makedirs(iconset_path)

    # 打开源图片
    img = Image.open(source_path)

    # 需要的图标尺寸
    icon_sizes = [16, 32, 64, 128, 256, 512, 1024]

    # 生成不同尺寸的图标
    for size in icon_sizes:
        # 普通分辨率
        icon = img.resize((size, size), Image.Resampling.LANCZOS)
        icon.save(f"{iconset_path}/icon_{size}x{size}.png")
        
        # Retina分辨率 (@2x)
        if size <= 512:  # 1024px是最大尺寸
            icon = img.resize((size * 2, size * 2), Image.Resampling.LANCZOS)
            icon.save(f"{iconset_path}/icon_{size}x{size}@2x.png")

    # 使用iconutil将iconset转换为icns
    subprocess.run(["iconutil", "-c", "icns", iconset_path, "-o", output_path])

    # 清理临时文件
    for file in os.listdir(iconset_path):
        os.remove(os.path.join(iconset_path, file))
    os.rmdir(iconset_path)

if __name__ == "__main__":
    source = "app/resources/app_icon.jpeg"
    output = "app/resources/app_icon.icns"
    create_icns(source, output) 