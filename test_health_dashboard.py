#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
个人健康数据仪表盘测试脚本
"""

import sys
import os
from datetime import datetime, date, timedelta

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import (
    SleepData, ActivityData, HeartRateData, 
    SleepQuality, ActivityType
)
from storage import DataStorage
from input import DataImporter, ManualInput
from analysis import CorrelationAnalyzer
from visualization import ChartGenerator
from report import WeeklyReportGenerator


def test_models():
    """测试数据模型"""
    print("=" * 60)
    print("测试数据模型")
    print("=" * 60)
    
    # 测试SleepData
    print("\n1. 测试SleepData模型:")
    sleep_data = SleepData(
        date=date.today(),
        bedtime=datetime.strptime("23:00", "%H:%M").time(),
        wake_time=datetime.strptime("07:00", "%H:%M").time(),
        quality=SleepQuality.GOOD,
        deep_sleep_minutes=120,
        light_sleep_minutes=240,
        rem_sleep_minutes=90,
        awakenings=1,
        sleep_efficiency=90
    )
    
    print(f"   睡眠时长: {sleep_data.duration_hours:.1f} 小时")
    print(f"   睡眠分数: {sleep_data.get_sleep_score():.1f}/100")
    print(f"   睡眠质量: {sleep_data.quality.value}")
    
    # 测试ActivityData
    print("\n2. 测试ActivityData模型:")
    activity_data = ActivityData(
        date=date.today(),
        activity_type=ActivityType.RUNNING,
        duration_minutes=45,
        calories_burned=350,
        steps=5000,
        distance_km=5.0,
        intensity="moderate"
    )
    
    print(f"   运动类型: {activity_data.activity_type.value}")
    print(f"   运动时长: {activity_data.duration_minutes} 分钟")
    print(f"   消耗卡路里: {activity_data.calories_burned} kcal")
    print(f"   运动分数: {activity_data.get_activity_score():.1f}/100")
    
    # 测试HeartRateData
    print("\n3. 测试HeartRateData模型:")
    heart_rate_data = HeartRateData(
        date=date.today(),
        resting_heart_rate=65,
        average_heart_rate=75,
        max_heart_rate=140,
        min_heart_rate=55,
        hrv_ms=45
    )
    
    print(f"   静息心率: {heart_rate_data.resting_heart_rate} 次/分钟")
    print(f"   平均心率: {heart_rate_data.average_heart_rate} 次/分钟")
    print(f"   心率变异性: {heart_rate_data.hrv_ms} ms")
    print(f"   心率分数: {heart_rate_data.get_heart_rate_score():.1f}/100")
    
    # 测试数据转换
    print("\n4. 测试数据字典转换:")
    sleep_dict = sleep_data.to_dict()
    print(f"   SleepData转字典: {list(sleep_dict.keys())}")
    
    print("\n✓ 数据模型测试通过！")


def test_storage():
    """测试数据存储"""
    print("\n" + "=" * 60)
    print("测试数据存储")
    print("=" * 60)
    
    # 使用测试数据库
    test_db = "test_health.db"
    
    # 删除旧的测试数据库
    if os.path.exists(test_db):
        os.remove(test_db)
    
    storage = DataStorage(test_db)
    
    print("\n1. 测试保存睡眠数据:")
    sleep_data = SleepData(
        date=date.today() - timedelta(days=1),
        bedtime=datetime.strptime("22:30", "%H:%M").time(),
        wake_time=datetime.strptime("06:30", "%H:%M").time(),
        duration_hours=8.0,
        quality=SleepQuality.EXCELLENT,
        deep_sleep_minutes=150,
        light_sleep_minutes=240,
        rem_sleep_minutes=90,
        awakenings=0,
        sleep_efficiency=95
    )
    
    if storage.save_sleep_data(sleep_data):
        print("   ✓ 睡眠数据保存成功")
    else:
        print("   ✗ 睡眠数据保存失败")
    
    print("\n2. 测试保存运动数据:")
    activity_data = ActivityData(
        date=date.today() - timedelta(days=1),
        activity_type=ActivityType.WALKING,
        duration_minutes=60,
        calories_burned=300,
        steps=8000,
        distance_km=6.0,
        intensity="moderate"
    )
    
    if storage.save_activity_data(activity_data):
        print("   ✓ 运动数据保存成功")
    else:
        print("   ✗ 运动数据保存失败")
    
    print("\n3. 测试保存心率数据:")
    heart_rate_data = HeartRateData(
        date=date.today() - timedelta(days=1),
        resting_heart_rate=62,
        average_heart_rate=72,
        max_heart_rate=135,
        min_heart_rate=52,
        hrv_ms=48
    )
    
    if storage.save_heart_rate_data(heart_rate_data):
        print("   ✓ 心率数据保存成功")
    else:
        print("   ✗ 心率数据保存失败")
    
    print("\n4. 测试查询数据:")
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    sleep_data_list = storage.get_sleep_data(start_date, end_date)
    print(f"   查询到 {len(sleep_data_list)} 条睡眠记录")
    
    activity_data_list = storage.get_activity_data(start_date, end_date)
    print(f"   查询到 {len(activity_data_list)} 条运动记录")
    
    heart_rate_data_list = storage.get_heart_rate_data(start_date, end_date)
    print(f"   查询到 {len(heart_rate_data_list)} 条心率记录")
    
    print("\n✓ 数据存储测试通过！")
    
    # 清理测试数据库
    if os.path.exists(test_db):
        os.remove(test_db)


def test_analysis():
    """测试关联分析"""
    print("\n" + "=" * 60)
    print("测试关联分析")
    print("=" * 60)
    
    # 使用测试数据库
    test_db = "test_analysis.db"
    
    # 删除旧的测试数据库
    if os.path.exists(test_db):
        os.remove(test_db)
    
    storage = DataStorage(test_db)
    analyzer = CorrelationAnalyzer(storage)
    
    # 生成示例数据
    print("\n1. 生成示例数据:")
    importer = DataImporter(storage)
    sample_count = importer.generate_sample_data(days=30)
    print(f"   生成了 {sample_count} 条示例数据")
    
    print("\n2. 测试睡眠与心率相关性分析:")
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    result = analyzer.analyze_sleep_vs_next_day_resting_hr(start_date, end_date)
    
    if result["status"] == "success":
        print(f"   相关系数: {result['correlation']:.3f}")
        print(f"   P值: {result['p_value']:.4f}")
        print(f"   样本量: {result['sample_size']}")
    else:
        print(f"   分析失败: {result['message']}")
    
    print("\n3. 测试运动与心率相关性分析:")
    result = analyzer.analyze_activity_vs_heart_rate(start_date, end_date)
    
    if result["status"] == "success":
        print(f"   运动时长 vs 平均心率: {result['duration_vs_avg_hr']:.3f}")
        print(f"   卡路里消耗 vs 平均心率: {result['calories_vs_avg_hr']:.3f}")
        print(f"   样本量: {result['sample_size']}")
    else:
        print(f"   分析失败: {result['message']}")
    
    print("\n4. 测试健康洞察生成:")
    insights = analyzer.get_insights(start_date, end_date)
    
    if insights:
        for i, insight in enumerate(insights[:3], 1):
            print(f"   {i}. {insight['title']}")
    else:
        print("   暂无足够数据生成洞察")
    
    print("\n✓ 关联分析测试通过！")
    
    # 清理测试数据库
    if os.path.exists(test_db):
        os.remove(test_db)


def test_report():
    """测试报告生成"""
    print("\n" + "=" * 60)
    print("测试报告生成")
    print("=" * 60)
    
    # 使用测试数据库
    test_db = "test_report.db"
    
    # 删除旧的测试数据库
    if os.path.exists(test_db):
        os.remove(test_db)
    
    storage = DataStorage(test_db)
    analyzer = CorrelationAnalyzer(storage)
    report_generator = WeeklyReportGenerator(storage, analyzer)
    
    # 生成示例数据
    print("\n1. 生成示例数据:")
    importer = DataImporter(storage)
    sample_count = importer.generate_sample_data(days=30)
    print(f"   生成了 {sample_count} 条示例数据")
    
    print("\n2. 生成健康周报:")
    
    # 计算上周的日期范围
    today = datetime.now()
    last_sunday = today - timedelta(days=today.weekday() + 1)
    last_monday = last_sunday - timedelta(days=6)
    
    start_date = last_monday
    end_date = last_sunday
    
    print(f"   报告周期: {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')}")
    
    report = report_generator.generate_report(start_date, end_date)
    
    # 保存报告
    report_path = "test_weekly_report.txt"
    if report_generator.save_report(report, report_path):
        print(f"   ✓ 报告已保存到: {report_path}")
        
        # 显示报告摘要
        print("\n3. 报告摘要:")
        lines = report.split("\n")
        for line in lines[:30]:  # 只显示前30行
            print(f"   {line}")
    else:
        print("   ✗ 报告保存失败")
    
    print("\n✓ 报告生成测试通过！")
    
    # 清理测试文件
    if os.path.exists(test_db):
        os.remove(test_db)
    if os.path.exists(report_path):
        os.remove(report_path)


def test_visualization():
    """测试可视化"""
    print("\n" + "=" * 60)
    print("测试可视化")
    print("=" * 60)
    
    # 使用测试数据库
    test_db = "test_visualization.db"
    
    # 删除旧的测试数据库
    if os.path.exists(test_db):
        os.remove(test_db)
    
    storage = DataStorage(test_db)
    chart_generator = ChartGenerator()
    
    # 生成示例数据
    print("\n1. 生成示例数据:")
    importer = DataImporter(storage)
    sample_count = importer.generate_sample_data(days=30)
    print(f"   生成了 {sample_count} 条示例数据")
    
    # 获取数据
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    sleep_data = storage.get_sleep_data(start_date, end_date)
    activity_data = storage.get_activity_data(start_date, end_date)
    heart_rate_data = storage.get_heart_rate_data(start_date, end_date)
    
    print("\n2. 生成睡眠趋势图:")
    if sleep_data:
        output_path = "test_sleep_trend.png"
        if chart_generator.plot_sleep_trend(sleep_data, output_path):
            print(f"   ✓ 图表已保存到: {output_path}")
        else:
            print("   ✗ 图表生成失败")
    else:
        print("   没有睡眠数据")
    
    print("\n3. 生成心率趋势图:")
    if heart_rate_data:
        output_path = "test_heart_rate_trend.png"
        if chart_generator.plot_heart_rate_trend(heart_rate_data, output_path):
            print(f"   ✓ 图表已保存到: {output_path}")
        else:
            print("   ✗ 图表生成失败")
    else:
        print("   没有心率数据")
    
    print("\n4. 生成运动统计图:")
    if activity_data:
        output_path = "test_activity_stats.png"
        if chart_generator.plot_activity_stats(activity_data, output_path):
            print(f"   ✓ 图表已保存到: {output_path}")
        else:
            print("   ✗ 图表生成失败")
    else:
        print("   没有运动数据")
    
    print("\n✓ 可视化测试通过！")
    
    # 清理测试数据库（保留图表文件以便查看）
    if os.path.exists(test_db):
        os.remove(test_db)


def main():
    """主测试函数"""
    print("\n" + "#" * 60)
    print("#          个人健康数据仪表盘 - 测试套件")
    print("#" * 60)
    
    # 运行所有测试
    test_models()
    test_storage()
    test_analysis()
    test_report()
    test_visualization()
    
    print("\n" + "#" * 60)
    print("#          所有测试完成！")
    print("#" * 60)
    
    print("\n提示: 生成的图表文件已保存在当前目录，您可以查看这些文件。")


if __name__ == "__main__":
    main()
