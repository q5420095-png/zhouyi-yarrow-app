# Codex 交接说明

## 项目状态

当前稳定版本：v1.8 发布打包版。

本版本重点：

- 删除侧边栏调试路径和数据进度显示；
- 删除“显示十八变过程”复选框；
- 十八变过程固定展示，并集成进页面导航；
- 保留导出结果和历史记录；
- 形成可打包、可部署的 Streamlit 项目结构。

## 运行方式

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 不要轻易破坏的部分

- `yarrow_core.py` 中的蓍草法核心算法；
- `gua_data.json` 的 64 卦结构；
- `yao_explain.json` 的 384 爻结构；
- 自动起卦与物理分草两条流程；
- Markdown / JSON 导出；
- 历史记录保存。

## 后续建议任务

### 1. 工程重构

把 `app.py` 拆分为：

```text
app.py
ui_components.py
data_loader.py
reading_engine.py
history_manager.py
exporter.py
```

先拆数据读取和历史记录，不要一口气大改。

### 2. 前端体验

- 简洁模式 / 学习模式
- 历史记录卡片化
- 综合解释卡片化
- 移动端适配
- 页面内导航样式继续优化

### 3. AI 综合解释

建议保留三档：

```text
资料模式：只展示卦辞、爻辞、白话解释
规则模式：使用本地解释库生成综合解释
AI模式：调用本地或外部模型生成建议
```

默认仍使用规则模式。

## 测试要求

每次修改后至少测试：

- 自动起卦
- 物理分草
- 无动爻
- 一个动爻
- 多个动爻
- 六爻皆动
- Markdown 导出
- JSON 导出
- 历史记录保存
