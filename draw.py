import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import os
import sys

def setup_chinese_font():
    """
    设置中文字体，兼容不同操作系统
    返回：是否成功设置中文字体
    """
    # 尝试多种方法设置中文字体
    font_set = False
    
    # 方法1：使用系统默认字体（最兼容）
    try:
        plt.rcParams['font.sans-serif'] = [
            'DejaVu Sans',  # Linux常用
            'Arial Unicode MS',  # Mac常用  
            'Microsoft YaHei',  # Windows中文
            'SimHei',  # Windows黑体
        ]
        plt.rcParams['axes.unicode_minus'] = False
        font_set = True
    except:
        pass
    
    # 方法2：检测操作系统并使用合适字体
    if not font_set:
        try:
            if sys.platform.startswith('win'):
                # Windows系统
                font_dirs = [
                    r'C:\Windows\Fonts',
                    r'C:\Windows\Fonts'
                ]
                font_names = ['msyh.ttc', 'simhei.ttf', 'simsun.ttc']
            elif sys.platform.startswith('darwin'):
                # Mac系统
                font_dirs = [
                    '/System/Library/Fonts',
                    '/Library/Fonts',
                    '~/Library/Fonts'
                ]
                font_names = ['PingFang.ttc', 'Hiragino Sans GB.ttc', 'STHeiti Medium.ttc']
            else:
                # Linux系统
                font_dirs = [
                    '/usr/share/fonts',
                    '/usr/local/share/fonts',
                    '~/.fonts'
                ]
                font_names = ['wqy-microhei.ttc', 'DroidSansFallback.ttf']
            
            # 尝试添加找到的第一个字体
            import matplotlib.font_manager as fm
            for font_dir in font_dirs:
                for font_name in font_names:
                    font_path = os.path.join(font_dir, font_name)
                    if os.path.exists(font_path):
                        fm.fontManager.addfont(font_path)
                        font_name = fm.FontProperties(fname=font_path).get_name()
                        plt.rcParams['font.sans-serif'] = [font_name]
                        plt.rcParams['axes.unicode_minus'] = False
                        font_set = True
                        print(f"✓ 使用字体: {font_name}")
                        break
                if font_set:
                    break
        except Exception as e:
            print(f"字体设置失败: {e}")
    
    return font_set

def visualize_data():
    """
    主可视化函数
    """
    # 1. 检查数据文件是否存在
    current_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(current_dir, 'history.csv')
    
    if not os.path.exists(csv_path):
        print("找不到数据文件: history.csv")
        print("请先运行爬虫生成数据文件:")
        print("  scrapy crawl history -o history.csv")
        if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
            csv_path = sys.argv[1]
        elif sys.stdin is not None and sys.stdin.isatty():
            manual_path = input("请输入CSV文件路径（直接回车跳过）: ").strip()
            if manual_path and os.path.exists(manual_path):
                csv_path = manual_path
            else:
                return
        else:
            print("用法: python draw.py [history.csv 路径]")
            return
    
    try:
        # 2. 读取数据
        df = pd.read_csv(csv_path, encoding='utf-8')
        print(f"✅ 成功读取数据，共 {len(df)} 条记录")
        
        # 3. 检查必要列
        required_columns = ['title', 'score']
        missing_cols = [col for col in required_columns if col not in df.columns]
        if missing_cols:
            print(f" 数据缺少必要列: {missing_cols}")
            print(f"可用列: {list(df.columns)}")
            return
        
        # 4. 数据预处理
        # 确保评分为数值类型
        df['score'] = pd.to_numeric(df['score'], errors='coerce')
        # 删除评分缺失的行
        df = df.dropna(subset=['score'])
        
        if len(df) == 0:
            print(" 没有有效的评分数据")
            return
        
        # 取评分最高的N部电影（不超过实际数量）
        top_n = min(20, len(df))
        df_top = df.nlargest(top_n, 'score').sort_values('score', ascending=True)
        
        print(f"展示评分最高的 {top_n} 部电影")
        print(f"评分范围: {df_top['score'].min():.1f} - {df_top['score'].max():.1f}")
        
        # 5. 设置中文字体
        font_success = setup_chinese_font()
        if not font_success:
            print("中文字体设置失败，标题可能显示为方框")
            print("建议方案：")
            print("  1. 安装中文字体（如思源黑体）")
            print("  2. 或修改代码使用英文标题")
        
        # 6. 创建可视化图表
        plt.figure(figsize=(10, max(6, top_n * 0.3)))  # 根据数量调整高度
        
        # 使用渐变色
        colors = plt.cm.YlOrRd(df_top['score'] / df_top['score'].max())
        
        bars = plt.barh(df_top['title'], df_top['score'], color=colors, edgecolor='black')
        
        # 添加数值标签
        for i, (score, title) in enumerate(zip(df_top['score'], df_top['title'])):
            plt.text(score + 0.05, i, f'{score:.1f}', 
                    va='center', fontweight='bold')
        
        # 美化图表
        plt.xlabel('豆瓣评分', fontsize=12)
        plt.title(f'豆瓣历史片 Top{top_n} 评分', fontsize=14, pad=20)
        plt.xlim(0, 10.5)  # 豆瓣评分范围0-10
        
        # 添加网格
        plt.grid(axis='x', alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        
        # 7. 保存和显示
        output_path = os.path.join(current_dir, 'douban_visualization.png')
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"✅ 图表已保存: {output_path}")
        
        # 显示数据统计
        print("\n数据统计:")
        print(f"  平均评分: {df['score'].mean():.2f}")
        print(f"  最高评分: {df['score'].max():.2f}")
        print(f"  最低评分: {df['score'].min():.2f}")
        print(f"  评分中位数: {df['score'].median():.2f}")
        
        plt.show()
        
    except Exception as e:
        print(f" 可视化过程中出错: {str(e)}")
        print(f"错误类型: {type(e).__name__}")
        
        # 显示详细错误信息（调试用）
        import traceback
        traceback.print_exc()

# 简化版本（如果要求简洁）
def simple_visualize():
    try:
        # 检查文件
        if not os.path.exists('history.csv'):
            print("请先运行: scrapy crawl history -o history.csv")
            return

        # 读取数据
        df = pd.read_csv('history.csv')

        # 使用兼容性最好的设置
        plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial']
        plt.rcParams['axes.unicode_minus'] = False

        # 英文标题避免字体问题
        df['score'] = pd.to_numeric(df['score'], errors='coerce')
        df_top = df.nlargest(10, 'score').sort_values('score')

        plt.figure(figsize=(8, 5))
        plt.barh(df_top['title'], df_top['score'])
        plt.xlabel('Score')
        plt.title('Douban Top Movies')
        plt.tight_layout()

        plt.savefig('simple_chart.png', dpi=150)
        print("简单图表已生成: simple_chart.png")
        plt.show()

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # 使用完整版本
    visualize_data()
    
  