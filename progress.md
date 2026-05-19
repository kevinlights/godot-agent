# Project Progress

## 1. Convert html to markdown
- use beautifulsoup to parse html files
- use markdownify to convert to markdown
- save to markdown files
- use multithreading to speed up the conversion
- use tqdm bar to show the progress

## 2. clean markdown files
- 使用正则表达式或AST解析器进行批量清洗
- 清理多余空行：采用“连续一行空行则删除，连续两行空行则保留一行”的策略，保持段落分隔清晰
- 提取文件的相对目录的路径，生成如 “产品手册 > 安装指南 > Windows版” 的面包屑路径，保存到元数据中
- save to new markdown files
- use multithreading to speed up the cleaning
- use tqdm bar to show the progress
