# Anki Flashcard Maker

一个自动化的英文单词卡片生成工具，使用有道词典爬取数据，并导出为 Anki 学习卡片。

## 功能特性

- 🔍 **自动爬取** - 从有道词典获取单词的音标、释义、例句和发音
- 📝 **手动编辑** - 在生成卡片前可以预览并编辑所有内容
- 🎵 **音频支持** - 自动下载单词的美式英语发音
- 📦 **批量导出** - 生成 Anki 支持的 `.apkg` 格式卡片包
- 🎨 **美观样式** - 内置精美的卡片 CSS 样式

## 系统要求

- Python 3.8+
- Windows / macOS / Linux
- Anki (用于导入和学习卡片)

## 安装

1. **克隆或下载项目**
```bash
git clone https://github.com/yourusername/anki-flashcard-maker.git
cd anki-flashcard-maker
```

2. **创建虚拟环境** (推荐)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

## 使用方法

1. **启动应用**
```bash
python src/main.py
```

2. **输入单词**
   - 在搜索框输入英文单词
   - 按 Enter 或点击"搜索并抓取"按钮

3. **编辑内容**
   - 应用自动获取单词的音标、释义和例句
   - 可以直接在预览区编辑任何内容

4. **生成卡片**
   - 点击"加入待生成列表"将单词添加到列表
   - 输入 Deck 名称（默认为 "My Python Vocab"）
   - 点击"导出为 .apkg"生成卡片包

5. **导入到 Anki**
   - 在 Anki 中选择 File → Import
   - 选择生成的 `.apkg` 文件
   - 卡片会自动导入到你的 Anki 库

## 项目结构

```
anki-flashcard-maker/
├── src/
│   └── main.py           # 主应用程序
├── data/                 # 数据存储目录
├── requirements.txt      # Python 依赖
├── .gitignore           # Git 忽略文件配置
└── README.md            # 项目文档
```

## 环境与启动

- **环境搭建（PowerShell 推荐）**: 在仓库根目录运行:

```powershell
# 创建虚拟环境并安装依赖
.\scripts\setup_env.ps1

# 如果需要重新创建虚拟环境
.\scripts\setup_env.ps1 -Recreate
```

- **一键启动（PowerShell）**: 启动应用:

```powershell
.\scripts\start.ps1
# 可传递参数：.\scripts\start.ps1 -- arg1 arg2
```

- **一键启动（命令行/批处理）**: 在 cmd 中运行:

```bat
.\scripts\start.bat
```

脚本位置： [scripts/setup_env.ps1](scripts/setup_env.ps1#L1-L200), [scripts/start.ps1](scripts/start.ps1#L1-L200), [scripts/start.bat](scripts/start.bat#L1-L200)

说明：脚本默认在项目根目录创建 `.venv` 虚拟环境并使用 `requirements.txt` 安装依赖。若你的习惯是使用其他虚拟环境名称或管理工具（如 conda），可手动替换相应命令。
## 技术栈

- **Tkinter** - GUI 框架
- **Requests** - HTTP 库
- **BeautifulSoup** - HTML 解析
- **genanki** - Anki 卡片生成库
- **Threading** - 多线程支持

## 注意事项

### 爬虫限制
- 建议在两次请求之间添加延迟，避免被有道词典限流
- 大量连续爬取可能被 IP 临时封禁

### 网页结构变更
- 有道词典经常更新前端代码，可能导致选择器失效
- 如果某些字段为空，请检查网页结构是否改变

### 音频下载
- 某些单词可能没有发音文件
- 下载音频需要网络连接

## 已知问题

1. HTML 解析逻辑依赖网页结构，可能在网站更新后失效
2. 缺少请求重试机制和反爬虫对策
3. 没有 API 限流控制

## 改进计划

- [ ] 添加请求延迟和重试机制
- [ ] 支持多个词典源
- [ ] 添加数据缓存功能
- [ ] 改进错误处理和日志记录
- [ ] 添加配置文件支持


## 贡献

欢迎提交 Issue 和 Pull Request！

## 常见问题 (FAQ)

**Q: 为什么提示"未找到单词"？**
A: 可能是网络连接问题或有道词典服务异常。请检查网络并稍后再试。

**Q: 如何批量导入多个单词？**
A: 逐个搜索并添加到列表，最后一次性导出即可。

**Q: 导出的 `.apkg` 文件在哪里？**
A: 在项目根目录。可以直接用 Anki 打开或导入。

## License

本项目采用 **MIT License** 开源协议。

MIT License 允许你：
- ✅ 商业使用
- ✅ 修改代码
- ✅ 分发代码
- ✅ 私人使用

条件：
- 📋 保留所有许可证和版权声明

详见 [LICENSE](LICENSE) 文件。

---

**简说：** 你可以自由地使用、修改和分享本项目，只需保留原始的许可证声明即可。