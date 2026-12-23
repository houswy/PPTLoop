# 参与 PPTLoop

[English](CONTRIBUTING.md) · [项目首页](README.zh-CN.md)

欢迎提交能复现问题的小样本、讲清一类内容的设计经验、新增回归测试或范围明确的修复。预期行为有争议时可以先[提出 Issue](https://github.com/houswy/PPTLoop/issues/new/choose)，独立的小修复可直接提交 PR。

## 公开材料前

优先使用合成材料或有权分享的公开材料。检查演讲者备注、隐藏页、内嵌工作簿、文件属性、个人路径和截图。不要提交密钥、私人演示稿或未经许可的原始素材。引用他人的方法或项目时，附来源、说明借鉴内容，并披露与该项目的关系。

## 测试改动

在仓库根目录执行。标准库路径支持 Python 3.9 及以上版本，无法加载 Pillow 时跳过可选解码测试。

```bash
python3 -B -S skills/ppt-workflow/scripts/test_checks.py -v
```

完整文件测试建议使用 Python 3.12 或更新版本的独立环境。Windows 下可将 `.venv/bin/python` 换成虚拟环境的 `Scripts/python.exe`。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r tests/requirements.txt
.venv/bin/python -B skills/ppt-workflow/scripts/test_checks.py -v
.venv/bin/python -B -m unittest discover -s tests -v
```

测试在临时目录内生成 PPTX 和 PDF。装好依赖后无需联网、模型密钥或 Office。

## 提交 PR

1. 从最新的 `main` 建立独立分支。
2. 说明实际现象、预期结果和使用影响。检查器修复应提供一个故障样本和一个正常对照。
3. 保留标准库可用的基础路径。额外检查需明确启用，写清覆盖范围和边界。
4. 同步更新对应的中英文说明。调整制稿流程时，至少用两个不同用途的短稿试跑。版面变化尽量给出前后对照。
5. 写明运行过的命令、实际预览软件和未验证项。提交前完整复核改动，包括 AI 辅助生成的内容。

项目原创贡献采用仓库的 [MIT 许可证](LICENSE)。外部参考见[致谢](ACKNOWLEDGMENTS.zh-CN.md)。
