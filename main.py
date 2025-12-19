import numpy as np
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import math
import platform

# 配置 matplotlib 支持中文显示
def setup_chinese_font():
    """配置 matplotlib 使用支持中文的字体"""
    system = platform.system()
    
    # 根据操作系统选择合适的中文字体
    if system == 'Darwin':  # macOS
        font_candidates = ['PingFang SC', 'STHeiti', 'Arial Unicode MS']
    elif system == 'Windows':
        font_candidates = ['Microsoft YaHei', 'SimHei', 'KaiTi']
    else:  # Linux
        font_candidates = ['WenQuanYi Micro Hei', 'Noto Sans CJK SC', 'Droid Sans Fallback']
    
    # 查找可用的字体
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    for font in font_candidates:
        if font in available_fonts:
            plt.rcParams['font.sans-serif'] = [font] + plt.rcParams['font.sans-serif']
            break
    else:
        # 如果没有找到，使用默认配置
        plt.rcParams['font.sans-serif'] = ['DejaVu Sans'] + plt.rcParams['font.sans-serif']
    
    plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 初始化字体配置
setup_chinese_font()

def calculate_k(h):
    """计算时间因子 k(h)"""
    return 1 + 0.3 * math.sin((math.pi / 6) * h - (2/3) * math.pi)

def calculate_price(t, h):
    """
    计算总费用 f(t)
    t: 分钟 (trip time)
    h: 出发时间 (hour 0-24)
    """
    p0 = 20
    k_h = calculate_k(h)
    
    if t <= 30:
        return p0 * k_h
    else:
        # 使用向下取整函数 floor((t-30)/15) 模拟完整 15 分钟块
        extra_blocks = math.floor((t - 30) / 15)
        total_cost = (p0 + 10 * extra_blocks) * k_h
        return total_cost

def get_time_period_name(h):
    """根据小时获取时间段名称"""
    if 7 <= h < 9 or 17 <= h < 19:
        return "高峰时段"
    elif 22 <= h or h < 6:
        return "闲时时段"
    else:
        return "普通时段"

