# 网络配置基线检查工具

一个用于**网络设备配置基线核查**的 Python 工具，支持通过 Excel 定义规则，对设备配置文本进行批量检查，并输出 CSV/Excel 报告。

当前提供两种使用方式：
- 命令行（CLI）
- 图形界面（Tkinter GUI）

---

## 1. 功能概览

- 从 Excel 加载基线规则（可按厂商、规则类型进行检查）
- 自动识别设备厂商（Huawei / H3C / Cisco / Unknown）
- 支持单文件或目录批量检查（可递归）
- 生成检查汇总与明细报告：
  - `summary.csv`
  - `detail.xlsx`（含 Summary / Details / FailedOnly）
- 内置模板生成功能，快速创建规则 Excel

---

## 2. 项目结构

```text
网络配置基线检查/
├─ main.py                        # CLI 入口
├─ main_gui.py                    # GUI 入口
├─ requirements.txt               # 依赖
├─ baseline_checker/
│  ├─ app.py                      # 应用编排
│  ├─ cli.py                      # CLI 参数定义
│  ├─ gui.py                      # GUI 实现
│  ├─ constants.py                # 常量定义
│  ├─ loaders/                    # 规则与配置加载
│  ├─ parsers/                    # 厂商识别
│  ├─ rules/                      # 规则引擎与处理器
│  ├─ reporters/                  # 报告输出
│  └─ utils/                      # 工具函数
└─ output/                        # 默认输出目录
```

---

## 3. 环境与依赖

### 3.1 Python 版本

建议 Python 3.10+。

### 3.2 安装依赖

```bash
pip install -r requirements.txt
```

`requirements.txt` 当前依赖：
- pandas>=2.0.0
- openpyxl>=3.1.0

---

## 4. 快速开始（CLI）

> 先进入项目目录：`网络配置基线检查`

### 4.1 查看帮助

```bash
python main.py -h
```

### 4.2 生成规则模板

```bash
python main.py --init-template output/template_check.xlsx
```

### 4.3 执行基线检查

```bash
python main.py \
  --rules-excel 思科网络设备标准化配置.xlsx \
  --sheet baseline_rules \
  --configs . \
  --recursive \
  --output-dir output
```

### 4.4 常用参数

| 参数 | 说明 | 默认值 |
|---|---|---|
| `--rules-excel` | 规则 Excel 文件路径 | 无（必填，执行检查时） |
| `--sheet` | 规则 sheet 名称 | `baseline_rules` |
| `--configs` | 配置文件或目录路径 | 无（必填，执行检查时） |
| `--recursive` | 当 configs 为目录时递归扫描 | `False` |
| `--output-dir` | 输出目录 | `output` |
| `--init-template` | 生成模板后退出 | 无 |

> 提示：配置目录建议只放 `.log/.txt/.cfg/.conf` 设备配置文件，避免无关文件被误纳入检查。

---

## 5. 使用图形界面（GUI）

```bash
python main_gui.py
```

GUI 支持：
- 选择规则 Excel、Sheet、配置文件/目录、输出目录
- 一键生成模板
- 异步执行检查（避免界面卡死）
- 展示 TOTAL / PASS / FAIL / SKIP / ERROR 统计和日志

---

## 6. 规则 Excel 说明

默认 sheet：`baseline_rules`。

### 6.1 规则列（模板字段）

`rule_id, rule_name, enabled, vendor_scope, severity, rule_type, target_scope, match_content, regex_pattern, block_start_regex, block_end_regex, capture_regex, capture_group, compare_operator, expected_value, value_type, description, remediation`

### 6.2 支持厂商

- `all`
- `huawei`
- `h3c`
- `cisco`
- `unknown`

### 6.3 支持规则类型

| rule_type | 含义 | 必填关键字段 |
|---|---|---|
| `contains` | 配置必须包含指定文本 | `match_content` |
| `not_contains` | 配置必须不包含指定文本 | `match_content` |
| `regex_exists` | 必须命中正则 | `regex_pattern` |
| `regex_not_exists` | 必须不命中正则 | `regex_pattern` |
| `regex_capture_compare` | 正则捕获后做比较 | `capture_regex`, `compare_operator`, `expected_value` |
| `block_contains` | 匹配块内必须包含文本 | `block_start_regex`, `match_content` |

`regex_capture_compare` 补充约束：
- `compare_operator` 支持：`==`, `!=`, `>`, `>=`, `<`, `<=`
- `value_type` 支持：`str`, `int`, `float`
- `capture_group` 默认 `1`

---

## 7. 报告输出说明

执行完成后，在输出目录生成：

1. `summary.csv`
   - 按设备 + 厂商 + 状态聚合统计

2. `detail.xlsx`
   - `Summary`：汇总统计
   - `Details`：全部检查明细
   - `FailedOnly`：仅失败项

状态含义：
- `PASS`：规则通过
- `FAIL`：规则不通过
- `SKIP`：规则不适用（例如厂商不匹配）
- `ERROR`：规则执行异常

---

## 8. 厂商识别逻辑（简述）

当前基于关键字打分的启发式识别：
- Cisco 关键词示例：`service password-encryption`, `line vty`, `hostname`
- Huawei 关键词示例：`stelnet server enable`, `user-interface vty`, `sysname`
- H3C 关键词示例：`telnet server enable`, `line vty`, `password-recovery`

若未命中有效特征，识别为 `unknown`。

---

## 9. 常见问题

### 9.1 提示 `Python was not found`

说明系统未正确配置 Python。请安装 Python 3，并确保 `python` 或 `py` 命令可用。

### 9.2 规则文件读取失败

- 检查文件路径是否正确
- 检查 Sheet 名是否与 `--sheet` 一致
- 检查是否安装 `openpyxl`

### 9.3 配置文件读取乱码

工具会按 `utf-8 / gb18030 / gbk / utf-16` 尝试解码，若仍失败，请确认原始文件编码。

---

## 10. 版本

当前版本：`0.1.0`
