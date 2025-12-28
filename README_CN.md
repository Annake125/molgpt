# MolGPT vs DIFFUMOL 对比实验指南

[English](README.md) | 简体中文

本仓库包含MolGPT模型的实现，并提供了与DIFFUMOL模型进行公平对比实验的完整配置。

## 🎯 实验目标

使用MolGPT和DIFFUMOL ("Hitting stride by degrees: Fine grained molecular generation via diffusion") 在MOSES数据集上进行对比实验，确保参数设置一致以保证对比的有效性。

## 📁 新增文件

为了方便与DIFFUMOL进行对比实验，我们新增了以下文件：

| 文件 | 说明 |
|------|------|
| `QUICK_START.md` | ⚡ **从这里开始！** 快速开始指南（5分钟上手） |
| `DIFFUMOL_COMPARISON_GUIDE.md` | 📖 完整的对比实验指南（包含环境配置、训练、评估） |
| `config_comparison.json` | 📊 DIFFUMOL和MolGPT参数对比表 |
| `train_moses_compare_diffumol.sh` | 🚀 对齐参数的训练脚本 |
| `verify_dataset.py` | ✅ 数据集验证工具 |
| `environment.yml` | 🔧 Conda环境配置文件 |
| `requirements.txt` | 📦 Python依赖列表 |

## 🚀 快速开始（3步）

### 1. 环境配置
```bash
conda env create -f environment.yml
conda activate molgpt
```

### 2. 数据准备
```bash
mkdir -p datasets
cp /your/path/moses2.csv datasets/
python verify_dataset.py  # 验证数据集
```

### 3. 开始训练
```bash
./train_moses_compare_diffumol.sh
```

**详细步骤请查看** → [`QUICK_START.md`](QUICK_START.md)

## 📊 参数对齐总结

### 核心参数对比

| 参数类别 | DIFFUMOL | MolGPT | 状态 |
|----------|----------|--------|------|
| **学习率** | 0.0001 | 0.0001 | ✅ 完全一致 |
| **批次大小** | 128 (microbatch) | 128 | ✅ 完全一致 |
| **隐藏维度** | 128 | 128 (n_embd) | ✅ 完全一致 |
| **Dropout** | 0.1 | 0.1 | ✅ 完全一致 |
| **训练步数** | 30000 | ~30000 (3 epochs) | ⚠️ 近似 |

### 完整参数映射

详见 [`config_comparison.json`](config_comparison.json)

## 📖 详细文档

- **🏃 快速开始**: [`QUICK_START.md`](QUICK_START.md) - 30秒开始训练
- **📚 完整指南**: [`DIFFUMOL_COMPARISON_GUIDE.md`](DIFFUMOL_COMPARISON_GUIDE.md) - 详细的步骤和说明
- **⚙️ 参数配置**: [`config_comparison.json`](config_comparison.json) - 所有参数的映射关系

## 🛠️ 工具脚本

### 数据集验证
```bash
python verify_dataset.py

# 这个脚本会:
# ✅ 检查moses2.csv是否存在和格式正确
# ✅ 统计数据集大小和划分
# ✅ 自动计算推荐的训练参数
# ✅ 生成训练命令
```

### 训练命令

**无条件生成（推荐）:**
```bash
python train/train.py \
    --run_name molgpt_vs_diffumol_unconditional \
    --data_name moses2 \
    --batch_size 128 \
    --max_epochs 3 \
    --num_props 0 \
    --n_embd 128 \
    --n_layer 8 \
    --n_head 8 \
    --learning_rate 1e-4
```

**条件生成（LogP）:**
```bash
python train/train.py \
    --run_name molgpt_vs_diffumol_logp \
    --data_name moses2 \
    --batch_size 128 \
    --max_epochs 3 \
    --props logp \
    --num_props 1 \
    --n_embd 128 \
    --n_layer 8 \
    --n_head 8 \
    --learning_rate 1e-4
```

## 📈 评估指标

使用MOSES benchmark评估生成的分子，关注以下指标：

### 基础指标
- ✅ **Valid**: 有效分子比例
- ✅ **Unique**: 唯一分子比例
- ✅ **Novelty**: 新颖分子比例

### 质量指标
- 📊 **FCD**: Fréchet ChemNet Distance
- 📊 **SNN**: Similarity to Nearest Neighbor
- 📊 **Filters**: 通过过滤器的比例
- 📊 **Internal Diversity**: 内部多样性

## 🔬 实验建议

1. **多次运行**: 使用不同随机种子运行3-5次
2. **记录参数**: 详细记录所有实验配置
3. **可视化**: 对比生成分子的化学空间分布
4. **统计检验**: 报告平均值和标准差

## 📦 数据集

- **MOSES数据集**: 已处理的moses2.csv（包含split, scaffold等信息）
- **下载链接**: https://drive.google.com/drive/folders/1LrtGru7Srj_62WMR4Zcfs7xJ3GZr9N4E

## 🎓 引用

### MolGPT
```bibtex
@article{bagal2021molgpt,
  title={MolGPT: Molecular Generation using a Transformer-Decoder Model},
  author={Bagal, Viraj and Aggarwal, Rishal and Vinod, P. K. and Priyakumar, U. Deva},
  journal={ChemRxiv},
  year={2021},
  doi={10.26434/chemrxiv.14561901.v1}
}
```

### DIFFUMOL
```bibtex
@article{diffumol,
  title={Hitting stride by degrees: Fine grained molecular generation via diffusion},
  author={[作者]},
  journal={[期刊]},
  year={[年份]}
}
```

## 📞 帮助与支持

遇到问题？

1. 查看 [`DIFFUMOL_COMPARISON_GUIDE.md`](DIFFUMOL_COMPARISON_GUIDE.md) 的"常见问题"部分
2. 运行 `python verify_dataset.py` 检查数据集
3. 查看 [GitHub Issues](https://github.com/devalab/molgpt/issues)

## 📄 许可证

见 [LICENSE](LICENSE) 文件

---

**开始你的对比实验吧！** 🚀

建议阅读顺序：
1. `QUICK_START.md` - 快速上手
2. `DIFFUMOL_COMPARISON_GUIDE.md` - 深入了解
3. `config_comparison.json` - 参数细节
