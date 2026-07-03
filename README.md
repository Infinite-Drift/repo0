# CSV Report Generator

一个功能强大的 Python 命令行工具，用于 CSV 数据的自动分析和生成 Markdown 格式的分析报告。

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![pytest](https://img.shields.io/badge/pytest-passing-brightgreen.svg)](tests/)

## 项目简介

CSV Report Generator 是一个轻量级但功能完整的数据分析工具，它可以：

- 📊 自动读取和验证 CSV 文件
- 📈 执行全面的数据统计分析（数值型和分类型列）
- 📉 自动生成可视化图表（缺失值、数值分布、分类频率）
- 📝 生成结构化的 Markdown 报告
- 🌍 支持中英文报告
- 🔍 检测重复行和缺失值

该工具特别适合快速探索性数据分析（EDA），帮助您快速了解数据集的基本特征。

## 功能特性

### 核心功能

- **CSV 文件读取与验证**
  - 支持 UTF-8 编码
  - 自动检测并报告错误（文件不存在、空文件、格式错误等）
  - 灵活的空值处理

- **数据概览分析**
  - 总行数、列数统计
  - 列名列表
  - 自动识别数值型和分类型列
  - 缺失值统计
  - 重复行检测

- **数值列统计分析**
  - 平均值（Mean）
  - 最大值/最小值（Max/Min）
  - 中位数（Median）
  - 标准差（Standard Deviation）
  - 有效值计数和缺失值计数

- **分类列统计分析**
  - 唯一值计数
  - 频率统计
  - Top N 最常见的类别
  - 完整频率分布

- **图表生成**（需要 matplotlib）
  - 缺失值柱状图
  - 数值分布直方图
  - 分类频率条形图
  - 自定义图表样式

- **Markdown 报告生成**
  - 结构化数据总览
  - 缺失值统计表格
  - 重复行统计
  - 数值列详细统计
  - 分类列频率分析
  - 图表引用
  - 分析结论摘要

## 项目结构

```
CSVReportGenerator/
├── main.py                 # CLI 入口点
├── requirements.txt        # Python 依赖
├── README.md              # 项目文档
├── CLAUDE.md              # Claude Code 配置
├── src/                   # 源代码模块
│   ├── __init__.py
│   ├── csv_reader.py      # CSV 读取和验证
│   ├── data_analyzer.py   # 统计分析逻辑
│   ├── chart_generator.py # 图表生成模块
│   ├── report_writer.py   # Markdown 报告生成
│   └── exceptions.py      # 自定义异常类
├── data/                  # 示例 CSV 文件
│   └── sample.csv
├── outputs/               # 生成的报告
├── charts/                # 生成的图表
└── tests/                 # 单元测试
    ├── __init__.py
    ├── conftest.py
    └── test_modules.py
```

## 安装方法

### 前置要求

- Python 3.8 或更高版本

### 安装步骤

1. **克隆或下载项目**

```bash
git clone <repository-url>
cd CSVReportGenerator
```

2. **安装依赖**

```bash
pip install -r requirements.txt
```

依赖项包括：
- `matplotlib>=3.5.0` - 用于图表生成
- `pytest>=7.0.0` - 用于运行测试
- `pytest-cov>=4.0.0` - 用于测试覆盖率

3. **验证安装**

```bash
python main.py --help
```

如果看到帮助信息，说明安装成功。

## 使用方法

### 基本用法

```bash
python main.py --input <input-csv> --output <output-report>
```

### 命令行参数

| 参数 | 简写 | 必需 | 默认值 | 描述 |
|------|------|------|--------|------|
| `--input` | `-i` | ✅ | - | 输入 CSV 文件路径 |
| `--output` | `-o` | ✅ | - | 输出 Markdown 报告文件路径 |
| `--lang` | - | ❌ | `zh` | 报告语言：`zh`（中文）或 `en`（英文） |
| `--charts-dir` | - | ❌ | `charts` | 图表保存目录 |
| `--no-charts` | - | ❌ | `False` | 跳过图表生成 |
| `--top-n` | - | ❌ | `10` | 显示的 Top N 分类数量 |
| `--verbose` | `-v` | ❌ | `False` | 启用详细输出 |

### 使用示例

#### 1. 基本使用（生成中文报告）

```bash
python main.py --input data/sample.csv --output outputs/report.md
```

#### 2. 生成英文报告

```bash
python main.py -i data/sample.csv -o outputs/report_en.md --lang en
```

#### 3. 自定义图表目录

```bash
python main.py -i data/sample.csv -o outputs/report.md --charts-dir my_charts
```

#### 4. 跳过图表生成

```bash
python main.py -i data/sample.csv -o outputs/report.md --no-charts
```

#### 5. 显示详细输出

```bash
python main.py -i data/sample.csv -o outputs/report.md --verbose
```

#### 6. 组合使用

```bash
python main.py \
  --input data/sample.csv \
  --output outputs/full_report.md \
  --lang en \
  --charts-dir visualizations \
  --top-n 15 \
  --verbose
```

## 测试

### 运行所有测试

```bash
pytest tests/
```

### 运行测试并显示详细输出

```bash
pytest tests/ -v
```

### 运行测试并生成覆盖率报告

```bash
pytest tests/ --cov=src --cov-report=html
```

### 运行特定测试类

```bash
pytest tests/test_modules.py::TestCSVReader -v
```

### 测试覆盖

测试套件包含以下测试场景：

- ✅ 文件不存在错误处理
- ✅ 空文件错误处理
- ✅ CSV 格式错误处理
- ✅ 缺失值数据分析
- ✅ 重复行检测
- ✅ 混合数据类型分析
- ✅ 单行/单列数据分析
- ✅ 纯数值/纯分类数据分析
- ✅ 图表生成功能
- ✅ 中英文报告生成

## 输入和输出示例

### 输入 CSV 示例

创建一个简单的 CSV 文件 `data/example.csv`：

```csv
name,age,salary,department,gender
Alice,30,50000,Engineering,Female
Bob,25,45000,Sales,Male
Charlie,35,60000,Engineering,Male
Diana,28,55000,Marketing,Female
Eve,32,,Engineering,Female
Frank,27,48000,Sales,Male
```

### 运行命令

```bash
python main.py --input data/example.csv --output outputs/example_report.md --verbose
```

### 控制台输出

```
[INFO] Reading CSV file: data/example.csv
[INFO] Successfully read 6 rows with 5 columns
[INFO] Analyzing data...
[INFO] Data overview: 6 rows, 5 columns
[INFO] Found 2 numeric columns
[INFO] Found 3 categorical columns
[INFO] Generating charts...
[INFO] Generating missing values chart...
[INFO] Chart saved: D:\Workspace0\CSVReportGenerator\charts\missing_values_chart.png
[INFO] Generating histogram for age...
[INFO] Chart saved: D:\Workspace0\CSVReportGenerator\charts\histogram_age.png
[INFO] Generating bar chart for department...
[INFO] Chart saved: D:\Workspace0\CSVReportGenerator\charts\categorical_department.png
[INFO] Generating Markdown report...

[SUCCESS] Report generated successfully!
[INFO] Report saved to: D:\Workspace0\CSVReportGenerator\outputs\example_report.md
[INFO] Charts generated: 3
       - D:\Workspace0\CSVReportGenerator\charts\missing_values_chart.png
       - D:\Workspace0\CSVReportGenerator\charts\histogram_age.png
       - D:\Workspace0\CSVReportGenerator\charts\categorical_department.png
[INFO] Summary:
       - Rows: 6
       - Columns: 5
       - Numeric columns: 2
       - Categorical columns: 3
       - Missing values: 1
       - Duplicate rows: 0
```

### 生成的 Markdown 报告示例

生成的 `outputs/example_report.md` 文件内容如下：

```markdown
# CSV 数据分析报告

**生成时间:** 2026-07-03 10:30:00



## 数据总览

| 数据行数 | 列数 |
|:---:|:---:|
| 6 | 5 |

**列名:**
`name`, `age`, `salary`, `department`, `gender`

**列类型:**
- `name`: 类别型
- `age`: 数值型
- `salary`: 数值型
- `department`: 类别型
- `gender`: 类别型


## 缺失值统计

| 列名 | 缺失值数量 | 缺失比例 |
|:---:|:---:|:---:|
| salary | 1 | 16.67% |


## 重复行统计

- **重复行数量:** 0
- **重复行比例:** 0.00%


## 数值列统计

### age

| 统计量 | 值 |
|:---|:---:|
| 平均值 | 29.5 |
| 最大值 | 35 |
| 最小值 | 25 |
| 中位数 | 29.0 |
| 标准差 | 3.3166 |
| 有效值数量 | 6 |
| 缺失值数量 | 0 |

![age 分布图](../charts/histogram_age.png)


### salary

| 统计量 | 值 |
|:---|:---:|
| 平均值 | 51600.0 |
| 最大值 | 60000 |
| 最小值 | 45000 |
| 中位数 | 50000.0 |
| 标准差 | 5477.2256 |
| 有效值数量 | 5 |
| 缺失值数量 | 1 |

![salary 分布图](../charts/histogram_salary.png)


## 分类列统计

### name

| 统计量 | 值 |
|:---|:---:|
| 唯一值数量 | 6 |
| 总数 | 6 |
| 缺失值数量 | 0 |

**Top 10 类别:**

| 类别 | 频次 | 比例 |
|:---|:---:|:---:|
| Alice | 1 | 16.67% |
| Bob | 1 | 16.67% |
| Charlie | 1 | 16.67% |
| Diana | 1 | 16.67% |
| Eve | 1 | 16.67% |
| Frank | 1 | 16.67% |

### department

| 统计量 | 值 |
|:---|:---:|
| 唯一值数量 | 3 |
| 总数 | 6 |
| 缺失值数量 | 0 |

**Top 10 类别:**

| 类别 | 频次 | 比例 |
|:---|:---:|:---:|
| Engineering | 3 | 50.00% |
| Sales | 2 | 33.33% |
| Marketing | 1 | 16.67% |

![department 频率分布](../charts/categorical_department.png)

### gender

| 统计量 | 值 |
|:---|:---:|
| 唯一值数量 | 2 |
| 总数 | 6 |
| 缺失值数量 | 0 |

**Top 10 类别:**

| 类别 | 频次 | 比例 |
|:---|:---:|:---:|
| Female | 3 | 50.00% |
| Male | 3 | 50.00% |


## 数据质量分析

![缺失值统计](../charts/missing_values_chart.png)

**数据质量摘要:**
- 数据完整性: 98.33% (70/71 个值有效)
- 唯一性: 100.00% (无重复行)
- 数值列占比: 40.00% (2/5 列)
- 分类列占比: 60.00% (3/5 列)

**建议:**
- `salary` 列存在 1 个缺失值，建议补充或删除
- 数据整体质量良好，无重复行


---
*本报告由 CSV Report Generator 自动生成*
```

## 常见问题

### 1. 如何处理大型 CSV 文件？

该工具使用流式读取 CSV 文件，可以处理较大的文件。但对于非常大的文件（>1GB），建议：
- 考虑使用 `--no-charts` 跳过图表生成
- 分批处理数据

### 2. 图表生成失败怎么办？

如果遇到图表生成错误：
- 确认 matplotlib 已正确安装：`pip install matplotlib`
- 使用 `--no-charts` 标志跳过图表生成
- 检查图表目录是否有写入权限

### 3. 支持哪些 CSV 格式？

- 标准 CSV 格式（逗号分隔）
- UTF-8 编码
- 支持引号包裹的字段
- 支持包含换行符的字段

### 4. 如何自定义统计指标？

目前工具提供标准统计指标。如需自定义：
1. 修改 `src/data_analyzer.py` 中的统计计算逻辑
2. 更新 `src/report_writer.py` 中的报告模板

### 5. 如何贡献代码？

欢迎贡献！请：
1. Fork 项目
2. 创建功能分支
3. 编写测试
4. 提交 Pull Request

## 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 作者

CSV Report Generator 开发团队

## 致谢

感谢以下开源项目：
- [matplotlib](https://matplotlib.org/) - 图表生成
- [pytest](https://docs.pytest.org/) - 测试框架