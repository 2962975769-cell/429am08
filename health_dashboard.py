#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
个人健康数据仪表盘 - 主程序入口
实现睡眠、运动、心率等健康数据的收集、存储、分析和可视化
"""

import sys
import os
from datetime import datetime, timedelta
from typing import Optional

# 添加项目路径到系统路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from models import SleepData, ActivityData, HeartRateData, DataPoint
from storage import DataStorage
from input import DataImporter, ManualInput
from analysis import CorrelationAnalyzer
from visualization import ChartGenerator
from report import WeeklyReportGenerator


class HealthDashboard:
    """个人健康数据仪表盘主类"""
    
    def __init__(self, db_path: str = "health_data.db"):
        """
        初始化健康仪表盘
        
        Args:
            db_path: 数据库文件路径
        """
        self.storage = DataStorage(db_path)
        self.importer = DataImporter(self.storage)
        self.manual_input = ManualInput(self.storage)
        self.analyzer = CorrelationAnalyzer(self.storage)
        self.chart_generator = ChartGenerator()
        self.report_generator = WeeklyReportGenerator(self.storage, self.analyzer)
    
    def run(self):
        """运行主程序"""
        print("=" * 60)
        print("          个人健康数据仪表盘")
        print("=" * 60)
        
        while True:
            print("\n" + "=" * 60)
            print("主菜单:")
            print("1. 数据管理")
            print("2. 数据分析")
            print("3. 数据可视化")
            print("4. 健康周报")
            print("5. 退出程序")
            print("=" * 60)
            
            choice = input("\n请选择操作 (1-5): ").strip()
            
            if choice == "1":
                self._data_management_menu()
            elif choice == "2":
                self._analysis_menu()
            elif choice == "3":
                self._visualization_menu()
            elif choice == "4":
                self._report_menu()
            elif choice == "5":
                print("\n感谢使用个人健康数据仪表盘！")
                break
            else:
                print("无效的选择，请重新输入。")
    
    def _data_management_menu(self):
        """数据管理菜单"""
        while True:
            print("\n" + "=" * 60)
            print("数据管理菜单:")
            print("1. 手动输入数据")
            print("2. 从CSV文件导入数据")
            print("3. 查看所有数据")
            print("4. 删除指定日期的数据")
            print("5. 返回主菜单")
            print("=" * 60)
            
            choice = input("\n请选择操作 (1-5): ").strip()
            
            if choice == "1":
                self._manual_input_data()
            elif choice == "2":
                self._import_from_csv()
            elif choice == "3":
                self._view_all_data()
            elif choice == "4":
                self._delete_data()
            elif choice == "5":
                break
            else:
                print("无效的选择，请重新输入。")
    
    def _manual_input_data(self):
        """手动输入数据"""
        while True:
            print("\n" + "=" * 60)
            print("手动输入数据:")
            print("1. 输入睡眠数据")
            print("2. 输入运动数据")
            print("3. 输入心率数据")
            print("4. 返回数据管理菜单")
            print("=" * 60)
            
            choice = input("\n请选择操作 (1-4): ").strip()
            
            if choice == "1":
                self.manual_input.input_sleep_data()
            elif choice == "2":
                self.manual_input.input_activity_data()
            elif choice == "3":
                self.manual_input.input_heart_rate_data()
            elif choice == "4":
                break
            else:
                print("无效的选择，请重新输入。")
    
    def _import_from_csv(self):
        """从CSV文件导入数据"""
        print("\n从CSV文件导入数据:")
        file_path = input("请输入CSV文件路径: ").strip()
        
        if not os.path.exists(file_path):
            print(f"错误: 文件 '{file_path}' 不存在。")
            return
        
        data_type = input("请输入数据类型 (sleep/activity/heart_rate): ").strip().lower()
        
        if data_type not in ["sleep", "activity", "heart_rate"]:
            print("错误: 无效的数据类型。")
            return
        
        try:
            imported_count = self.importer.import_from_csv(file_path, data_type)
            print(f"成功导入 {imported_count} 条记录。")
        except Exception as e:
            print(f"导入失败: {str(e)}")
    
    def _view_all_data(self):
        """查看所有数据"""
        print("\n查看数据:")
        
        # 获取最近30天的数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        # 查看睡眠数据
        sleep_data = self.storage.get_sleep_data(start_date, end_date)
        if sleep_data:
            print(f"\n睡眠数据 ({len(sleep_data)} 条记录):")
            print("-" * 80)
            print(f"{'日期':<12} {'入睡时间':<10} {'醒来时间':<10} {'时长(小时)':<12} {'质量':<10}")
            print("-" * 80)
            for data in sleep_data[-10:]:  # 只显示最近10条
                print(f"{data.date.strftime('%Y-%m-%d'):<12} "
                      f"{data.bedtime.strftime('%H:%M'):<10} "
                      f"{data.wake_time.strftime('%H:%M'):<10} "
                      f"{data.duration_hours:<12.1f} "
                      f"{data.quality:<10}")
        else:
            print("\n暂无睡眠数据。")
        
        # 查看运动数据
        activity_data = self.storage.get_activity_data(start_date, end_date)
        if activity_data:
            print(f"\n运动数据 ({len(activity_data)} 条记录):")
            print("-" * 100)
            print(f"{'日期':<12} {'类型':<15} {'时长(分钟)':<12} {'卡路里':<10} {'步数':<10}")
            print("-" * 100)
            for data in activity_data[-10:]:  # 只显示最近10条
                print(f"{data.date.strftime('%Y-%m-%d'):<12} "
                      f"{data.activity_type:<15} "
                      f"{data.duration_minutes:<12} "
                      f"{data.calories_burned:<10} "
                      f"{data.steps if data.steps else 'N/A':<10}")
        else:
            print("\n暂无运动数据。")
        
        # 查看心率数据
        heart_rate_data = self.storage.get_heart_rate_data(start_date, end_date)
        if heart_rate_data:
            print(f"\n心率数据 ({len(heart_rate_data)} 条记录):")
            print("-" * 80)
            print(f"{'日期':<12} {'静息心率':<12} {'平均心率':<12} {'最高心率':<12}")
            print("-" * 80)
            for data in heart_rate_data[-10:]:  # 只显示最近10条
                print(f"{data.date.strftime('%Y-%m-%d'):<12} "
                      f"{data.resting_heart_rate:<12} "
                      f"{data.average_heart_rate:<12} "
                      f"{data.max_heart_rate:<12}")
        else:
            print("\n暂无心率数据。")
    
    def _delete_data(self):
        """删除指定日期的数据"""
        print("\n删除数据:")
        date_str = input("请输入要删除数据的日期 (YYYY-MM-DD): ").strip()
        
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            
            # 确认删除
            confirm = input(f"确认删除 {date_str} 的所有数据? (y/n): ").strip().lower()
            if confirm == "y":
                self.storage.delete_sleep_data(target_date)
                self.storage.delete_activity_data(target_date)
                self.storage.delete_heart_rate_data(target_date)
                print(f"已删除 {date_str} 的所有数据。")
            else:
                print("取消删除操作。")
        except ValueError:
            print("错误: 无效的日期格式。请使用 YYYY-MM-DD 格式。")
    
    def _analysis_menu(self):
        """数据分析菜单"""
        while True:
            print("\n" + "=" * 60)
            print("数据分析菜单:")
            print("1. 分析睡眠时长与次日静息心率的相关性")
            print("2. 分析运动与心率变化的相关性")
            print("3. 分析睡眠质量与运动的相关性")
            print("4. 查看所有相关性分析结果")
            print("5. 返回主菜单")
            print("=" * 60)
            
            choice = input("\n请选择操作 (1-5): ").strip()
            
            if choice == "1":
                self._analyze_sleep_heart_rate()
            elif choice == "2":
                self._analyze_activity_heart_rate()
            elif choice == "3":
                self._analyze_sleep_quality_activity()
            elif choice == "4":
                self._view_all_correlations()
            elif choice == "5":
                break
            else:
                print("无效的选择，请重新输入。")
    
    def _analyze_sleep_heart_rate(self):
        """分析睡眠时长与次日静息心率的相关性"""
        print("\n分析睡眠时长与次日静息心率的相关性:")
        
        # 分析过去30天的数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        result = self.analyzer.analyze_sleep_vs_next_day_resting_hr(start_date, end_date)
        
        if result["status"] == "success":
            print(f"\n相关性分析结果:")
            print(f"  相关系数: {result['correlation']:.3f}")
            print(f"  P值: {result['p_value']:.4f}")
            print(f"  数据点数量: {result['sample_size']}")
            
            # 解释相关性
            if abs(result["correlation"]) > 0.7:
                strength = "强"
            elif abs(result["correlation"]) > 0.5:
                strength = "中等"
            elif abs(result["correlation"]) > 0.3:
                strength = "弱"
            else:
                strength = "几乎没有"
            
            direction = "正相关" if result["correlation"] > 0 else "负相关"
            
            print(f"\n解释: 您的数据显示睡眠时长与次日静息心率之间存在 {strength} {direction}")
            if result["correlation"] < 0:
                print("  这意味着更长的睡眠时长可能与更低的静息心率相关。")
            else:
                print("  这意味着更长的睡眠时长可能与更高的静息心率相关。")
            
            if result["p_value"] < 0.05:
                print("  统计显著性: 这个相关性在统计学上是显著的 (P < 0.05)")
            else:
                print("  统计显著性: 这个相关性在统计学上不显著 (P >= 0.05)")
                print("  建议: 收集更多数据以获得更可靠的结果。")
        else:
            print(f"分析失败: {result['message']}")
    
    def _analyze_activity_heart_rate(self):
        """分析运动与心率变化的相关性"""
        print("\n分析运动与心率变化的相关性:")
        
        # 分析过去30天的数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        result = self.analyzer.analyze_activity_vs_heart_rate(start_date, end_date)
        
        if result["status"] == "success":
            print(f"\n相关性分析结果:")
            print(f"  运动时长 vs 平均心率相关系数: {result['duration_vs_avg_hr']:.3f}")
            print(f"  卡路里消耗 vs 平均心率相关系数: {result['calories_vs_avg_hr']:.3f}")
            print(f"  数据点数量: {result['sample_size']}")
            
            print("\n解释:")
            if result['duration_vs_avg_hr'] > 0:
                print("  更长的运动时长与更高的平均心率相关，这符合预期。")
            else:
                print("  运动时长与平均心率呈负相关，这可能表明您的健身水平在提高。")
        else:
            print(f"分析失败: {result['message']}")
    
    def _analyze_sleep_quality_activity(self):
        """分析睡眠质量与运动的相关性"""
        print("\n分析睡眠质量与运动的相关性:")
        
        # 分析过去30天的数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        result = self.analyzer.analyze_sleep_quality_vs_activity(start_date, end_date)
        
        if result["status"] == "success":
            print(f"\n相关性分析结果:")
            print(f"  运动时长 vs 睡眠质量相关系数: {result['duration_vs_sleep_quality']:.3f}")
            print(f"  卡路里消耗 vs 睡眠质量相关系数: {result['calories_vs_sleep_quality']:.3f}")
            print(f"  数据点数量: {result['sample_size']}")
            
            if result['duration_vs_sleep_quality'] > 0:
                print("\n解释: 运动时长与睡眠质量呈正相关，运动可能有助于改善睡眠质量。")
            else:
                print("\n解释: 运动时长与睡眠质量呈负相关，可能需要调整运动时间或强度。")
        else:
            print(f"分析失败: {result['message']}")
    
    def _view_all_correlations(self):
        """查看所有相关性分析结果"""
        print("\n查看所有相关性分析结果:")
        
        # 分析过去30天的数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        all_results = self.analyzer.analyze_all_correlations(start_date, end_date)
        
        print("\n" + "=" * 80)
        print("相关性分析汇总")
        print("=" * 80)
        
        for analysis_name, result in all_results.items():
            print(f"\n【{analysis_name}】")
            if result["status"] == "success":
                for key, value in result.items():
                    if key not in ["status", "message", "sample_size"] and isinstance(value, (int, float)):
                        print(f"  {key}: {value:.3f}")
                if "sample_size" in result:
                    print(f"  数据点数量: {result['sample_size']}")
            else:
                print(f"  分析失败: {result['message']}")
    
    def _visualization_menu(self):
        """数据可视化菜单"""
        while True:
            print("\n" + "=" * 60)
            print("数据可视化菜单:")
            print("1. 睡眠数据趋势图")
            print("2. 心率数据趋势图")
            print("3. 运动数据统计图表")
            print("4. 睡眠与心率相关性散点图")
            print("5. 返回主菜单")
            print("=" * 60)
            
            choice = input("\n请选择操作 (1-5): ").strip()
            
            if choice == "1":
                self._plot_sleep_trend()
            elif choice == "2":
                self._plot_heart_rate_trend()
            elif choice == "3":
                self._plot_activity_stats()
            elif choice == "4":
                self._plot_sleep_heart_rate_correlation()
            elif choice == "5":
                break
            else:
                print("无效的选择，请重新输入。")
    
    def _plot_sleep_trend(self):
        """绘制睡眠数据趋势图"""
        print("\n绘制睡眠数据趋势图:")
        
        # 获取过去30天的数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        sleep_data = self.storage.get_sleep_data(start_date, end_date)
        
        if not sleep_data:
            print("错误: 没有足够的睡眠数据来生成图表。")
            return
        
        output_path = input("请输入输出文件路径 (默认: sleep_trend.png): ").strip()
        if not output_path:
            output_path = "sleep_trend.png"
        
        try:
            self.chart_generator.plot_sleep_trend(sleep_data, output_path)
            print(f"图表已成功保存到: {output_path}")
        except Exception as e:
            print(f"生成图表失败: {str(e)}")
    
    def _plot_heart_rate_trend(self):
        """绘制心率数据趋势图"""
        print("\n绘制心率数据趋势图:")
        
        # 获取过去30天的数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        heart_rate_data = self.storage.get_heart_rate_data(start_date, end_date)
        
        if not heart_rate_data:
            print("错误: 没有足够的心率数据来生成图表。")
            return
        
        output_path = input("请输入输出文件路径 (默认: heart_rate_trend.png): ").strip()
        if not output_path:
            output_path = "heart_rate_trend.png"
        
        try:
            self.chart_generator.plot_heart_rate_trend(heart_rate_data, output_path)
            print(f"图表已成功保存到: {output_path}")
        except Exception as e:
            print(f"生成图表失败: {str(e)}")
    
    def _plot_activity_stats(self):
        """绘制运动数据统计图表"""
        print("\n绘制运动数据统计图表:")
        
        # 获取过去30天的数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        activity_data = self.storage.get_activity_data(start_date, end_date)
        
        if not activity_data:
            print("错误: 没有足够的运动数据来生成图表。")
            return
        
        output_path = input("请输入输出文件路径 (默认: activity_stats.png): ").strip()
        if not output_path:
            output_path = "activity_stats.png"
        
        try:
            self.chart_generator.plot_activity_stats(activity_data, output_path)
            print(f"图表已成功保存到: {output_path}")
        except Exception as e:
            print(f"生成图表失败: {str(e)}")
    
    def _plot_sleep_heart_rate_correlation(self):
        """绘制睡眠与心率相关性散点图"""
        print("\n绘制睡眠与心率相关性散点图:")
        
        # 分析过去30天的数据
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        # 获取相关性数据
        result = self.analyzer.analyze_sleep_vs_next_day_resting_hr(start_date, end_date)
        
        if result["status"] != "success" or not result.get("data_points"):
            print("错误: 没有足够的数据来生成相关性图表。")
            return
        
        output_path = input("请输入输出文件路径 (默认: sleep_hr_correlation.png): ").strip()
        if not output_path:
            output_path = "sleep_hr_correlation.png"
        
        try:
            self.chart_generator.plot_correlation(
                result["data_points"], 
                "睡眠时长(小时)", 
                "次日静息心率", 
                output_path,
                title="睡眠时长与次日静息心率的相关性"
            )
            print(f"图表已成功保存到: {output_path}")
            print(f"相关系数: {result['correlation']:.3f}")
        except Exception as e:
            print(f"生成图表失败: {str(e)}")
    
    def _report_menu(self):
        """健康周报菜单"""
        while True:
            print("\n" + "=" * 60)
            print("健康周报菜单:")
            print("1. 生成上周健康周报")
            print("2. 生成指定日期范围的健康报告")
            print("3. 返回主菜单")
            print("=" * 60)
            
            choice = input("\n请选择操作 (1-3): ").strip()
            
            if choice == "1":
                self._generate_last_week_report()
            elif choice == "2":
                self._generate_custom_date_report()
            elif choice == "3":
                break
            else:
                print("无效的选择，请重新输入。")
    
    def _generate_last_week_report(self):
        """生成上周健康周报"""
        print("\n生成上周健康周报:")
        
        # 计算上周的日期范围
        today = datetime.now()
        # 找到上周日
        last_sunday = today - timedelta(days=today.weekday() + 1)
        # 找到上周一
        last_monday = last_sunday - timedelta(days=6)
        
        start_date = last_monday
        end_date = last_sunday
        
        print(f"报告日期范围: {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')}")
        
        output_path = input("请输入输出文件路径 (默认: weekly_report.txt): ").strip()
        if not output_path:
            output_path = "weekly_report.txt"
        
        try:
            report = self.report_generator.generate_report(start_date, end_date)
            self.report_generator.save_report(report, output_path)
            
            print(f"\n健康周报已成功生成并保存到: {output_path}")
            print("\n" + "=" * 60)
            print("报告摘要:")
            print("=" * 60)
            
            # 显示报告摘要
            for line in report.split("\n")[:20]:  # 只显示前20行
                print(line)
                
        except Exception as e:
            print(f"生成报告失败: {str(e)}")
    
    def _generate_custom_date_report(self):
        """生成指定日期范围的健康报告"""
        print("\n生成指定日期范围的健康报告:")
        
        start_date_str = input("请输入开始日期 (YYYY-MM-DD): ").strip()
        end_date_str = input("请输入结束日期 (YYYY-MM-DD): ").strip()
        
        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
            
            if start_date > end_date:
                print("错误: 开始日期不能晚于结束日期。")
                return
            
            output_path = input("请输入输出文件路径 (默认: health_report.txt): ").strip()
            if not output_path:
                output_path = "health_report.txt"
            
            report = self.report_generator.generate_report(start_date, end_date)
            self.report_generator.save_report(report, output_path)
            
            print(f"\n健康报告已成功生成并保存到: {output_path}")
            print("\n" + "=" * 60)
            print("报告摘要:")
            print("=" * 60)
            
            # 显示报告摘要
            for line in report.split("\n")[:20]:  # 只显示前20行
                print(line)
                
        except ValueError:
            print("错误: 无效的日期格式。请使用 YYYY-MM-DD 格式。")
        except Exception as e:
            print(f"生成报告失败: {str(e)}")


def main():
    """主函数"""
    dashboard = HealthDashboard()
    dashboard.run()


if __name__ == "__main__":
    main()
