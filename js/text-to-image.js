// 文图生成页面核心交互逻辑（适配图片展示容器）
document.querySelector('#generate-btn').addEventListener('click', async function() {
    // 获取页面元素（匹配HTML里的ID）
    const textarea = document.querySelector('textarea');
    const generateBtn = this;
    const progressContainer = document.querySelector('.progress-container');
    const progressFill = document.querySelector('.progress-fill');
    // 新增：结果展示容器
    const resultContainer = document.getElementById('resultContainer');
    const resultText = document.getElementById('resultText');
    const resultImg = document.getElementById('resultImg');

    const userInput = textarea.value.trim();
    // 输入校验
    if (!userInput) {
        alert('请输入设计描述！');
        return;
    }

    // 1. 按钮和进度条状态初始化
    generateBtn.disabled = true;
    generateBtn.textContent = '生成中...';
    progressContainer.style.display = 'block';
    progressFill.style.width = '0%';
    // 隐藏上一次的结果
    resultContainer.style.display = 'none';

    // 模拟进度条动画（提升体验）
    let progress = 0;
    const progressInterval = setInterval(() => {
        progress += 2;
        progressFill.style.width = progress + '%';
        if (progress >= 90) { // 到90%等待真实结果
            clearInterval(progressInterval);
        }
    }, 30);

    // 2. 调用后端API
    try {
        console.log('调用AI接口生成设计...');
        const response = await fetch('http://localhost:5000/api/generate_design', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt: userInput })
        });

        clearInterval(progressInterval);
        progressFill.style.width = '100%';

        if (response.ok) {
            const data = await response.json();
            // 兼容新旧字段：优先取design_text，兼容旧的result
            const resultTextContent = data.design_text || data.result;
            const resultImgSrc = data.design_img || '';
            // 显示AI生成的文字+图片
            displayResult(resultTextContent, resultImgSrc);
            console.log('✅ AI接口调用成功');
        } else {
            // API返回错误，使用模拟数据
            console.warn('API返回错误，使用演示数据');
            useMockData(userInput);
        }
    } catch (error) {
        // 网络错误，使用模拟数据
        clearInterval(progressInterval);
        console.error('网络请求失败，使用演示数据:', error);
        useMockData(userInput);
    } finally {
        // 恢复按钮状态
        setTimeout(() => {
            generateBtn.disabled = false;
            generateBtn.textContent = '生成设计图';
            progressContainer.style.display = 'none';
        }, 500);
    }

    // 3. 结果展示函数（填充文字+图片）
   function displayResult(resultTextContent, resultImgSrc = '') {
       resultContainer.style.display = 'block';
       // 清理文字冗余符号
       const cleanText = resultTextContent.replace(/\*\*/g, "").replace(/\\n/g, "\n");
       resultText.textContent = cleanText;
       
       if (resultImgSrc) {
           // 直接用后端返回的路径（不再重复加前缀，Flask会自动处理）
           console.log("当前图片路径：", resultImgSrc);
           resultImg.src = resultImgSrc;
           resultImg.style.display = 'block';
           resultImg.style.width = "300px"; // 强制显示宽度
       } else {
           resultImg.style.display = 'none';
       }
   }

    // 4. 模拟数据函数（无海洋，仅保留指定风格）
    function useMockData(input) {
        progressFill.style.width = '100%';
        console.log('使用演示模式数据');
        
        // 匹配模拟图片路径
        // 匹配模拟图片路径（适配新路由）
        let mockImg = '';
        const lowerInput = input.toLowerCase();
        if (lowerInput.includes('中国风') || lowerInput.includes('红色')) {
            mockImg = 'img/china_style.jpg';
        } else if (lowerInput.includes('简约') || lowerInput.includes('日常')) {
            mockImg = 'img/simple_style.jpg';
        } else if (lowerInput.includes('复古')) {
            mockImg = 'img/retro_style.jpg';
        } else if (lowerInput.includes('七彩')) {
            mockImg = 'img/colorful_style.jpg';
        } else if (lowerInput.includes('民族')) {
            mockImg = 'img/ethnic_style.jpg';
        } else {
            mockImg = 'img/china_style.jpg'; // 默认
        }

        // 匹配模拟文字（无海洋）
        let mockResult;
        if (lowerInput.includes('中国风') || lowerInput.includes('红色')) {
            mockResult = `【AI设计生成】

主题：赤玉平安手链

设计灵感：汲取传统中国结与红色玉石元素，寓意吉祥平安。

材料清单：
- 朱红色玛瑙圆珠 (8mm) x 18颗
- 金色貔貅吊坠 x 1个
- 中国结线 (72号玉线) 红色约50cm
- 小颗金色隔珠 x 8颗

制作步骤：
1. 以金刚结起头，穿入一颗金隔珠。
2. 依次穿入玛瑙珠与金隔珠，在正中央穿上貔貅吊坠。
3. 采用对称编法完成另一侧。
4. 用平结收尾，可调节手链长度。`;
        } else if (lowerInput.includes('简约') || lowerInput.includes('日常')) {
            mockResult = `【AI设计生成】

主题：简约双层细手链

设计灵感：极细的双层设计，适合日常佩戴，低调精致。

材料清单：
- 浅灰色磨砂米珠 (2mm) x 约120颗
- 银色龙虾扣 x 1个
- 透明鱼线 (0.3mm) 约60cm
- 2mm银色延长链

制作步骤：
1. 剪两段鱼线，分别穿入龙虾扣的两端。
2. 在两条线上均匀穿入米珠，保持长度一致。
3. 穿完后，将线尾固定在延长链上，剪去多余鱼线并用打火机轻燎线头固定。`;
        } else if (lowerInput.includes('复古')) {
            mockResult = `【AI设计生成】

主题：焦糖复古手链

设计灵感：复刻复古港风，焦糖色琉璃珠搭配做旧铜饰，氛围感拉满。

材料清单：
- 焦糖色琉璃珠 (10mm) x 20颗
- 做旧铜隔珠 (6mm) x 10颗
- 牛皮绳 (2mm) 约50cm
- 复古铜搭扣 x 1个

制作步骤：
1. 牛皮绳穿入搭扣，打节固定。
2. 按“琉璃珠+铜隔珠”循环穿入，共20组。
3. 另一端穿入搭扣，调整长度后打双节固定。`;
        } else if (lowerInput.includes('七彩')) {
            mockResult = `【AI设计生成】

主题：彩虹渐变项链

设计灵感：以彩虹光谱为灵感，渐变配色充满活力。

材料清单：
- 彩虹色亚克力珠 (6mm) x 30颗
- 透明米珠 (2mm) x 50颗
- 银色五角星吊坠 x 1个
- 弹力线 (0.6mm) 约60cm

制作步骤：
1. 弹力线对折，穿入五角星吊坠作为中心。
2. 向两侧对称穿入渐变亚克力珠，间隔米珠。
3. 穿至合适长度后，打3个死结，剪去多余线头。`;
        } else if (lowerInput.includes('民族')) {
            mockResult = `【AI设计生成】

主题：藏式民族风套装

设计灵感：融合藏式松石与蜜蜡元素，搭配编织流苏。

材料清单：
- 藏式松石珠 (8mm) x 15颗
- 蜜蜡珠 (10mm) x 8颗
- 编织流苏 x 2个
- 牛皮绳 (3mm) 约80cm

制作步骤：
1. 牛皮绳编织成基础手绳，穿入松石珠与蜜蜡珠。
2. 两端固定流苏，调整长度。
3. 同款设计缩编为项链，形成套装。`;
        } else {
            // 默认通用结果
            mockResult = `【AI设计生成】

主题：您的专属定制手链

基于您的创意“${input}”，AI智能推荐以下方案：

设计思路：采用混合珠型（圆形、管状）与中性色调（米白、浅咖、深灰），打造一款适合多种场合的百搭单品。

建议材料：混合材质珠子（如木头、陶瓷）、皮质手绳或弹力线。

温馨提示：您可以尝试更具体的描述，如“适合夏天佩戴的”、“带有星星吊坠的”，以获得更精准的设计。`;
        }
        
        // 显示模拟结果（文字+图片）
        displayResult(`（演示模式）${mockResult}`, mockImg);
    }
});

// 新增：点击关键词标签自动填充输入框
document.querySelectorAll('.tag').forEach(tag => {
    tag.addEventListener('click', function() {
        const textarea = document.querySelector('textarea');
        textarea.value = this.dataset.tag;
    });
});