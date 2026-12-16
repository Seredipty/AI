# 跨语言课程问答中的证据检索与拒答

## 启动
请先解压整个 ZIP，保留所有文件。请勿直接在压缩包内双击。
Windows 双击 Start.bat，或在含 app.py 的文件夹打开终端执行 `python app.py`。若 python 命令无效，可试 `py -3 app.py`。
程序自动打开浏览器。若未打开，请复制终端输出的 127.0.0.1 本机地址。每次端口自动分配。按 Ctrl+C 结束。不要直接打开 index.html。
演示用 Python 3.9 及以上，仅需标准库。随附的是固定种子 42 的本地权重。网页只在本机提供服务，不上传输入。无需安装 PyTorch 就能进行演示。

## 复现
- `python study.py` 复核原题和删词题，重写 study.json，比较 BFS 和 A* 路径并扫描阈值。
- `python audit.py` 生成 audit.json，打印表 4、删词对比和由 seeds.json 汇总的初始化波动。
- `python -m unittest -v test_demo` 测试页面与本地接口，将 26 题的四个界面配置在两种输入条件下与逐题记录比较，另测 BFS 和逐句核查。
- 若需从头训练，在新的 Python 3.13 环境中执行 `python -m pip install torch==2.9.0`，再执行 `python replicate.py` 与 `python audit.py`。五次训练只更新 seeds.json，不改主演示权重。复现实验环境为 Windows、Python 3.13.5、PyTorch 2.9.0 CPU、2 线程。不同硬件或版本浮点差异可能触发种子 42 的严格相等自检。
- `python train.py 42` 会在当前目录重新生成 corpus.json 与 encoder.json。如需改种子建议使用副本，用完重新运行 study.py。界面默认阈值 0.4 对应随附版本。
- seed_data.py 是自编语料的生成脚本。engine.py、train.py、seed_data.py、corpus.json 和 encoder.json 承接前期跨语言课程问答项目。期末实验入口使用 study.py 的排序与阈值，调用 engine.py 的基础编码、词项和核查函数。旧版 Engine.query 中的可选模型接口和默认阈值未用于本实验。
- 每组测试 24 个库内问题和 2 个库外问题。gold 与 citation 一致计为正确，二者都为空代表正确拒答。hit3 仅计正分命中。trace 是出队顺序，path 是候选路径。误引数只统计给出文档且给错的情况。输出为资料原文，草稿核查是另一个任务。
- 题目和材料为小型课程练习，未经母语者审校。去重是在发现测试错误后增加的探索性实验。

## 独立评阅
review/sheet.tsv 可用电子表格软件按制表符打开。两位评阅者各用一份空白副本，只看问题与返回内容。每项填 1 代表是、0 代表否，不适用填 NA。已作答时评切题性和充分性，拒答时结合课程资料库评合理性。完成后再由汇总者按序号对照 review/key.tsv，分别报告各项有效分母、肯定比例和分歧条数。表内没有预填主观评分。若需重新制作，可将原 review 文件夹另行留存并改名，再运行 python review.py。
