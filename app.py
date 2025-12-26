# ---------- 第一步：导入必需的库 ----------
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv  # 用于读取 .env 文件

# ---------- 第二步：加载环境变量 ----------
load_dotenv()  # 加载 .env 文件中的变量
VOLC_API_KEY = os.getenv('VOLC_API_KEY')  # 从环境变量获取你的真实密钥

# 立即检查密钥是否加载成功
if not VOLC_API_KEY:
    print("❌ 致命错误：未找到 VOLC_API_KEY！")
    print("请检查 .env 文件是否与 app.py 在同一目录，且格式正确。")
    exit(1)  # 如果没密钥，直接退出
else:
    print(f"✅ API Key 加载成功（末尾四位：...{VOLC_API_KEY[-4:]}）")

# ---------- 第三步：配置API地址和模型 ----------
# 替换为你在火山方舟控制台的真实模型ID
API_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
MODEL_NAME = "ep-20251225212004-8bsxv"  

# ---------- 第四步：初始化Flask应用 ----------
# 彻底重新配置静态文件
app = Flask(
    __name__,
    static_folder='./img',  # 明确指定静态文件夹是项目根目录下的img
    static_url_path='/img', # 访问静态文件的URL前缀是/img
    template_folder='res'   # HTML文件夹
)
CORS(app)

# ---------- 核心：预设风格-图片-文本映射（仅保留指定风格，无海洋） ----------
design_img_map = {
    "中国风": {
        "img": "/get_img/china_style.jpg",  # 适配新路由
        "text": "中国风串珠设计方案：选用红玛瑙珠+青金石珠，搭配祥云纹隔片，编织成手绳样式，长度17cm，适配中式穿搭。"
    },
    "简约": {
        "img": "/get_img/simple_style.jpg",
        "text": "简约风串珠设计方案：选用8mm白月光石圆珠，搭配银色素圈隔珠，单圈手链设计，长度可调节，适合日常通勤。"
    },
    "复古": {
        "img": "/get_img/retro_style.jpg",
        "text": "复古风串珠设计方案：选用焦糖色琉璃珠+做旧铜隔珠，多层缠绕式手链，总长度45cm，复古氛围感拉满。"
    },
    "七彩": {
        "img": "/get_img/colorful_style.jpg",
        "text": "七彩串珠设计方案：选用彩虹色亚克力珠+透明米珠，编织成渐变项链，吊坠为五角星造型，长度40cm。"
    },
    "民族": {
        "img": "/get_img/ethnic_style.jpg",
        "text": "民族风串珠设计方案：选用藏式松石珠+蜜蜡珠，搭配编织流苏，手链+项链套装，适配民族风服饰。"
    },
    "默认": {
        "img": "/get_img/china_style.jpg",
        "text": "通用串珠设计方案：选用6mm混色圆珠，简约单圈设计，长度18cm，可自由搭配服饰，新手易上手。"
    }
}

# ---------- 第五步：AI调用函数 ----------
def call_ai_text(prompt):
    """调用火山方舟AI生成文字描述（清理冗余符号）"""
    headers = {"Authorization": f"Bearer {VOLC_API_KEY}", "Content-Type": "application/json"}
    
    data = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "你是一位专业的珠宝与手工串珠设计师，精通材料、配色和编织技法。请根据用户描述，提供详细、实用、有创意的设计方案，包括材料清单和步骤。不要使用**等标记符号，用自然的换行分隔内容。"
            },
            {
                "role": "user",
                "content": [{"type": "text", "text": prompt}]
            }
        ],
        "max_tokens": 800
    }
    try:
        response = requests.post(API_URL, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        result = response.json()
        # 1. 提取AI文本
        ai_text = result['choices'][0]['message']['content']
        # 2. 清理冗余符号+优化换行
        clean_text = ai_text.replace("**", "").replace("\\n", "\n").replace("###", "\n")
        return clean_text
    except Exception as e:
        print(f"AI接口调用错误: {e}")
        if 'response' in locals():
            print(f"接口响应状态码: {response.status_code}")
            print(f"接口响应内容: {response.text[:500]}")
        return None
		
def call_ai_image(image_url, prompt):
    """调用AI分析图片并生成3D设计（保留原有功能）"""
    headers = {"Authorization": f"Bearer {VOLC_API_KEY}", "Content-Type": "application/json"}
    data = {
        "model": MODEL_NAME,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": image_url}},
                {"type": "text", "text": prompt}
            ]
        }],
        "max_tokens": 1000
    }
    try:
        response = requests.post(API_URL, headers=headers, json=data, timeout=80)
        response.raise_for_status()
        result = response.json()
        return result['choices'][0]['message']['content'][0]['text']
    except Exception as e:
        print(f"图片AI接口错误: {e}")
        if 'response' in locals():
            print(f"响应状态码: {response.status_code}")
            print(f"响应内容: {response.text[:500]}")
        return None

