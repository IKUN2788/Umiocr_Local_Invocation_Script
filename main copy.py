# -*- coding: UTF-8 -*-
'''
@Project ：测试 
@File    ：main.py
@IDE     ：PyCharm 
@Author  ：一晌小贪欢（278865463@qq.com）
@Date    ：2024/6/1 15:50 
'''
import requests
import json
import base64

def image_to_base64(image_path):
    """
    将图片文件转换为Base64编码字符串。

    :param image_path: 图片文件的路径
    :return: Base64编码的字符串
    """
    with open(image_path, "rb") as image_file:
        # 读取图片二进制数据
        img_data = image_file.read()
        # 使用base64库进行编码
        base64_encoded = base64.b64encode(img_data)
        # 将字节转换为字符串并移除尾部换行符
        base64_str = base64_encoded.decode('utf-8').replace('\n', '')
    return base64_str

# 示例用法
image_path = "img_1.png"  # 这里替换为你的图片路径
base64_string = image_to_base64(image_path)
# print(base64_string)


url = "http://127.0.0.1:1224/api/ocr"
data = {
    "base64": base64_string,
    # 可选参数
    # Paddle引擎模式
    # "options": {
    #     "ocr.language": "models/config_chinese.txt",
    #     "ocr.cls": False,
    #     "ocr.limit_side_len": 960,
    #     "tbpu.parser": "multi_para",
    #     "data.format": "text",
    #     "tbpu.ignoreArea": [ # 忽略区域
    #         [[-5,-5],[100,50]]
    #     ],
    # }
    # Rapid引擎模式
    # "options": {
    #     "ocr.language": "简体中文",
    #     "ocr.angle": False,
    #     "ocr.maxSideLen": 1024,
    #     "tbpu.parser": "multi_para",
    #     "data.format": "text",
    # }
}
headers = {"Content-Type": "application/json"}
data_str = json.dumps(data)
response = requests.post(url, data=data_str, headers=headers)
if response.status_code == 200:
    res_dict = json.loads(response.text)
    for i in res_dict['data']:
        print(i['text'])
