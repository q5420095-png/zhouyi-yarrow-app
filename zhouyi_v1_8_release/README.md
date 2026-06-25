# 蓍草法起卦模拟器

这是一个基于 Streamlit 的《周易》蓍草法起卦模拟器，支持自动模拟和物理分草两种方式。

## 当前功能

- 自动模拟蓍草法起卦
- 物理分草模式：手动输入每一变的左堆数量
- 本卦、动爻、变卦显示
- 卦象卡片显示
- 64 卦卦辞/爻辞
- 64 卦白话解释
- 64 卦卦辞白话解释
- 384 爻白话解释
- 读卦结构提示
- 爻位解释提示
- 综合解释
- 十八变过程表
- Markdown / JSON 导出
- 本地历史记录

## 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

Windows 可以直接双击：

```text
start_app.bat
```

## 局域网访问

同一 Wi-Fi / 局域网内，可以双击：

```text
start_lan.bat
```

然后让别人访问：

```text
http://你的电脑IP:8501
```

注意：需要防火墙允许 8501 端口访问。

## 公网部署

如果希望别人通过公网链接直接访问，推荐：

1. 把本项目上传到 GitHub 仓库；
2. 打开 Streamlit Community Cloud；
3. 选择仓库和 `app.py`；
4. 部署后会得到一个公网访问链接。

## 文件说明

```text
app.py                         网页主程序
yarrow_core.py                  蓍草法核心算法
gua_data.json                   64卦卦辞/爻辞
gua_explain.json                64卦整体解释
gua_ci_explain.json             64卦卦辞白话解释
yao_explain.json                384爻白话解释
validate_*.py                   数据校验脚本
start_app.bat                   本地一键启动
start_lan.bat                   局域网访问启动
```

## 数据校验

```bash
python validate_gua_explain.py
python validate_gua_ci_explain.py
python validate_yao_explain.py
```

## 使用边界

本工具用于传统文化学习、起卦流程模拟、结构化反思和风险提示，不应作为医疗、法律、金融、升学、就业等重大决策的唯一依据。