# ---------- 第六步：API路由定义 ----------
@app.route('/api/generate_design', methods=['POST'])
def generate_design():
    """文图生成接口：返回AI文本+预设图片"""
    data = request.get_json()
    prompt = data.get('prompt', '').strip()
    
    # 校验输入
    if not prompt:
        return jsonify({"error": "请输入设计描述"}), 400
    
    # 1. 优先调用AI生成文本
    ai_result = call_ai_text(prompt)
    
    # 2. 匹配预设风格（关键词匹配）
    matched_key = "默认"
    for key in design_img_map.keys():
        if key != "默认" and key in prompt:
            matched_key = key
            break
    preset_data = design_img_map[matched_key]
    
    # 3. 组装返回结果（AI文本优先，失败用预设）
    final_text = ai_result if ai_result else preset_data["text"]
    
    # 替换generate_design里的return部分
    return jsonify({
        "design_text": final_text,
        "design_img": f"http://localhost:5000{preset_data['img']}",  # 加完整域名
        "error": None
    })
# 新增：图片访问专用路由（彻底解决404）
import os
from flask import send_file

@app.route('/get_img/<img_name>')
def get_img(img_name):
    # 拼接图片完整路径（基于ex4目录）
    img_path = os.path.join(os.path.dirname(__file__), 'img', img_name)
    # 检查图片是否存在
    if os.path.exists(img_path):
        return send_file(img_path)
    else:
        return "图片不存在", 404
		
		
@app.route('/api/image_to_3d', methods=['POST'])
def image_to_3d():
    """图生3D接口（保留原有功能）"""
    data = request.get_json()
    image_url = data.get('image_url', '')
    text_prompt = data.get('text', '根据这张串珠设计图，生成详细的3D建模参考和制作步骤')
    
    if not image_url:
        return jsonify({"error": "请提供图片URL"}), 400
    
    result = call_ai_image(image_url, text_prompt)
    if result:
        return jsonify({"result": result})
    return jsonify({"error": "图片分析失败"}), 500

# 健康检查接口
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "ok",
        "service": "珠语者AI后端",
        "endpoints": {
            "generate_design": "POST /api/generate_design",
            "image_to_3d": "POST /api/image_to_3d"
        }
    })

# ---------- 页面访问路由 ----------
@app.route('/')
def home():
    """首页访问"""
    return app.send_static_file('index.html')

@app.route('/text-to-image')
def text_to_image_page():
    """文图生成页面访问"""
    return app.send_static_file('text-to-image.html')

@app.route('/image-to-3d')
def image_to_3d_page():
    """图生3D页面访问"""
    return app.send_static_file('image-to-3d.html')

@app.route('/customize')
def customize_page():
    """个性定制页面访问"""
    return app.send_static_file('customize.html')

# ---------- 启动服务器 ----------
if __name__ == '__main__':
    print("=" * 60)
    print("🔥 珠语者AI后端启动成功！")
    print(f"📡 模型: {MODEL_NAME}")
    print("📝 文字生成接口: POST http://localhost:5000/api/generate_design")
    print("🖼️  图片3D接口: POST http://localhost:5000/api/image_to_3d")
    print("💡 健康检查: GET http://localhost:5000/api/health")
    print("🌐 页面访问: http://localhost:5000/ (首页) | http://localhost:5000/text-to-image (文图生成)")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)