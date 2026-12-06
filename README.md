# KWIC 双架构（变更后）

姓名：唐远航  
学号：2026140745

## 运行环境

Python 3.10+。程序和测试仅使用标准库，无需安装第三方依赖。在本目录执行下列命令。

## 文件输入

```powershell
python -m kwic --arch pipe --mode file --in data/sample.txt --out output-pipe.txt
python -m kwic --arch shared --mode file --in data/sample.txt --out output-shared.txt
```

`pipe` 为管道-过滤器实现，`shared` 为主程序-子程序＋共享数据实现。`--in` 和 `--out` 分别指定输入、输出路径。

## Socket 输入

启动服务端，可用 `--arch shared` 切换架构：

```powershell
python -m kwic --arch pipe --mode socket --host 127.0.0.1 --port 12345 --out output-socket.txt
```

另开终端发送多行：

```powershell
python -c "import socket; s=socket.create_connection(('127.0.0.1',12345)); s.sendall('Hello World\nI am Yoda\n'.encode()); s.close()"
```

服务端接收一次连接，读取全部行至 EOF 后处理并输出。客户端发送完成后须关闭写端或连接。

## 新增需求：可选去重

在两种架构和两种输入模式下均可添加 `--unique`：

```powershell
python -m kwic --arch pipe --mode file --in data/sample.txt --out output-unique.txt --unique
python -m kwic --arch shared --mode socket --port 12345 --out output-unique-socket.txt --unique
```

按完整移位行的 `casefold()` 键去重，保留首次生成的原始拼写，再按原规则排序。不开启时仍保留全部移位，兼容基础版。例如输入 `a A` 与 `A a` 两行，默认输出四条；开启去重只输出 `a A` 一条。

## 输入输出契约

- UTF-8 输入，允许流开头 BOM；按 Unicode 空白分词，忽略空行。
- 每个非空行逐词生成全部循环移位，以单空格连接，默认保留重复项；`--unique` 开启整行去重。
- 按 `str.casefold` 忽略大小写稳定排序，同键保持输入与移位生成顺序。
- UTF-8 无 BOM 输出，LF 换行，每条末尾一个 LF；空输入输出空文件。

## 测试

```powershell
python -m unittest discover -s tests -v
```

8 项测试覆盖基础功能、题目示例精确输出、默认行为兼容、去重边界与首次拼写、Unicode casefold，以及两版文件与 Socket 去重输出一致性。当前通过记录见 `evidence/changed-tests.txt`；基础版记录保留在 `evidence/baseline-tests.txt`。题目示例期望输出为 `data/sample.expected.txt`。

## 目录

- `kwic/`：两种架构源码、命令行入口及输入适配。
- `tests/`：基础功能与变更回归测试。
- `data/`：示例输入与期望输出。
- `docs/架构设计文档.pdf`：更新后的架构设计文档。
- `docs/变更实测记录.md`：变更需求、改动量、实际用时边界与分析。
- `docs/性能决策报告.pdf`：四档性能曲线与四问分析、百万行补测。
- `evidence/`：前后测试输出、变更补丁/统计/计时和性能原始数据。
- `benchmark.py`、`requirements-benchmark.txt`：性能测量脚本及其依赖，程序运行和单元测试不需要这些依赖。

## 性能复现

```powershell
python -m pip install -r requirements-benchmark.txt
python benchmark.py
python benchmark.py --million
```

四档各 5 次，百万行各 3 次，结果写入 `evidence/performance/`，再次执行会覆盖同名测量文件。输入由脚本生成，采用每行固定 6 词的确定性自建数据；教师统一数据尚未提供。测量对象为变更后代码关闭去重的默认模式，源码哈希、环境和逐次结果均保存。Windows 峰值内存使用 peak_wset，其他系统会明确报错。

## 基线与变更复核

基础版保留在 `kwic-baseline` 标签，当前工作区为变更后待检查版，尚未创建变更提交。

```powershell
git diff --numstat kwic-baseline -- kwic tests
git diff kwic-baseline -- kwic tests
```

变更用时记录为复用既有方案后的自动改写和检查时间，不包含此前从零设计，也不代表人工维护全过程；完整边界见变更实测记录。若检查后修改源码，需同步更新测试、统计及受影响的性能数据。

## AI 工具使用说明

AI进行辅助编码，其余工作由我独立完成。所有数值取自实际执行，测试数据由于老师没有上传，选用自建数据进行测试。基础版历史保持原样。
