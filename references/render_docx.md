# 工作流程

1. 优先进行视觉层面的检查（版式、表格、图形）。
   - 若系统具备 `soffice` 和 `pdftoppm`，则将 DOCX 转换为 PDF，再转为 PNG。
   - 或使用 `scripts/render_docx.py`（依赖 `pdf2image` 与 Poppler）。
   - 若上述工具不可用，则安装它们。
2. 使用 `python-docx` 进行编辑和结构化生成（标题、样式、表格、列表）。
3. 每次重要修改后，重新渲染并检查页面。
4. 若无法进行视觉检查，则退而使用 `python-docx` 提取文本，并明确指出版式风险。
5. 中间产物需有序管理，并在最终确认后清理。

# 临时与输出规范

- 中间文件统一存放于 `tmp/docs/`，完成后删除。
- 最终 DOCX 和交付文件写入 `output/docs/`。

# 依赖（如缺失需安装）

优先在 skill 根目录运行：

```bash
python3 scripts/setup_environment.py
```

优先使用 `uv` 进行依赖管理。

Python 依赖：

```bash
uv pip install python-docx pdf2image
```

若无 `uv`：

```bash
python3 -m pip install python-docx pdf2image
```

系统工具（用于渲染）：

```bash
# macOS (Homebrew)
brew install libreoffice poppler

# Ubuntu/Debian
sudo apt-get install -y libreoffice poppler-utils
```

若当前环境无法安装依赖，应明确告知缺失项，并说明本地安装方式。

## 环境

无必须的环境变量。

## 渲染命令

DOCX -> PDF：

```bash
soffice -env:UserInstallation=file:///tmp/lo_profile_$$ --headless --convert-to pdf --outdir $OUTDIR $INPUT_DOCX
```

PDF -> PNG：

```bash
pdftoppm -png $OUTDIR/$BASENAME.pdf $OUTDIR/$BASENAME
```

内置脚本：

```bash
python3 scripts/render_docx.py /path/to/file.docx --output_dir /tmp/docx_pages
```

## 质量要求

- 输出应为可直接交付的文档：排版一致，间距合理，层级清晰。
- 避免格式问题：文本截断、重叠、表格破损、字符不可读、默认模板痕迹。
- 图表与表格需在渲染页面中清晰可读，且对齐正确。
- 仅使用 ASCII 连字符，避免 U+2011 等 Unicode 变体。
- 引用与参考必须可读，禁止保留工具标记或占位符。

## 最终检查

- 交付前必须以 100% 缩放逐页检查渲染结果。
- 若存在间距、对齐或分页问题，修正后重新渲染。
- 确认无残留文件（临时文件、重复渲染结果），除非用户要求保留。
