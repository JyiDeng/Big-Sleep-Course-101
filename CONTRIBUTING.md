# 参与改进

欢迎提供新的反例、复算记录、讲义修订和原图出处。请把未公开数据和个人记录留在本地。

## 内容修订

先写出你想改的判断，指出哪一个具体输入或比较能够检验它。新增案例请区分人工构造的教学数据、真实实验和仍未验证的想法。引用研究时请附原论文或课程链接，并写清样本和限制。

若要补充原图出处，请只提供公开可验证的原帖链接和署名线索。无需将图片本身上传到本项目。

## 运行和构建

在项目根目录执行。计分和测试只用 Python 标准库。重建阅读网页才需要安装 Markdown 解析器。

```sh
python3 practice/score.py
python3 -m unittest discover -s practice -p 'test_*.py' -v
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
.venv/bin/python tools/build.py
.venv/bin/python tools/check.py
```

如果本机已安装 Chrome 和 Python 版 Playwright，还可以在项目根目录运行两组浏览器测试。第一组检查桌面布局和导航，第二组检查图表数值、手机和桌面上的填写与下载，以及第四章的用时计算。

```sh
python3 tools/check_viewport.py
python3 tools/check_exercises.py
```

主课在 reading 目录。原版教学案例、工作表和复算练习分别放在 chapters、worksheets、practice 目录中。修改数据请同步核对 DATA.md 中的来源和单位。请优先修改原文，再重新构建 docs 中的 HTML。网页模板由 tools/build.py 生成，样式与互动程序分别在 docs 的 CSS 和 JavaScript 文件中。下载后可直接用浏览器打开 docs/index.html。

提交前请核对生成的页面与原文，保留原始数据、对照条件和未通过的案例。请勿提交本地私人目录、访问凭据和未获许可的素材。

## 许可

提交你有权分享的内容。讲义、工作表和教学数据采用 [CC BY 4.0](LICENSE)。程序与网页实现采用 [MIT](LICENSE-CODE)。如果引用有独立许可的材料，请写明适用范围。
