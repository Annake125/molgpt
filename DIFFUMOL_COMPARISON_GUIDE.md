# MolGPT vs DIFFUMOL 对比实验完整指南

本指南提供从零开始配置环境、训练MolGPT模型，并与DIFFUMOL进行公平对比实验的完整步骤。

## 📋 目录
1. [实验背景](#实验背景)
2. [参数对齐分析](#参数对齐分析)
3. [环境配置](#环境配置)
4. [数据准备](#数据准备)
5. [模型训练](#模型训练)
6. [评估与对比](#评估与对比)
7. [常见问题](#常见问题)

---

## 🎯 实验背景

### DIFFUMOL模型
- 论文: "Hitting stride by degrees: Fine grained molecular generation via diffusion"
- 模型类型: Diffusion模型
- 数据集: MOSES (moses2.csv)

### MolGPT模型
- 模型类型: Transformer-based GPT
- 任务: 分子生成（下一个token预测）

---

## 📊 参数对齐分析

### DIFFUMOL关键参数
```json
{
  "lr": 0.0001,
  "batch_size": 2048,
  "microbatch": 128,
  "learning_steps": 30000,
  "hidden_dim": 128,
  "hidden_t_dim": 128,
  "dropout": 0.1,
  "seq_len": 128,
  "diffusion_steps": 2000,
  "noise_schedule": "sqrt"
}
```

### MolGPT对应参数设置

| DIFFUMOL参数 | 值 | MolGPT参数 | 值 | 说明 |
|-------------|-----|-----------|-----|------|
| lr | 0.0001 | learning_rate | 0.0001 (1e-4) | ✅ 学习率完全一致 |
| batch_size | 2048 | - | - | 有效批次大小 |
| microbatch | 128 | batch_size | 128 | ✅ 实际训练批次大小一致 |
| learning_steps | 30000 | max_epochs | 3 | ⚠️ 需计算（见下方） |
| hidden_dim | 128 | n_embd | 128 | ✅ 隐藏层维度一致 |
| dropout | 0.1 | embd_pdrop/resid_pdrop/attn_pdrop | 0.1 | ✅ Dropout比率一致 |
| seq_len | 128 | block_size | 自动计算 | ✅ 序列长度 |
| - | - | n_layer | 8 | MolGPT Transformer层数 |
| - | - | n_head | 8 | MolGPT注意力头数 |

### 训练步数计算

DIFFUMOL使用30000个训练步数。对于MolGPT：

```
假设moses2.csv训练集约有 1,500,000 个样本
每个epoch的步数 = 1,500,000 / 128 (batch_size) ≈ 11,719 steps
所需epoch数 = 30,000 / 11,719 ≈ 2.56

因此设置 max_epochs = 3 来接近30000步
```

**注意**: 实际训练时，MolGPT会在每个epoch后报告准确的步数，可以根据实际情况调整。

---

## 🔧 环境配置

### 方法1: 使用Conda（推荐）

#### 步骤1: 安装Anaconda/Miniconda
如果还没有安装conda:
```bash
# 下载Miniconda
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh

# 安装
bash Miniconda3-latest-Linux-x86_64.sh

# 重启终端或运行
source ~/.bashrc
```

#### 步骤2: 创建虚拟环境
```bash
# 使用提供的environment.yml文件
cd /home/user/molgpt
conda env create -f environment.yml

# 激活环境
conda activate molgpt
```

#### 步骤3: 验证安装
```bash
python -c "import torch; print('PyTorch版本:', torch.__version__)"
python -c "import rdkit; print('RDKit安装成功')"
python -c "import pandas; print('Pandas安装成功')"
```

### 方法2: 使用pip（备选）

```bash
# 创建Python虚拟环境
python3 -m venv molgpt_env
source molgpt_env/bin/activate

# 安装依赖
cd /home/user/molgpt
pip install -r requirements.txt

# 如果RDKit安装失败，尝试：
conda install -c conda-forge rdkit
```

---

## 📁 数据准备

### 步骤1: 创建数据集目录
```bash
cd /home/user/molgpt
mkdir -p datasets
```

### 步骤2: 准备moses2.csv数据集

**确保你的moses2.csv文件包含以下列:**
- `smiles`: SMILES分子表示
- `split`: 数据集划分 (train/test/val)
- `scaffold_smiles`: 分子骨架
- 可选属性列: `logp`, `sas`, `qed` 等

将`moses2.csv`文件放置到`datasets/`目录:
```bash
# 假设你已经有moses2.csv文件
cp /path/to/your/moses2.csv datasets/

# 验证文件
head -5 datasets/moses2.csv
```

**数据集格式示例:**
```csv
smiles,split,scaffold_smiles,logp,sas,qed
CC(C)Cc1ccc(cc1)C(C)C(O)=O,train,c1ccc(cc1),2.34,2.1,0.78
...
```

### 步骤3: 下载预训练权重（可选）
如果需要从预训练权重开始:
```bash
# 创建权重目录
mkdir -p ../cond_gpt/weights

# 从Kaggle或Google Drive下载权重（根据README）
# 链接: https://www.kaggle.com/virajbagal/ligflow-final-weights
```

---

## 🚀 模型训练

### 快速开始训练

#### 使用提供的脚本（推荐）
```bash
# 确保脚本有执行权限
chmod +x train_moses_compare_diffumol.sh

# 开始训练
./train_moses_compare_diffumol.sh
```

#### 手动运行训练命令
```bash
# 无条件生成训练（与DIFFUMOL基础模型对比）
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

### 参数说明

| 参数 | 值 | 说明 |
|------|-----|------|
| `--run_name` | molgpt_vs_diffumol_unconditional | 实验名称（wandb记录） |
| `--data_name` | moses2 | 数据集名称 |
| `--batch_size` | 128 | 批次大小（与DIFFUMOL microbatch对齐） |
| `--max_epochs` | 3 | 训练轮数（≈30000步） |
| `--num_props` | 0 | 属性数量（0表示无条件生成） |
| `--n_embd` | 128 | 嵌入维度（与DIFFUMOL hidden_dim对齐） |
| `--n_layer` | 8 | Transformer层数 |
| `--n_head` | 8 | 注意力头数 |
| `--learning_rate` | 1e-4 | 学习率（与DIFFUMOL对齐） |

### 条件生成训练（可选）

如果需要进行属性条件生成的对比:
```bash
# LogP条件生成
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

# LogP + SAS多属性条件生成
python train/train.py \
    --run_name molgpt_vs_diffumol_logp_sas \
    --data_name moses2 \
    --batch_size 128 \
    --max_epochs 3 \
    --props logp sas \
    --num_props 2 \
    --n_embd 128 \
    --n_layer 8 \
    --n_head 8 \
    --learning_rate 1e-4
```

### 训练监控

训练过程会自动记录到WandB（Weights & Biases）:

1. **首次使用需要登录WandB:**
```bash
wandb login
# 输入你的API key
```

2. **训练过程中监控指标:**
   - Training Loss
   - Validation Loss
   - Learning Rate
   - 每个epoch的进度

3. **如果不想使用WandB，可以修改代码:**
   - 注释掉 `train/train.py` 中的 `wandb.init()` 和 `wandb.log()`

---

## 📈 评估与对比

### 生成分子

训练完成后，使用以下脚本生成分子:

```bash
# 编辑 generate_moses_prop_scaf.sh 中的参数
# 修改权重路径为: ../cond_gpt/weights/molgpt_vs_diffumol_unconditional.pt

./generate_moses_prop_scaf.sh
```

### 评估指标

使用MOSES benchmark评估生成的分子:

```bash
cd evaluate

# 运行MOSES评估
python moses_test.py --model_path ../path/to/generated_molecules.csv
```

### 关键对比指标

与DIFFUMOL进行对比时，重点关注以下指标:

1. **基础指标:**
   - Valid（有效分子比例）
   - Unique（唯一分子比例）
   - Novelty（新颖分子比例）

2. **分子质量:**
   - Internal Diversity（内部多样性）
   - Filters（通过过滤器的比例）
   - Scaffolds（骨架多样性）

3. **分布相似度:**
   - FCD (Fréchet ChemNet Distance)
   - SNN (Similarity to Nearest Neighbor)
   - Fragment Similarity

4. **属性匹配（条件生成）:**
   - LogP分布
   - SAS分布
   - QED分布

---

## ❓ 常见问题

### Q1: 显存不足怎么办？

**解决方案:**
```bash
# 减小batch_size（例如从128降到64或32）
python train/train.py \
    --batch_size 64 \
    --max_epochs 6 \  # 相应增加epoch数以保持总步数
    # ... 其他参数
```

### Q2: 如何调整训练步数更精确匹配30000步？

**解决方案:**
1. 先运行1个epoch查看实际steps数
2. 计算: `needed_epochs = 30000 / steps_per_epoch`
3. 修改`max_epochs`参数

或者修改代码，直接按steps而不是epochs训练。

### Q3: wandb登录失败怎么办？

**解决方案:**
```bash
# 使用离线模式
export WANDB_MODE=offline

# 或者修改代码移除wandb
# 在train/train.py中注释掉wandb相关代码
```

### Q4: RDKit安装失败

**解决方案:**
```bash
# 使用conda安装（最可靠）
conda install -c conda-forge rdkit

# 或者使用特定版本
pip install rdkit-pypi
```

### Q5: 数据集路径问题

**确保:**
- `moses2.csv` 在 `datasets/` 目录下
- 运行训练脚本时在项目根目录 (`/home/user/molgpt`)

### Q6: 训练中断后如何继续？

MolGPT目前不支持从checkpoint恢复训练。建议:
1. 使用screen或tmux保持会话
2. 监控训练进度，确保稳定运行

### Q7: 如何验证参数设置是否正确？

运行前检查:
```bash
# 打印模型参数数量
python -c "
from train.model import GPT, GPTConfig
config = GPTConfig(vocab_size=100, block_size=128, n_embd=128, n_layer=8, n_head=8)
model = GPT(config)
print(f'Total parameters: {sum(p.numel() for p in model.parameters()):,}')
"
```

---

## 📝 对比实验检查清单

在运行对比实验前，确保:

- [ ] ✅ 学习率设置为 `1e-4`
- [ ] ✅ Batch size 设置为 `128`
- [ ] ✅ Embedding dimension (`n_embd`) 设置为 `128`
- [ ] ✅ Dropout 保持默认 `0.1`
- [ ] ✅ 训练步数接近 `30000` (约3个epochs)
- [ ] ✅ 使用相同的 `moses2.csv` 数据集
- [ ] ✅ 评估使用相同的指标 (MOSES benchmark)

---

## 🎓 参考资料

### MolGPT
- 论文: [MolGPT: Molecular Generation using a Transformer-Decoder Model](https://doi.org/10.26434/chemrxiv.14561901.v1)
- GitHub: https://github.com/devalab/molgpt

### DIFFUMOL
- 论文: "Hitting stride by degrees: Fine grained molecular generation via diffusion"

### 数据集
- MOSES: https://github.com/molecularsets/moses
- GuacaMol: https://github.com/BenevolentAI/guacamol

---

## 💡 实验建议

1. **记录所有实验参数**: 使用wandb或手动记录每次实验的配置
2. **多次运行**: 使用不同随机种子运行3-5次，报告平均值和标准差
3. **消融实验**: 逐个改变参数，观察对性能的影响
4. **可视化**: 对比生成分子的化学空间分布
5. **计算资源**: 单次训练在单GPU上约需要X小时（取决于硬件）

---

## 📧 问题反馈

如遇到问题:
1. 检查本指南的"常见问题"部分
2. 查看MolGPT GitHub Issues
3. 验证环境配置是否正确

---

**祝实验顺利！🚀**
