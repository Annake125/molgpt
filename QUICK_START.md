# 🚀 快速开始：MolGPT vs DIFFUMOL 对比实验

## 30秒版本

```bash
# 1. 创建conda环境
conda env create -f environment.yml
conda activate molgpt

# 2. 准备数据
mkdir -p datasets
cp /your/path/moses2.csv datasets/

# 3. 开始训练
chmod +x train_moses_compare_diffumol.sh
./train_moses_compare_diffumol.sh
```

---

## 📋 详细步骤

### 第一步：环境配置（5分钟）

```bash
# 如果没有conda，先安装Miniconda
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
source ~/.bashrc

# 创建并激活环境
cd /home/user/molgpt
conda env create -f environment.yml
conda activate molgpt

# 验证安装
python -c "import torch; print('PyTorch OK')"
python -c "import rdkit; print('RDKit OK')"
```

### 第二步：数据准备（2分钟）

```bash
# 创建数据目录
mkdir -p datasets

# 复制moses2.csv到datasets目录
cp /path/to/your/moses2.csv datasets/

# 检查数据文件
head datasets/moses2.csv
wc -l datasets/moses2.csv
```

**moses2.csv必需的列:**
- `smiles`
- `split` (train/test)
- `scaffold_smiles`

### 第三步：配置WandB（可选，2分钟）

```bash
# 登录wandb（用于训练监控）
wandb login
# 输入你的API key

# 或者使用离线模式
export WANDB_MODE=offline
```

### 第四步：开始训练（1分钟启动）

```bash
# 给脚本添加执行权限
chmod +x train_moses_compare_diffumol.sh

# 开始训练
./train_moses_compare_diffumol.sh

# 或者直接运行Python命令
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

---

## ⚙️ 核心参数（与DIFFUMOL对齐）

| 参数 | 值 | 说明 |
|------|-----|------|
| `learning_rate` | `1e-4` | ✅ 与DIFFUMOL的lr对齐 |
| `batch_size` | `128` | ✅ 与DIFFUMOL的microbatch对齐 |
| `n_embd` | `128` | ✅ 与DIFFUMOL的hidden_dim对齐 |
| `max_epochs` | `3` | ≈30000步 (与DIFFUMOL对齐) |
| `dropout` | `0.1` | ✅ 与DIFFUMOL对齐 |

---

## 🎯 训练监控

训练过程中你会看到：

```
epoch 1 iter 0: train loss 4.23456. lr 1.0000e-04
epoch 1 iter 100: train loss 3.45678. lr 1.0000e-04
...
test loss: 2.34567
Saving at epoch 1
```

**关键指标:**
- `train loss`: 训练损失（应逐渐下降）
- `test loss`: 测试损失（应逐渐下降）
- `lr`: 学习率（根据warmup策略变化）

---

## 📊 训练完成后

### 检查模型权重
```bash
ls -lh ../cond_gpt/weights/
# 应该看到: molgpt_vs_diffumol_unconditional.pt
```

### 生成分子（测试）
```bash
# 编辑generate_moses_prop_scaf.sh
# 修改权重路径后运行
./generate_moses_prop_scaf.sh
```

### 评估模型
```bash
cd evaluate
python moses_test.py --model_path ../path/to/generated.csv
```

---

## ⚡ 性能优化

### 显存不足？
```bash
# 减小batch_size，增加epochs
--batch_size 64 --max_epochs 6
# 或
--batch_size 32 --max_epochs 12
```

### 加速训练？
```bash
# 使用多GPU（如果有）
# 代码已支持DataParallel

# 使用混合精度（已启用）
# GradScaler已在trainer.py中配置
```

### 保存检查点？
训练会自动保存最佳模型到:
```
../cond_gpt/weights/{run_name}.pt
```

---

## 🐛 常见错误速查

### 错误1: `FileNotFoundError: datasets/moses2.csv`
**解决:** 确保moses2.csv在datasets/目录下

### 错误2: `CUDA out of memory`
**解决:** 减小batch_size
```bash
--batch_size 64  # 或 32
```

### 错误3: `ModuleNotFoundError: No module named 'rdkit'`
**解决:**
```bash
conda install -c conda-forge rdkit
```

### 错误4: `wandb login required`
**解决:**
```bash
wandb login
# 或使用离线模式
export WANDB_MODE=offline
```

---

## 📁 目录结构

```
molgpt/
├── train/
│   ├── train.py              # 训练主脚本
│   ├── model.py              # GPT模型定义
│   ├── trainer.py            # 训练循环
│   └── dataset.py            # 数据加载
├── datasets/
│   └── moses2.csv           # 数据集（你需要添加）
├── environment.yml          # Conda环境配置
├── requirements.txt         # Pip依赖
├── train_moses_compare_diffumol.sh  # 训练脚本
├── config_comparison.json   # 参数对比
├── QUICK_START.md          # 本文件
└── DIFFUMOL_COMPARISON_GUIDE.md  # 详细指南
```

---

## 🎓 下一步

1. ✅ **训练完成后**: 阅读 `DIFFUMOL_COMPARISON_GUIDE.md` 的评估部分
2. ✅ **参数调优**: 查看 `config_comparison.json` 了解所有参数映射
3. ✅ **条件生成**: 尝试使用 `--props logp --num_props 1` 训练条件模型

---

## 📞 获取帮助

- **详细文档**: 查看 `DIFFUMOL_COMPARISON_GUIDE.md`
- **参数对比**: 查看 `config_comparison.json`
- **原始README**: 查看 `README.md`

---

**预计总时间:**
- 环境配置: 5-10分钟
- 数据准备: 2-5分钟
- 训练（3 epochs）: 根据硬件，约1-4小时

**开始实验吧！🚀**
