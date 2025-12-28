#!/usr/bin/env python
"""
数据集验证脚本
用于检查moses2.csv是否格式正确，并计算训练参数
"""

import pandas as pd
import sys
import os

def verify_dataset(data_path='datasets/moses2.csv'):
    """验证数据集格式和内容"""

    print("=" * 60)
    print("MolGPT 数据集验证工具")
    print("=" * 60)
    print()

    # 检查文件是否存在
    if not os.path.exists(data_path):
        print(f"❌ 错误: 找不到数据文件: {data_path}")
        print(f"请确保将moses2.csv放在datasets/目录下")
        return False

    print(f"✅ 找到数据文件: {data_path}")

    try:
        # 读取数据
        data = pd.read_csv(data_path)
        print(f"✅ 成功读取CSV文件")
        print()

        # 检查列名
        data.columns = data.columns.str.lower()
        required_cols = ['smiles', 'split', 'scaffold_smiles']

        print("检查必需的列:")
        for col in required_cols:
            if col in data.columns:
                print(f"  ✅ {col}")
            else:
                print(f"  ❌ {col} (缺失)")
                return False
        print()

        # 检查可选属性列
        optional_props = ['logp', 'sas', 'qed']
        print("检查可选属性列:")
        available_props = []
        for prop in optional_props:
            if prop in data.columns:
                print(f"  ✅ {prop}")
                available_props.append(prop)
            else:
                print(f"  ⚠️  {prop} (未找到)")
        print()

        # 统计信息
        print("数据集统计:")
        print(f"  总样本数: {len(data):,}")
        print()

        # 按split统计
        if 'split' in data.columns:
            print("数据划分:")
            split_counts = data['split'].value_counts()
            for split_name, count in split_counts.items():
                print(f"  {split_name}: {count:,} ({count/len(data)*100:.1f}%)")

            # 计算训练参数
            if 'train' in split_counts:
                train_size = split_counts['train']
                print()
                print("=" * 60)
                print("训练参数计算（基于DIFFUMOL: 30000 steps）")
                print("=" * 60)

                batch_sizes = [32, 64, 128, 256]
                print()
                print(f"训练集大小: {train_size:,} 样本")
                print()
                print("不同batch_size下需要的epochs:")
                print("-" * 60)
                print(f"{'Batch Size':>12} | {'Steps/Epoch':>12} | {'需要Epochs':>12} | {'实际Steps':>12}")
                print("-" * 60)

                target_steps = 30000
                for bs in batch_sizes:
                    steps_per_epoch = train_size // bs
                    needed_epochs = target_steps / steps_per_epoch
                    rounded_epochs = round(needed_epochs)
                    actual_steps = rounded_epochs * steps_per_epoch

                    print(f"{bs:>12} | {steps_per_epoch:>12,} | {rounded_epochs:>12} | {actual_steps:>12,}")

                print("-" * 60)

                # 推荐配置
                recommended_bs = 128
                recommended_steps_per_epoch = train_size // recommended_bs
                recommended_epochs = round(target_steps / recommended_steps_per_epoch)
                recommended_actual_steps = recommended_epochs * recommended_steps_per_epoch

                print()
                print("📌 推荐配置（与DIFFUMOL对齐）:")
                print(f"   --batch_size {recommended_bs}")
                print(f"   --max_epochs {recommended_epochs}")
                print(f"   总训练步数: {recommended_actual_steps:,} (目标: {target_steps:,}, 误差: {abs(recommended_actual_steps-target_steps):,})")
                print()

        # 检查数据质量
        print()
        print("数据质量检查:")

        # 检查缺失值
        missing = data[required_cols].isnull().sum()
        if missing.sum() > 0:
            print(f"  ⚠️  发现缺失值:")
            for col, count in missing[missing > 0].items():
                print(f"     {col}: {count} 个缺失")
        else:
            print(f"  ✅ 无缺失值")

        # 检查SMILES格式
        print(f"  ✅ 第一个SMILES示例: {data['smiles'].iloc[0]}")
        print(f"  ✅ 第一个scaffold示例: {data['scaffold_smiles'].iloc[0]}")

        print()
        print("=" * 60)
        print("✅ 数据集验证通过！可以开始训练。")
        print("=" * 60)
        print()

        # 生成训练命令
        print("🚀 推荐训练命令:")
        print()
        print("无条件生成:")
        print(f"python train/train.py \\")
        print(f"    --run_name molgpt_vs_diffumol_unconditional \\")
        print(f"    --data_name moses2 \\")
        print(f"    --batch_size {recommended_bs} \\")
        print(f"    --max_epochs {recommended_epochs} \\")
        print(f"    --num_props 0 \\")
        print(f"    --n_embd 128 \\")
        print(f"    --n_layer 8 \\")
        print(f"    --n_head 8 \\")
        print(f"    --learning_rate 1e-4")
        print()

        if available_props:
            print("条件生成 (LogP):")
            print(f"python train/train.py \\")
            print(f"    --run_name molgpt_vs_diffumol_logp \\")
            print(f"    --data_name moses2 \\")
            print(f"    --batch_size {recommended_bs} \\")
            print(f"    --max_epochs {recommended_epochs} \\")
            print(f"    --props logp \\")
            print(f"    --num_props 1 \\")
            print(f"    --n_embd 128 \\")
            print(f"    --n_layer 8 \\")
            print(f"    --n_head 8 \\")
            print(f"    --learning_rate 1e-4")
            print()

        return True

    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    # 允许从命令行指定数据路径
    data_path = sys.argv[1] if len(sys.argv) > 1 else 'datasets/moses2.csv'

    success = verify_dataset(data_path)
    sys.exit(0 if success else 1)
