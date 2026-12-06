# KWIC 双架构（变更前）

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

## 输入输出契约

- UTF-8 输入，允许流开头 BOM；按 Unicode 空白分词，忽略空行。
- 每个非空行逐词生成全部循环移位，以单空格连接，保留重复项。
- 按 `str.casefold` 忽略大小写稳定排序，同键保持输入与移位生成顺序。
- UTF-8 无 BOM 输出，LF 换行，每条末尾一个 LF；空输入输出空文件。

## 测试

```powershell
python -m unittest discover -s tests -v
```

5 项测试覆盖移位边界、混合大小写稳定排序、Unicode 空白分词、两版结果一致性，以及真实 Socket 与文件输入输出一致性。通过记录见 `evidence/baseline-tests.txt`。题目示例的期望输出为 `data/sample.expected.txt`。

## 目录

- `kwic/`：两种架构源码、命令行入口及输入适配。
- `tests/`：变更前测试。
- `data/`：示例输入与期望输出。
- `docs/架构设计文档.pdf`：架构设计文档（变更前）。
- `evidence/baseline-tests.txt`：实际测试通过记录及验证环境。

## AI 工具使用说明

AI辅助编程，架构设计、风格对比论证、数据分析部分由我独立完成，没有使用ai辅助
