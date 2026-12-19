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

## 新增实验与结果字段

以下命令在 CourseEvidence 目录运行。建议使用副本，重算会更新同名 JSON 结果文件。

- `python experiments.py` 使用 paired_scores.json 和原模型重新计算 experiments.json。每条分数记录依次为问题编号、目标文档、首位文档和相似度。固定模型及词项匹配结果会重新核验。
- `python experiments.py --train` 用三种负例策略和 42 至 46 五个随机种子重建逐题分数、验证原实验并重算统计。每种策略仅改变英文释义的负例选择。previous 取上一条，random 每步从其余 11 条均匀抽取，topic 每步从同组另外 2 条均匀抽取。
- `python -m unittest -v test_demo test_experiments` 检查网页接口、逐题记录、路径、统计和错误分类。
- 表 2 的 positive 只使用正文，得分大于零才回答。tuned 在此基础上分别搜索 0 至 0.70 的阈值，步长 0.01，取正确决策最多且阈值最大的方案。raw 为原题，masked 为移除指定术语的题目。原版网页的标题匹配和粗网格数据仍见 seeds.json。
- previous-lex 中三项为准确率差及 95% 区间的下、上限，单位为百分点。先逐题平均种子结果，再以概念为单位配对有放回重抽 12 组，固定两道库外题。重复 10000 次，随机种子 2026，取排序后第 250 和 9750 项。区间只描述当前分组、固定验证集和已训练模型下的不确定性。
- 表 3 对应 retrieval。表 4 原数据见 audit.json，新增改写见 heldout，核查阈值的单因素变化见 audit_sensitivity。表 5 和覆盖率图对应 probe.sweep。数组依次为正确引用、正确拒答、误引、误拒，前两项相加即总正确数。覆盖率低于指定下限则额外拒答。
- extra_cases.py 收录训练后构造的 12 条英文释义及 12 对变式问题，标签按定义内容及文档缺失信息设定。训练使用过的 claim 只作一致性自检。两批新增样本均未参与训练或检索阈值选择，也未经过独立人工评定。