def interactive_calculator():
    """交互式计算器"""
    print("\n" + "="*50)
    print("🚗 Green Ride 智能定价计算器")
    print("="*50)
    
    while True:
        try:
            print("\n请选择功能：")
            print("1. 计算行程费用")
            print("2. 对比不同时间段价格（含图表）")
            print("3. 查看单个时段价格曲线图")
            print("4. 多时段价格曲线对比图")
            print("5. 退出")
            
            choice = input("\n请输入选项 (1-5): ").strip()
            
            if choice == '1':
                # 计算单次行程费用
                print("\n--- 计算行程费用 ---")
                t = float(input("请输入行程时长（分钟）: "))
                h = float(input("请输入出发时间（0-24小时，如 7.5 表示 7:30）: "))
                
                if not (0 <= h <= 24):
                    print("❌ 错误：出发时间必须在 0-24 之间！")
                    continue
                
                if t < 0:
                    print("❌ 错误：行程时长不能为负数！")
                    continue
                
                price = calculate_price(t, h)
                k_value = calculate_k(h)
                period = get_time_period_name(h)
                
                print(f"\n📊 计算结果：")
                print(f"   行程时长: {t:.1f} 分钟")
                print(f"   出发时间: {h:.1f} 点 ({period})")
                print(f"   时间因子 k(h): {k_value:.3f}")
                print(f"   💰 总费用: {price:.2f} 元")
                
                # 显示费用构成
                if t <= 30:
                    print(f"   (基础费用: 20元 × {k_value:.3f} = {price:.2f}元)")
                else:
                    extra_blocks = math.floor((t - 30) / 15)
                    base_with_extra = 20 + 10 * extra_blocks
                    print(f"   (基础费用: 20元 + 超时费用: {extra_blocks}×10元 = {base_with_extra}元)")
                    print(f"   (总费用: {base_with_extra}元 × {k_value:.3f} = {price:.2f}元)")
                
            elif choice == '2':
                # 对比不同时间段
                print("\n--- 对比不同时间段价格 ---")
                t = float(input("请输入行程时长（分钟）: "))
                
                if t < 0:
                    print("❌ 错误：行程时长不能为负数！")
                    continue
                
                print("\n选择对比模式：")
                print("1. 使用预设时段（早高峰、普通、闲时）")
                print("2. 自定义多个时段")
                compare_mode = input("请选择 (1-2，直接回车默认1): ").strip()
                
                if compare_mode == '2':
                    # 自定义时段
                    print("\n请输入要对比的时段（用逗号分隔，例如：7,13,18,22）")
                    hours_input = input("时段（小时，0-24）: ").strip()
                    try:
                        test_hours = [float(h.strip()) for h in hours_input.split(',')]
                        # 验证输入
                        if not all(0 <= h <= 24 for h in test_hours):
                            print("❌ 错误：时段必须在 0-24 之间！")
                            continue
                        if len(test_hours) < 2:
                            print("❌ 错误：至少需要2个时段进行对比！")
                            continue
                    except ValueError:
                        print("❌ 错误：请输入有效的数字，用逗号分隔！")
                        continue
                else:
                    # 预设时段
                    test_hours = [7, 13, 22]
                
                # 计算价格
                labels = []
                costs = []
                k_values = []
                colors = []
                periods = []
                
                for h in test_hours:
                    period = get_time_period_name(h)
                    periods.append(period)
                    h_str = f"{int(h)}:{int((h % 1) * 60):02d}" if h % 1 != 0 else f"{int(h)}:00"
                    labels.append(f"{h_str}\n({period})")
                    costs.append(calculate_price(t, h))
                    k_values.append(calculate_k(h))
                    
                    # 根据时段选择颜色
                    if period == "高峰时段":
                        colors.append('#FF6B6B')  # 红色
                    elif period == "闲时时段":
                        colors.append('#4ECDC4')  # 青色
                    else:
                        colors.append('#FFD93D')  # 黄色
                
                # 打印文本对比
                print(f"\n📊 {t:.1f} 分钟行程在不同时间段的价格对比：")
                print("-" * 60)
                for i, (h, label, cost, k_val, period) in enumerate(zip(test_hours, labels, costs, k_values, periods)):
                    h_str = f"{int(h)}:{int((h % 1) * 60):02d}" if h % 1 != 0 else f"{int(h)}:00"
                    print(f"{i+1}. {h_str} ({period})")
                    print(f"   时间因子: {k_val:.3f}")
                    print(f"   总费用: {cost:.2f} 元")
                    print()
                
                max_cost = max(costs)
                min_cost = min(costs)
                max_idx = costs.index(max_cost)
                min_idx = costs.index(min_cost)
                print(f"💡 价格差异分析：")
                print(f"   最高: {test_hours[max_idx]:.1f}点 - {max_cost:.2f} 元")
                print(f"   最低: {test_hours[min_idx]:.1f}点 - {min_cost:.2f} 元")
                print(f"   差额: {max_cost - min_cost:.2f} 元 ({(max_cost/min_cost - 1)*100:.1f}%)")
                
                # 生成可视化对比图表
                print("\n正在生成对比图表...")
                
                # 创建子图
                fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
                
                # 子图1: 柱状图对比
                bars = ax1.bar(range(len(labels)), costs, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
                ax1.set_xticks(range(len(labels)))
                ax1.set_xticklabels([f"{int(h)}:00" if h % 1 == 0 else f"{int(h)}:{int((h % 1) * 60):02d}" 
                                     for h in test_hours], fontsize=10)
                ax1.set_ylabel("总费用 (元)", fontsize=12, fontweight='bold')
                ax1.set_title(f"不同时段价格对比\n(行程时长: {t:.1f} 分钟)", fontsize=14, fontweight='bold')
                ax1.grid(True, axis='y', alpha=0.3, linestyle='--')
                
                # 在柱状图上添加数值标签
                for i, (bar, cost, k_val) in enumerate(zip(bars, costs, k_values)):
                    height = bar.get_height()
                    ax1.text(bar.get_x() + bar.get_width()/2., height + max(costs)*0.02,
                            f'{cost:.2f}元\nk={k_val:.2f}',
                            ha='center', va='bottom', fontsize=9, fontweight='bold')
                
                # 子图2: 折线图 - 不同时段的价格曲线对比
                trip_times = np.linspace(0, min(120, t*2), 500)
                for i, h in enumerate(test_hours):
                    period = get_time_period_name(h)
                    costs_curve = [calculate_price(t_curve, h) for t_curve in trip_times]
                    h_str = f"{int(h)}:00" if h % 1 == 0 else f"{int(h)}:{int((h % 1) * 60):02d}"
                    ax2.plot(trip_times, costs_curve, label=f'{h_str} ({period})', 
                            color=colors[i], linewidth=2.5, alpha=0.8)
                    
                    # 标记当前行程时长的点
                    current_cost = calculate_price(t, h)
                    ax2.plot(t, current_cost, 'o', color=colors[i], markersize=10, 
                            markeredgecolor='black', markeredgewidth=1.5)
                    ax2.annotate(f'{current_cost:.1f}元', 
                               xy=(t, current_cost),
                               xytext=(10, 10), textcoords='offset points',
                               fontsize=8, bbox=dict(boxstyle='round,pad=0.3', 
                               facecolor='white', alpha=0.8, edgecolor=colors[i], linewidth=1.5))
                
                ax2.axvline(x=t, color='gray', linestyle='--', alpha=0.5, linewidth=1)
                ax2.set_xlabel("行程时长 (分钟)", fontsize=12, fontweight='bold')
                ax2.set_ylabel("总费用 (元)", fontsize=12, fontweight='bold')
                ax2.set_title("不同时段价格曲线对比", fontsize=14, fontweight='bold')
                ax2.grid(True, linestyle=':', alpha=0.5)
                ax2.legend(loc='upper left', fontsize=10)
                
                plt.tight_layout()
                plt.show()
                
                print("✅ 对比图表已显示！")
                
            elif choice == '3':
                # 查看价格曲线图
                print("\n--- 价格曲线图 ---")
                h = input("请输入出发时间（0-24小时，直接回车使用默认 7:00）: ").strip()
                
                if h == '':
                    h = 7.0
                else:
                    h = float(h)
                
                if not (0 <= h <= 24):
                    print("❌ 错误：出发时间必须在 0-24 之间！")
                    continue
                
                print(f"\n正在生成 {h:.1f} 点的价格曲线图...")
                
                trip_times = np.linspace(0, 120, 1000)
                costs = [calculate_price(t, h) for t in trip_times]
                
                plt.figure(figsize=(12, 6))
                plt.plot(trip_times, costs, label=f'价格曲线 (出发时间: {h:.1f}点)', 
                        color='purple', linewidth=2)
                
                # 标记关键时间点
                key_times = [30, 45, 60, 75, 90]
                for key_time in key_times:
                    if key_time <= max(trip_times):
                        key_cost = calculate_price(key_time, h)
                        plt.plot(key_time, key_cost, 'ro', markersize=8)
                        plt.annotate(f'{key_time}分\n{key_cost:.1f}元', 
                                   xy=(key_time, key_cost),
                                   xytext=(10, 10), textcoords='offset points',
                                   fontsize=9, bbox=dict(boxstyle='round,pad=0.3', 
                                   facecolor='yellow', alpha=0.5))
                
                plt.title(f"价格曲线图 (出发时间: {h:.1f}点, {get_time_period_name(h)})", 
                         fontsize=14, fontweight='bold')
                plt.xlabel("行程时长 (分钟)", fontsize=12)
                plt.ylabel("总费用 (元)", fontsize=12)
                plt.grid(True, linestyle=':', alpha=0.5)
                plt.legend()
                plt.tight_layout()
                plt.show()
                
                print("✅ 图表已显示！")
                
            elif choice == '4':
                # 多时段价格曲线对比图
                print("\n--- 多时段价格曲线对比图 ---")
                print("请输入要对比的时段（用逗号分隔，例如：7,13,18,22）")
                print("提示：可以输入多个时段，系统会生成对比曲线图")
                hours_input = input("时段（小时，0-24，直接回车使用预设时段）: ").strip()
                
                if hours_input == '':
                    test_hours = [7, 13, 18, 22]
                    print("使用预设时段: 7:00, 13:00, 18:00, 22:00")
                else:
                    try:
                        test_hours = [float(h.strip()) for h in hours_input.split(',')]
                        # 验证输入
                        if not all(0 <= h <= 24 for h in test_hours):
                            print("❌ 错误：时段必须在 0-24 之间！")
                            continue
                        if len(test_hours) < 2:
                            print("❌ 错误：至少需要2个时段进行对比！")
                            continue
                        if len(test_hours) > 6:
                            print("⚠️  警告：时段过多可能影响图表可读性，建议不超过6个")
                    except ValueError:
                        print("❌ 错误：请输入有效的数字，用逗号分隔！")
                        continue
                
                # 设置行程时长范围
                max_time_input = input("最大行程时长（分钟，直接回车默认120分钟）: ").strip()
                max_time = float(max_time_input) if max_time_input else 120.0
                
                if max_time <= 0:
                    print("❌ 错误：最大行程时长必须大于0！")
                    continue
                
                print(f"\n正在生成 {len(test_hours)} 个时段的价格曲线对比图...")
                
                trip_times = np.linspace(0, max_time, 1000)
                colors_list = ['#FF6B6B', '#4ECDC4', '#FFD93D', '#95E1D3', '#F38181', '#AA96DA']
                
                plt.figure(figsize=(14, 8))
                
                # 绘制每个时段的价格曲线
                for i, h in enumerate(test_hours):
                    period = get_time_period_name(h)
                    costs = [calculate_price(t, h) for t in trip_times]
                    h_str = f"{int(h)}:00" if h % 1 == 0 else f"{int(h)}:{int((h % 1) * 60):02d}"
                    color = colors_list[i % len(colors_list)]
                    
                    plt.plot(trip_times, costs, label=f'{h_str} ({period})', 
                            color=color, linewidth=2.5, alpha=0.85)
                
                # 标记关键时间点（30分钟、45分钟等）
                key_times = [30, 45, 60, 75, 90, 105, 120]
                key_times = [t for t in key_times if t <= max_time]
                
                for key_time in key_times:
                    plt.axvline(x=key_time, color='gray', linestyle=':', alpha=0.3, linewidth=1)
                
                plt.title("多时段价格曲线对比图", fontsize=16, fontweight='bold', pad=20)
                plt.xlabel("行程时长 (分钟)", fontsize=13, fontweight='bold')
                plt.ylabel("总费用 (元)", fontsize=13, fontweight='bold')
                plt.grid(True, linestyle=':', alpha=0.4)
                plt.legend(loc='upper left', fontsize=11, framealpha=0.9)
                
                # 添加说明文字
                info_text = "说明：\n• 实线表示不同时段的价格曲线\n• 虚线表示15分钟计费节点"
                plt.text(0.02, 0.98, info_text, transform=plt.gca().transAxes,
                        fontsize=9, verticalalignment='top',
                        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
                
                plt.tight_layout()
                plt.show()
                
                # 显示关键时间点的价格对比表
                print("\n📊 关键时间点价格对比表：")
                print("-" * 80)
                print(f"{'行程时长':<12}", end='')
                for h in test_hours:
                    h_str = f"{int(h)}:00" if h % 1 == 0 else f"{int(h)}:{int((h % 1) * 60):02d}"
                    print(f"{h_str:>12}", end='')
                print()
                print("-" * 80)
                
                for key_time in key_times:
                    print(f"{int(key_time)}分钟{'':<6}", end='')
                    for h in test_hours:
                        cost = calculate_price(key_time, h)
                        print(f"{cost:>10.2f}元", end='')
                    print()
                
                print("✅ 对比图表已显示！")
                
            elif choice == '5':
                print("\n👋 感谢使用，再见！")
                break
            else:
                print("❌ 无效选项，请输入 1-5")
                
        except ValueError:
            print("❌ 错误：请输入有效的数字！")
        except KeyboardInterrupt:
            print("\n\n👋 程序已中断，再见！")
            break
        except Exception as e:
            print(f"❌ 发生错误: {e}")

def show_static_visualizations():
    """显示静态可视化图表"""
    print("\n正在生成静态分析图表...")
    
    # 1. 时间因子可视化 (k(h))
    hours = np.linspace(0, 24, 100)
    k_values = [calculate_k(h) for h in hours]

    plt.figure(figsize=(10, 5))
    plt.plot(hours, k_values, color='green', label='Price Multiplier k(h)', linewidth=2)
    plt.axhline(y=1.0, color='gray', linestyle='--', label='基准线 (k=1.0)')
    plt.title("Time-of-Day Price Factor (k)", fontsize=14, fontweight='bold')
    plt.xlabel("Hour of Day (0-24)", fontsize=12)
    plt.ylabel("Multiplier", fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.show()

    # 2. 不同时间段 1 小时行程对比
    t_fixed = 60  # 1 小时
    test_hours = [7, 13, 22] # 早高峰, 中午, 晚间
    labels = ['Peak (7am)', 'Normal (1pm)', 'Off-Peak (10pm)']
    costs = [calculate_price(t_fixed, h) for h in test_hours]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(labels, costs, color=['red', 'orange', 'blue'], alpha=0.7)
    plt.ylabel("Total Cost (Yuan)", fontsize=12)
    plt.title("Cost Comparison for 1-Hour Trip", fontsize=14, fontweight='bold')
    for i, v in enumerate(costs):
        plt.text(i, v + 0.5, f"{v:.2f} ¥", ha='center', fontsize=11, fontweight='bold')
    plt.grid(True, axis='y', alpha=0.3)
    plt.tight_layout()
    plt.show()

    # 3. 价格跳跃可视化
    trip_times = np.linspace(20, 90, 500)
    h_fixed = 7  # 假设早 7 点出发
    costs_at_7 = [calculate_price(t, h_fixed) for t in trip_times]

    plt.figure(figsize=(10, 5))
    plt.plot(trip_times, costs_at_7, label='Cost at 7 AM', color='purple', linewidth=2)
    plt.title("Price Jumps Every 15 Minutes (at 7 AM)", fontsize=14, fontweight='bold')
    plt.xlabel("Trip Duration (minutes)", fontsize=12)
    plt.ylabel("Total Cost (Yuan)", fontsize=12)
    plt.grid(True, linestyle=':', alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.show()
    
    print("✅ 所有图表已显示！")

# --- 主程序 ---
if __name__ == "__main__":
    print("\n" + "="*50)
    print("🚗 Green Ride 智能定价模型分析系统")
    print("="*50)
    print("\n请选择运行模式：")
    print("1. 交互式计算器（推荐）")
    print("2. 显示静态分析图表")
    
    mode = input("\n请输入选项 (1-2，直接回车默认选择1): ").strip()
    
    if mode == '2':
        show_static_visualizations()
    else:
        interactive_calculator()