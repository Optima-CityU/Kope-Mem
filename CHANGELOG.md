# Changelog

## [0.1.0] — 初始版本

### 自定义记忆层
- **Journal 轨**：Markdown 叙事日志管理（`journal add/show`）
- **Case 轨**：ThoughtKernelCase 结构化记录管理
  - JSON 导入 / 扁平参数追加 / 查看 / 条件过滤 / 校验 / 链路重建
- **Baseline**：性能基线增删查改与趋势对比
- **Pattern**：优化模式库管理

### ReMe 引擎封装
- **compact**：对话上下文压缩
- **search**：语义检索（BM25 + 向量混合）+ 结构化字段过滤

### 守护进程
- **watch**：文件监听自动触发 compaction

### 技术基础
- Cyclopts CLI 命令树
- jsonschema Case 校验
- uv 包管理
