#!/bin/bash

# MolGPT训练脚本 - 与DIFFUMOL参数对齐
#
# DIFFUMOL关键参数：
# - lr: 0.0001
# - batch_size: 2048 (effective), microbatch: 128
# - learning_steps: 30000
# - hidden_dim: 128
# - dropout: 0.1
# - seq_len: 128
#
# MolGPT对应参数设置：
# - learning_rate: 0.0001 (与DIFFUMOL一致)
# - batch_size: 128 (与DIFFUMOL的microbatch一致，可根据显存调整)
# - n_embd: 128 (与DIFFUMOL的hidden_dim一致)
# - n_layer: 8 (保持MolGPT默认，Transformer层数)
# - n_head: 8 (保持MolGPT默认，注意力头数)
# - max_epochs: 根据learning_steps计算得出
#
# 计算max_epochs:
# DIFFUMOL: 30000 steps
# 假设moses2.csv训练集约有1.5M样本
# steps_per_epoch = 1,500,000 / batch_size = 1,500,000 / 128 ≈ 11,719
# max_epochs = 30000 / 11719 ≈ 2.56 ≈ 3
#
# 为了更精确匹配30000步，我们设置为3个epoch

echo "开始训练MolGPT模型（参数与DIFFUMOL对齐）"
echo "训练参数："
echo "  - learning_rate: 1e-4"
echo "  - batch_size: 128"
echo "  - n_embd: 128"
echo "  - n_layer: 8"
echo "  - n_head: 8"
echo "  - max_epochs: 3"
echo "  - dropout: 0.1"
echo ""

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

echo ""
echo "训练完成！模型权重保存在 ../cond_gpt/weights/molgpt_vs_diffumol_unconditional.pt"
echo ""
echo "可选：如需进行属性条件生成训练，可运行以下命令："
echo "python train/train.py --run_name molgpt_vs_diffumol_logp --data_name moses2 --batch_size 128 --max_epochs 3 --props logp --num_props 1 --n_embd 128 --n_layer 8 --n_head 8 --learning_rate 1e-4"
