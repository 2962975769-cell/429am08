#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
示例数据生成器 - 用于快速填充健康数据，方便测试和演示
"""

import sys
import os
from datetime import datetime, date, timedelta

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from storage import DataStorage
from input import DataImporter
from analysis import CorrelationAnalyzer
from visualization import ChartGenerator
from report import WeeklyReportGenerator


def generate_sample_data(days: int = 30, db_path: str = "health_data.db"):
    """
    生成示例数据
    
    Args:
        days: 生成数据的天数
        db_path: 数据库路径
    """
    print("=" * 60)
    print("          示例数据生成器")
    print("=" * 60)
    
    print(f"\n准备生成 {days} 天的示例数据...")
    
    # 初始化存储
    storage = DataStorage(db_path)
    importer = DataImporter(storage)
    
    # 生成数据
    total_count = importer.generate_sample_data(days=days)
    
    print(f"\n✓ 成功生成 {total_count} 条记录！")
    print(f"  - 睡眠数据: {days} 条")
    print(f"  - 运动数据: 约 {days // 2} 条")
    print(f"  - 心率数据: {days} 条")
    
    # 显示数据范围
    date_range = storage.get_data_date_range()
    if date_range[0] and date_range[1]:
        print(f"\n数据日期范围:")
        print(f"  最早日期: {date_range[0].strftime('%Y-%m-%d')}")
        print(f"  最晚日期: {date_range[1].strftime('%Y-%m-%d')}")
    
    return storage


def generate_demo_report(storage: DataStorage):
    """
    生成演示报告
    
    Args:
        storage: 数据存储实例
    """
    print("\n" + "-" * 60)
    print("生成演示报告...")
    print("-" * 60)
    
    analyzer = CorrelationAnalyzer(storage)
    report_generator = WeeklyReportGenerator(storage, analyzer)
    chart_generator = ChartGenerator()
    
    # 计算上周的日期范围
    today = datetime.now()
    last_sunday = today - timedelta(days=today.weekday() + 1)
    last_monday = last_sunday - timedelta(days=6)
    
    start_date = last_monday
    end_date = last_sunday
    
    print(f"\n报告周期: {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')}")
    
    # 生成报告
    report = report_generator.generate_report(start_date, end_date)
    
    # 保存报告
    report_path = "demo_weekly_report.txt"
    if report_generator.save_report(report, report_path):
        print(f"\n✓ 健康周报已保存到: {report_path}")
    
    # 生成图表
    print("\n生成图表...")
    
    # 获取数据
    sleep_data = storage.get_sleep_data(start_date, end_date)
    activity_data = storage.get_activity_data(start_date, end_date)
    heart_rate_data = storage.get_heart_rate_data(start_date, end_date)
    
    # 生成睡眠趋势图
    if sleep_data:
        sleep_chart = "demo_sleep_trend.png"
        if chart_generator.plot_sleep_trend(sleep_data, sleep_chart):
            print(f"✓ 睡眠趋势图已保存到: {sleep_chart}")
    
    # 生成心率趋势图
    if heart_rate_data:
        hr_chart = "demo_heart_rate_trend.png"
        if chart_generator.plot_heart_rate_trend(heart_rate_data, hr_chart):
            print(f"✓ 心率趋势图已保存到: {hr_chart}")
    
    # 生成运动统计图
    if activity_data:
        activity_chart = "demo_activity_stats.png"
        if chart_generator.plot_activity_stats(activity_data, activity_chart):
            print(f"✓ 运动统计图已保存到: {activity_chart}")
    
    # 生成周汇总图
    weekly_chart = "demo_weekly_summary.png"
    if chart_generator.plot_weekly_summary(
        sleep_data, activity_data, heart_rate_data, weekly_chart
    ):
        print(f"✓ 周汇总图已保存到: {weekly_chart}")
    
    # 生成相关性图表
    print("\n执行相关性分析...")
    
    # 分析睡眠与心率的相关性
    result = analyzer.analyze_sleep_vs_next_day_resting_hr(start_date - timedelta(days=7), end_date)
    
    if result["status"] == "success" and result.get("data_points"):
        corr_chart = "demo_sleep_hr_correlation.png"
        if chart_generator.plot_correlation(
            result["data_points"],
            "睡眠时长(小时)",
            "次日静息心率",
            corr_chart,
            title="睡眠时长与次日静息心率的相关性"
        ):
            print(f"✓ 相关性图表已保存到: {corr_chart}")
            print(f"  相关系数: {result['correlation']:.3f}")
    
    # 显示报告摘要
    print("\n" + "=" * 60)
    print("报告摘要")
    print("=" * 60)
    
    lines = report.split("\n")
    for line in lines[:40]:  # 只显示前40行
        print(line)


def main():
    """主函数"""
    print("\n" + "#" * 60)
    print("#          个人健康数据仪表盘 - 演示模式")
    print("#" * 60)
    
    # 询问用户
    days_input = input(f"\n请输入生成数据的天数 (默认30天): ").strip()
    days = 30
    if days_input:
        try:
            days = int(days_input)
        except ValueError:
            print("无效的数字，使用默认值30天")
    
    # 使用默认数据库
    db_path = "health_data.db"
    
    # 检查数据库是否已存在
    if os.path.exists(db_path):
        print(f"\n警告: 数据库文件 '{db_path}' 已存在。")
        choice = input("是否覆盖现有数据? (y/n): ").strip().lower()
        
        if choice == "y":
            # 删除现有数据库
            os.remove(db_path)
            print("已删除现有数据库。")
        else:
            print("将在现有数据库中追加数据。")
    
    # 生成示例数据
    storage = generate_sample_data(days=days, db_path=db_path)
    
    # 询问是否生成演示报告
    choice = input("\n是否生成演示报告和图表? (y/n): ").strip().lower()
    if choice == "y":
        generate_demo_report(storage)
    
    print("\n" + "=" * 60)
    print("演示数据准备完成！")
    print("=" * 60)
    print("\n您现在可以:")
    print("1. 运行主程序: python health_dashboard.py")
    print("2. 查看生成的报告: demo_weekly_report.txt")
    print("3. 查看生成的图表: *.png 文件")
    print("\n提示: 主程序提供了完整的命令行界面，可以:")
    print("  - 手动输入您的真实健康数据")
    print("  - 从CSV文件导入数据")
    print("  - 进行各种相关性分析")
    print("  - 生成个性化的健康周报")


if __name__ == "__main__":
    main()
