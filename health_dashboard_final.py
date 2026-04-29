#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
个人健康数据仪表盘 - 最终版本
整合所有改进：安全机制、数据校验、演示解耦、核心算法、可视化
"""

import sys
import os
from datetime import datetime, date, timedelta
from typing import Optional, Dict, Any, List

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 核心模块导入
try:
    from core import (
        HealthDashboardException, UserNotFoundException,
        DataValidationException, DatabaseException,
        InsufficientDataException, AnalysisException,
        AuthenticationException, InvalidRangeException,
        DependencyException,
        hash_password, verify_password,
        get_settings
    )
    CORE_AVAILABLE = True
except ImportError as e:
    print(f"警告: 核心模块导入失败: {e}")
    CORE_AVAILABLE = False

# 数据验证
try:
    from core.validators import InputValidator
    VALIDATORS_AVAILABLE = True
except ImportError:
    VALIDATORS_AVAILABLE = False

# 数据模型
try:
    from models_v2.user import User, UserRole, UserStatus
    from models_v2.health_data import (
        SleepDataV2, ActivityDataV2, HeartRateDataV2,
        SleepQuality, ActivityType, ActivityIntensity
    )
    MODELS_AVAILABLE = True
except ImportError:
    MODELS_AVAILABLE = False

# 数据访问
try:
    from repositories.unit_of_work import UnitOfWork, initialize_database
    REPOSITORIES_AVAILABLE = True
except ImportError:
    REPOSITORIES_AVAILABLE = False

# 演示服务
try:
    from services.demo_service import DemoService, setup_demo
    DEMO_SERVICE_AVAILABLE = True
except ImportError:
    DEMO_SERVICE_AVAILABLE = False

# 分析引擎
try:
    from analysis_v2 import (
        PearsonCorrelation, SpearmanCorrelation,
        StatisticsCalculator,
        detect_trend, calculate_linear_regression
    )
    ANALYSIS_AVAILABLE = True
except ImportError:
    ANALYSIS_AVAILABLE = False

# 可视化（可选）
VISUALIZATION_AVAILABLE = False
try:
    from visualization_v2 import (
        render_sleep_trend, render_heart_rate_trend,
        render_activity_trend, render_correlation_scatter,
        HAS_MATPLOTLIB
    )
    VISUALIZATION_AVAILABLE = True
except ImportError:
    HAS_MATPLOTLIB = False


class HealthDashboardFinal:
    """
    个人健康数据仪表盘 - 最终版本
    """
    
    def __init__(self):
        """初始化仪表盘"""
        if not CORE_AVAILABLE:
            print("错误: 核心模块不可用，程序无法运行")
            sys.exit(1)
        
        self._settings = get_settings()
        self._current_user: Optional[User] = None
        self._uow: Optional[UnitOfWork] = None
        
        # 初始化数据库
        self._init_database()
        
        # 初始化演示服务
        self._demo_service = DemoService() if DEMO_SERVICE_AVAILABLE else None
    
    def _init_database(self):
        """初始化数据库"""
        if not REPOSITORIES_AVAILABLE:
            print("警告: 数据访问模块不可用")
            return
        
        try:
            initialize_database(self._settings.database.path)
            print("✓ 数据库初始化完成")
        except Exception as e:
            print(f"✗ 数据库初始化失败: {e}")
            sys.exit(1)
    
    def _get_uow(self) -> UnitOfWork:
        """获取工作单元"""
        if self._uow is None:
            self._uow = UnitOfWork(self._settings.database.path)
        return self._uow
    
    def run(self):
        """运行主程序"""
        print("=" * 70)
        print("          个人健康数据仪表盘 v3.0")
        print("=" * 70)
        print("\n功能特性:")
        
        if CORE_AVAILABLE:
            print("  ✓ 安全模块 (密码哈希)")
        if VALIDATORS_AVAILABLE:
            print("  ✓ 严格数据校验")
        if DEMO_SERVICE_AVAILABLE:
            print("  ✓ 独立演示服务")
        if ANALYSIS_AVAILABLE:
            print("  ✓ 分析引擎 (皮尔逊相关系数等)")
        if VISUALIZATION_AVAILABLE and HAS_MATPLOTLIB:
            print("  ✓ 可视化渲染 (Matplotlib)")
        else:
            print("  ○ 可视化功能 (未安装 matplotlib)")
        
        while True:
            try:
                if self._current_user is None:
                    self._show_login_menu()
                else:
                    self._show_main_menu()
            except KeyboardInterrupt:
                print("\n\n程序已退出")
                break
            except HealthDashboardException as e:
                print(f"\n✗ 错误: {e.message}")
            except Exception as e:
                print(f"\n✗ 发生未知错误: {e}")
                if self._settings.is_development():
                    import traceback
                    traceback.print_exc()
    
    def _show_login_menu(self):
        """显示登录菜单"""
        print("\n" + "=" * 70)
        print("用户认证")
        print("=" * 70)
        print("\n1. 登录")
        print("2. 注册新用户")
        print("3. 演示模式（快速体验）")
        print("4. 退出程序")
        print("-" * 70)
        
        choice = input("\n请选择操作 (1-4): ").strip()
        
        if choice == "1":
            self._login()
        elif choice == "2":
            self._register()
        elif choice == "3":
            self._demo_mode()
        elif choice == "4":
            raise KeyboardInterrupt()
        else:
            print("无效的选择，请重新输入。")
    
    def _login(self):
        """用户登录"""
        print("\n" + "-" * 70)
        print("用户登录")
        print("-" * 70)
        
        username = input("用户名: ").strip()
        password = input("密码: ").strip()
        
        if not username or not password:
            print("✗ 用户名和密码不能为空")
            return
        
        with self._get_uow() as uow:
            user = uow.users.find_by_username(username)
            
            if user is None:
                print(f"✗ 用户 '{username}' 不存在")
                return
            
            # 验证密码
            if not verify_password(password, user.hashed_password):
                print("✗ 密码错误")
                return
            
            # 更新最后登录时间
            uow.users.update_last_login(user.id)
            
            self._current_user = user
            print(f"\n✓ 登录成功！欢迎回来，{user.get_full_name()}")
    
    def _register(self):
        """用户注册"""
        print("\n" + "-" * 70)
        print("用户注册")
        print("-" * 70)
        
        username = input("用户名 (3-50字符): ").strip()
        email = input("邮箱地址: ").strip()
        password = input("密码 (至少6字符): ").strip()
        confirm_password = input("确认密码: ").strip()
        
        # 验证
        if len(username) < 3:
            print("✗ 用户名至少需要3个字符")
            return
        
        if password != confirm_password:
            print("✗ 两次输入的密码不一致")
            return
        
        if len(password) < 6:
            print("✗ 密码至少需要6个字符")
            return
        
        with self._get_uow() as uow:
            # 检查用户名是否已存在
            if uow.users.exists_by_username(username):
                print(f"✗ 用户名 '{username}' 已被使用")
                return
            
            # 创建新用户
            new_user = User(
                username=username,
                email=email,
                hashed_password=hash_password(password),
                display_name=username,
                role=UserRole.USER,
                status=UserStatus.ACTIVE
            )
            
            uow.users.save(new_user)
            
            print(f"\n✓ 注册成功！您的用户ID是: {new_user.id}")
            print("安全提示: 您的密码已使用安全哈希算法加密存储")
    
    def _demo_mode(self):
        """演示模式"""
        print("\n" + "-" * 70)
        print("演示模式")
        print("-" * 70)
        
        if not DEMO_SERVICE_AVAILABLE:
            print("✗ 演示服务不可用")
            return
        
        print("正在创建演示环境...\n")
        
        try:
            demo_info = self._demo_service.setup_demo_environment(days=30)
            
            print("✓ 演示环境已创建")
            print(f"  演示用户: {demo_info['user'].username}")
            print(f"  生成数据: {demo_info['total_records']} 条")
            
            # 登录演示用户
            with self._get_uow() as uow:
                self._current_user = uow.users.find_by_username("demo_user")
            
            print(f"\n✓ 演示模式已激活！")
            print(f"  用户名: demo_user")
            print(f"  密码: demo123")
            
        except Exception as e:
            print(f"✗ 演示模式创建失败: {e}")
    
    def _show_main_menu(self):
        """显示主菜单"""
        user_name = self._current_user.get_full_name() if self._current_user else "用户"
        
        print(f"\n{'=' * 70}")
        print(f"欢迎, {user_name} | 用户ID: {self._current_user.id if self._current_user else 'N/A'}")
        print("=" * 70)
        print("\n1. 数据管理")
        print("2. 数据分析")
        if VISUALIZATION_AVAILABLE and HAS_MATPLOTLIB:
            print("3. 数据可视化")
        print("4. 用户设置")
        print("5. 退出登录")
        print("6. 退出程序")
        print("-" * 70)
        
        choice = input("\n请选择操作: ").strip()
        
        if choice == "1":
            self._data_management_menu()
        elif choice == "2":
            self._analysis_menu()
        elif choice == "3" and VISUALIZATION_AVAILABLE and HAS_MATPLOTLIB:
            self._visualization_menu()
        elif choice == "4":
            self._user_settings_menu()
        elif choice == "5":
            self._current_user = None
            print("\n✓ 已退出登录")
        elif choice == "6":
            raise KeyboardInterrupt()
        else:
            print("无效的选择，请重新输入。")
    
    def _data_management_menu(self):
        """数据管理菜单"""
        print("\n" + "=" * 70)
        print("数据管理")
        print("=" * 70)
        print("\n1. 输入睡眠数据")
        print("2. 输入运动数据")
        print("3. 输入心率数据")
        print("4. 查看我的数据")
        print("5. 返回主菜单")
        print("-" * 70)
        
        choice = input("\n请选择操作: ").strip()
        
        if choice == "1":
            self._input_sleep_data()
        elif choice == "2":
            self._input_activity_data()
        elif choice == "3":
            self._input_heart_rate_data()
        elif choice == "4":
            self._view_my_data()
        elif choice == "5":
            return
        else:
            print("无效的选择，请重新输入。")
    
    def _input_sleep_data(self):
        """输入睡眠数据"""
        print("\n" + "-" * 70)
        print("输入睡眠数据")
        print("-" * 70)
        
        # 日期
        date_input = input("日期 (YYYY-MM-DD，默认今天): ").strip()
        if not date_input:
            target_date = date.today()
        else:
            try:
                target_date = datetime.strptime(date_input, "%Y-%m-%d").date()
            except ValueError:
                print("✗ 无效的日期格式")
                return
        
        # 睡眠时长
        duration_input = input("睡眠时长 (小时，如 7.5): ").strip()
        if not duration_input:
            print("✗ 请输入睡眠时长")
            return
        
        try:
            duration_hours = float(duration_input)
            duration_minutes = int(duration_hours * 60)
        except ValueError:
            print("✗ 无效的时长格式")
            return
        
        # 睡眠质量
        print("\n睡眠质量:")
        print("1. 差")
        print("2. 一般")
        print("3. 良好 (默认)")
        print("4. 优秀")
        quality_input = input("请选择: ").strip() or "3"
        
        quality_map = {
            "1": SleepQuality.POOR,
            "2": SleepQuality.FAIR,
            "3": SleepQuality.GOOD,
            "4": SleepQuality.EXCELLENT
        }
        quality = quality_map.get(quality_input, SleepQuality.GOOD)
        
        # 保存
        with self._get_uow() as uow:
            sleep_data = SleepDataV2(
                user_id=self._current_user.id,
                date=target_date,
                duration_minutes=duration_minutes,
                quality=quality,
                quality_score=25 + (int(quality_input) - 1) * 25 if quality_input.isdigit() else 75,
                source="manual"
            )
            
            uow.sleep_data.save(sleep_data)
            print(f"\n✓ 睡眠数据保存成功！")
    
    def _input_activity_data(self):
        """输入运动数据"""
        print("\n" + "-" * 70)
        print("输入运动数据")
        print("-" * 70)
        
        # 日期
        date_input = input("日期 (YYYY-MM-DD，默认今天): ").strip()
        target_date = date.today()
        if date_input:
            try:
                target_date = datetime.strptime(date_input, "%Y-%m-%d").date()
            except ValueError:
                print("✗ 无效的日期格式")
                return
        
        # 运动类型
        print("\n运动类型:")
        print("1. 步行 (默认)")
        print("2. 跑步")
        print("3. 骑行")
        print("4. 游泳")
        print("5. 健身")
        print("6. 瑜伽")
        type_input = input("请选择: ").strip() or "1"
        
        type_map = {
            "1": ActivityType.WALKING,
            "2": ActivityType.RUNNING,
            "3": ActivityType.CYCLING,
            "4": ActivityType.SWIMMING,
            "5": ActivityType.GYM,
            "6": ActivityType.YOGA
        }
        activity_type = type_map.get(type_input, ActivityType.WALKING)
        
        # 运动时长
        duration_input = input("运动时长 (分钟): ").strip()
        if not duration_input:
            print("✗ 请输入运动时长")
            return
        
        try:
            duration_minutes = int(duration_input)
        except ValueError:
            print("✗ 无效的时长格式")
            return
        
        # 卡路里
        calories_input = input("消耗卡路里 (可选): ").strip()
        calories = 0
        if calories_input:
            try:
                calories = int(calories_input)
            except ValueError:
                print("警告: 无效的卡路里格式")
        
        # 保存
        with self._get_uow() as uow:
            activity_data = ActivityDataV2(
                user_id=self._current_user.id,
                date=target_date,
                activity_type=activity_type,
                duration_minutes=duration_minutes,
                calories_burned=calories,
                source="manual"
            )
            
            uow.activity_data.save(activity_data)
            print(f"\n✓ 运动数据保存成功！")
    
    def _input_heart_rate_data(self):
        """输入心率数据"""
        print("\n" + "-" * 70)
        print("输入心率数据")
        print("-" * 70)
        
        # 日期
        date_input = input("日期 (YYYY-MM-DD，默认今天): ").strip()
        target_date = date.today()
        if date_input:
            try:
                target_date = datetime.strptime(date_input, "%Y-%m-%d").date()
            except ValueError:
                print("✗ 无效的日期格式")
                return
        
        # 静息心率
        resting_input = input("静息心率 (默认70): ").strip()
        resting_hr = 70
        if resting_input:
            try:
                resting_hr = int(resting_input)
            except ValueError:
                print("警告: 无效的心率格式，使用默认值70")
        
        # 平均心率
        avg_input = input("平均心率 (可选): ").strip()
        avg_hr = None
        if avg_input:
            try:
                avg_hr = int(avg_input)
            except ValueError:
                print("警告: 无效的心率格式")
        
        # 保存
        with self._get_uow() as uow:
            hr_data = HeartRateDataV2(
                user_id=self._current_user.id,
                date=target_date,
                resting_heart_rate=resting_hr,
                average_heart_rate=avg_hr,
                source="manual"
            )
            
            uow.heart_rate_data.save(hr_data)
            print(f"\n✓ 心率数据保存成功！")
    
    def _view_my_data(self):
        """查看我的数据"""
        print("\n" + "=" * 70)
        print("查看我的数据")
        print("=" * 70)
        
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        with self._get_uow() as uow:
            # 睡眠数据
            sleep_data = uow.sleep_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if sleep_data:
                print(f"\n【睡眠数据】最近30天共 {len(sleep_data)} 条记录")
                print("-" * 70)
                print(f"{'日期':<12} {'时长(小时)':<12} {'质量':<10}")
                print("-" * 70)
                for data in sleep_data[-10:]:
                    print(f"{data.date.strftime('%Y-%m-%d'):<12} "
                          f"{data.get_duration_hours():<12.1f} "
                          f"{data.quality.value:<10}")
                
                # 统计
                if ANALYSIS_AVAILABLE:
                    durations = [s.get_duration_hours() for s in sleep_data]
                    stats = StatisticsCalculator.summarize(durations)
                    print(f"\n  平均时长: {stats.mean:.1f} 小时")
                    print(f"  范围: {stats.min:.1f} - {stats.max:.1f} 小时")
            
            # 运动数据
            activity_data = uow.activity_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if activity_data:
                print(f"\n【运动数据】最近30天共 {len(activity_data)} 条记录")
                print("-" * 70)
                print(f"{'日期':<12} {'类型':<10} {'时长(分钟)':<12} {'卡路里':<10}")
                print("-" * 70)
                for data in activity_data[-10:]:
                    print(f"{data.date.strftime('%Y-%m-%d'):<12} "
                          f"{data.activity_type.value:<10} "
                          f"{data.duration_minutes:<12} "
                          f"{data.calories_burned:<10}")
            
            # 心率数据
            hr_data = uow.heart_rate_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if hr_data:
                print(f"\n【心率数据】最近30天共 {len(hr_data)} 条记录")
                print("-" * 70)
                print(f"{'日期':<12} {'静息心率':<10} {'平均心率':<10}")
                print("-" * 70)
                for data in hr_data[-10:]:
                    avg_str = str(data.average_heart_rate) if data.average_heart_rate else "N/A"
                    print(f"{data.date.strftime('%Y-%m-%d'):<12} "
                          f"{data.resting_heart_rate:<10} "
                          f"{avg_str:<10}")
                
                # 统计
                if ANALYSIS_AVAILABLE:
                    hrs = [h.resting_heart_rate for h in hr_data]
                    stats = StatisticsCalculator.summarize(hrs)
                    print(f"\n  平均静息心率: {stats.mean:.0f} bpm")
                    print(f"  范围: {stats.min:.0f} - {stats.max:.0f} bpm")
            
            if not sleep_data and not activity_data and not hr_data:
                print("\n暂无数据，请先输入数据或使用演示模式。")
    
    def _analysis_menu(self):
        """数据分析菜单"""
        print("\n" + "=" * 70)
        print("数据分析")
        print("=" * 70)
        
        if not ANALYSIS_AVAILABLE:
            print("\n✗ 分析模块不可用")
            input("\n按回车键返回...")
            return
        
        print("\n1. 睡眠与心率相关性分析 (皮尔逊相关系数)")
        print("2. 运动与心率相关性分析")
        print("3. 趋势分析")
        print("4. 综合统计摘要")
        print("5. 返回主菜单")
        print("-" * 70)
        
        choice = input("\n请选择操作: ").strip()
        
        if choice == "1":
            self._analyze_sleep_heart_rate()
        elif choice == "2":
            self._analyze_activity_heart_rate()
        elif choice == "3":
            self._trend_analysis()
        elif choice == "4":
            self._comprehensive_stats()
        elif choice == "5":
            return
        else:
            print("无效的选择，请重新输入。")
    
    def _analyze_sleep_heart_rate(self):
        """分析睡眠与心率的相关性"""
        print("\n" + "-" * 70)
        print("睡眠与心率相关性分析")
        print("-" * 70)
        
        end_date = date.today()
        start_date = end_date - timedelta(days=60)
        
        with self._get_uow() as uow:
            sleep_data = uow.sleep_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            hr_data = uow.heart_rate_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if not sleep_data or not hr_data:
                print("\n✗ 数据不足，无法进行相关性分析")
                return
            
            # 配对：睡眠日期 -> 次日心率
            sleep_by_date = {s.date: s for s in sleep_data}
            hr_by_date = {h.date: h for h in hr_data}
            
            sleep_durations = []
            next_day_hrs = []
            
            for sleep_date, sleep in sleep_by_date.items():
                next_day = sleep_date + timedelta(days=1)
                if next_day in hr_by_date:
                    sleep_durations.append(sleep.get_duration_hours())
                    next_day_hrs.append(hr_by_date[next_day].resting_heart_rate)
            
            if len(sleep_durations) < 3:
                print(f"\n✗ 有效配对数据不足: {len(sleep_durations)} 对")
                print("  需要至少3天的睡眠数据及其次日心率数据")
                return
            
            print(f"\n✓ 找到 {len(sleep_durations)} 对有效数据")
            
            # 计算皮尔逊相关系数
            print(f"\n{'=' * 70}")
            print("【皮尔逊相关系数分析】")
            print(f"{'=' * 70}")
            
            pearson_result = PearsonCorrelation.calculate(sleep_durations, next_day_hrs)
            
            print(f"\n{pearson_result.get_interpretation()}")
            
            # 生成洞察
            print(f"\n{'=' * 70}")
            print("【健康洞察】")
            print(f"{'=' * 70}")
            
            from analysis_v2.correlation import CorrelationDirection, CorrelationStrength
            
            if pearson_result.direction == CorrelationDirection.NEGATIVE:
                if pearson_result.strength in [CorrelationStrength.STRONG, CorrelationStrength.VERY_STRONG]:
                    print("\n✅ 发现强负相关关系！")
                    print("   更长的睡眠时间与更低的静息心率显著相关。")
                    print("\n💡 建议:")
                    print("   - 继续保持充足的睡眠 (7-9小时/晚)")
                    print("   - 建立规律的作息时间")
                else:
                    print("\nℹ️  发现负相关关系。")
                    print("   睡眠时长增加与心率降低存在一定关联。")
            
            elif pearson_result.direction == CorrelationDirection.POSITIVE:
                print("\n⚠️  发现正相关关系。")
                print("   建议关注睡眠质量而非单纯时长。")
            
            else:
                print("\nℹ️  未发现明显的线性相关关系。")
            
            if not pearson_result.is_significant:
                print(f"\n📊 统计提示: P值 = {pearson_result.p_value:.4f}")
                print("   当前相关性在统计学上不显著。")
                print("   建议继续收集更多数据。")
    
    def _analyze_activity_heart_rate(self):
        """分析运动与心率的相关性"""
        print("\n" + "-" * 70)
        print("运动与心率相关性分析")
        print("-" * 70)
        
        end_date = date.today()
        start_date = end_date - timedelta(days=60)
        
        with self._get_uow() as uow:
            activity_data = uow.activity_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            hr_data = uow.heart_rate_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if not activity_data or not hr_data:
                print("\n✗ 数据不足")
                return
            
            # 按日期汇总运动时长
            activity_by_date: Dict[date, int] = {}
            for activity in activity_data:
                if activity.date not in activity_by_date:
                    activity_by_date[activity.date] = 0
                activity_by_date[activity.date] += activity.duration_minutes
            
            # 与心率数据配对
            activity_durations = []
            resting_hrs = []
            
            hr_by_date = {h.date: h for h in hr_data}
            
            for activity_date, duration in activity_by_date.items():
                if activity_date in hr_by_date:
                    activity_durations.append(duration)
                    resting_hrs.append(hr_by_date[activity_date].resting_heart_rate)
            
            if len(activity_durations) < 3:
                print(f"\n✗ 有效配对数据不足: {len(activity_durations)} 对")
                return
            
            print(f"\n✓ 找到 {len(activity_durations)} 对有效数据")
            
            # 计算相关性
            pearson_result = PearsonCorrelation.calculate(activity_durations, resting_hrs)
            
            print(f"\n{pearson_result.get_interpretation()}")
    
    def _trend_analysis(self):
        """趋势分析"""
        print("\n" + "-" * 70)
        print("趋势分析")
        print("-" * 70)
        
        print("\n请选择要分析的指标:")
        print("1. 睡眠时长趋势")
        print("2. 静息心率趋势")
        print("3. 返回")
        
        choice = input("\n请选择: ").strip()
        
        if choice == "3":
            return
        
        end_date = date.today()
        start_date = end_date - timedelta(days=60)
        
        with self._get_uow() as uow:
            if choice == "1":
                # 睡眠时长趋势
                data = uow.sleep_data.find_by_user_and_date_range(
                    self._current_user.id, start_date, end_date
                )
                
                if not data or len(data) < 5:
                    print(f"\n✗ 数据不足，需要至少5天数据")
                    return
                
                sorted_data = sorted(data, key=lambda x: x.date)
                durations = [d.get_duration_hours() for d in sorted_data]
                
                print(f"\n{'=' * 70}")
                print("【睡眠时长趋势分析】")
                print(f"{'=' * 70}")
                
                trend = detect_trend(durations)
                
                print(f"\n趋势方向: {trend.direction.value}")
                print(f"趋势强度: {trend.trend_strength}")
                print(f"斜率: {trend.slope:.6f} 小时/天")
                print(f"R² (拟合度): {trend.r_squared:.4f}")
                
                from analysis_v2.trend import TrendDirection
                
                if trend.direction == TrendDirection.UPWARD:
                    print("\n📈 睡眠时长呈上升趋势")
                elif trend.direction == TrendDirection.DOWNWARD:
                    print("\n📉 睡眠时长呈下降趋势")
                    print("   建议关注睡眠时间")
                else:
                    print("\n➡️  睡眠时长保持平稳")
                
                if trend.r_squared < 0.3:
                    print("\n📊 注意: 趋势拟合度较低，数据波动较大")
            
            elif choice == "2":
                # 心率趋势
                data = uow.heart_rate_data.find_by_user_and_date_range(
                    self._current_user.id, start_date, end_date
                )
                
                if not data or len(data) < 5:
                    print(f"\n✗ 数据不足，需要至少5天数据")
                    return
                
                sorted_data = sorted(data, key=lambda x: x.date)
                hrs = [d.resting_heart_rate for d in sorted_data]
                
                print(f"\n{'=' * 70}")
                print("【静息心率趋势分析】")
                print(f"{'=' * 70}")
                
                trend = detect_trend(hrs)
                
                print(f"\n趋势方向: {trend.direction.value}")
                print(f"趋势强度: {trend.trend_strength}")
                print(f"斜率: {trend.slope:.6f} bpm/天")
                print(f"R² (拟合度): {trend.r_squared:.4f}")
                
                from analysis_v2.trend import TrendDirection
                
                if trend.direction == TrendDirection.DOWNWARD:
                    print("\n✅ 静息心率呈下降趋势")
                    print("   这通常表明心肺功能在改善！")
                elif trend.direction == TrendDirection.UPWARD:
                    print("\n⚠️  静息心率呈上升趋势")
                    print("   建议关注可能的影响因素：压力、睡眠、咖啡因等")
                else:
                    print("\n➡️  静息心率保持平稳")
    
    def _comprehensive_stats(self):
        """综合统计摘要"""
        print("\n" + "-" * 70)
        print("综合统计摘要")
        print("-" * 70)
        
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        with self._get_uow() as uow:
            sleep_data = uow.sleep_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            activity_data = uow.activity_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            hr_data = uow.heart_rate_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            print(f"\n{'=' * 70}")
            print(f"【过去30天数据统计】")
            print(f"{'=' * 70}")
            
            # 睡眠统计
            if sleep_data:
                durations = [s.get_duration_hours() for s in sleep_data]
                stats = StatisticsCalculator.summarize(durations)
                
                print(f"\n📊 睡眠数据 ({len(sleep_data)} 天):")
                print(f"  平均时长: {stats.mean:.1f} 小时/天")
                print(f"  中位数: {stats.median:.1f} 小时")
                print(f"  范围: {stats.min:.1f} - {stats.max:.1f} 小时")
                
                if stats.mean >= 7:
                    print("  ✅ 睡眠时长充足")
                elif stats.mean >= 6:
                    print("  ⚠️  睡眠时长基本充足")
                else:
                    print("  ❌ 睡眠时长不足")
            
            # 运动统计
            if activity_data:
                unique_dates = set(a.date for a in activity_data)
                total_duration = sum(a.duration_minutes for a in activity_data)
                
                print(f"\n🏃 运动数据:")
                print(f"  运动天数: {len(unique_dates)} 天")
                print(f"  运动次数: {len(activity_data)} 次")
                print(f"  总时长: {total_duration/60:.1f} 小时")
                
                days_in_period = (end_date - start_date).days + 1
                activity_rate = len(unique_dates) / days_in_period * 100
                
                print(f"  运动频率: {activity_rate:.1f}%")
                
                if activity_rate >= 70:
                    print("  ✅ 运动频率良好")
                elif activity_rate >= 50:
                    print("  ℹ️  运动频率一般")
                else:
                    print("  ⚠️  运动频率较低")
            
            # 心率统计
            if hr_data:
                hrs = [h.resting_heart_rate for h in hr_data]
                stats = StatisticsCalculator.summarize(hrs)
                
                print(f"\n❤️  心率数据 ({len(hr_data)} 天):")
                print(f"  平均静息心率: {stats.mean:.0f} bpm")
                print(f"  范围: {stats.min:.0f} - {stats.max:.0f} bpm")
                
                if stats.mean < 60:
                    print("  ✅ 静息心率较低（心肺功能良好）")
                elif stats.mean < 80:
                    print("  ✅ 静息心率正常")
                else:
                    print("  ⚠️  静息心率偏高")
    
    def _visualization_menu(self):
        """可视化菜单"""
        print("\n" + "=" * 70)
        print("数据可视化")
        print("=" * 70)
        
        if not HAS_MATPLOTLIB:
            print("\n✗ matplotlib 未安装，可视化功能不可用")
            print("  建议运行: pip install matplotlib")
            input("\n按回车键返回...")
            return
        
        print("\n1. 睡眠数据趋势图")
        print("2. 心率数据趋势图")
        print("3. 运动数据统计图表")
        print("4. 睡眠与心率相关性散点图")
        print("5. 返回主菜单")
        print("-" * 70)
        
        choice = input("\n请选择操作: ").strip()
        
        if choice == "1":
            self._render_sleep_chart()
        elif choice == "2":
            self._render_heart_rate_chart()
        elif choice == "3":
            self._render_activity_chart()
        elif choice == "4":
            self._render_correlation_chart()
        elif choice == "5":
            return
        else:
            print("无效的选择，请重新输入。")
    
    def _render_sleep_chart(self):
        """渲染睡眠图表"""
        print("\n正在生成睡眠趋势图...")
        
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        with self._get_uow() as uow:
            sleep_data = uow.sleep_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if not sleep_data or len(sleep_data) < 2:
                print(f"\n✗ 数据不足，需要至少2天数据")
                return
            
            sorted_data = sorted(sleep_data, key=lambda x: x.date)
            dates = [d.date for d in sorted_data]
            durations = [d.get_duration_hours() for d in sorted_data]
            qualities = [d.quality.value for d in sorted_data]
            
            try:
                result = render_sleep_trend(
                    dates, durations, qualities,
                    title=f"睡眠趋势分析 ({start_date} ~ {end_date})"
                )
                
                if result.success:
                    print(f"\n✅ 图表已生成！")
                    
                    # 询问是否保存
                    save_file = input("\n是否保存为PNG文件? (y/n): ").strip().lower()
                    if save_file == "y":
                        filename = f"sleep_trend_{date.today()}.png"
                        filepath = os.path.join(os.getcwd(), filename)
                        
                        result_with_file = render_sleep_trend(
                            dates, durations, qualities,
                            title=f"睡眠趋势分析 ({start_date} ~ {end_date})",
                            file_path=filepath
                        )
                        
                        if result_with_file.success:
                            print(f"\n✅ 图表已保存到: {filepath}")
                else:
                    print(f"\n✗ 图表生成失败: {result.error_message}")
                    
            except Exception as e:
                print(f"\n✗ 图表生成出错: {e}")
    
    def _render_heart_rate_chart(self):
        """渲染心率图表"""
        print("\n正在生成心率趋势图...")
        
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        with self._get_uow() as uow:
            hr_data = uow.heart_rate_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if not hr_data or len(hr_data) < 2:
                print(f"\n✗ 数据不足")
                return
            
            sorted_data = sorted(hr_data, key=lambda x: x.date)
            dates = [d.date for d in sorted_data]
            resting_hrs = [d.resting_heart_rate for d in sorted_data]
            avg_hrs = [d.average_heart_rate for d in sorted_data]
            
            try:
                result = render_heart_rate_trend(
                    dates, resting_hrs, avg_hrs,
                    title=f"心率趋势分析 ({start_date} ~ {end_date})"
                )
                
                if result.success:
                    print(f"\n✅ 图表已生成！")
                    
                    save_file = input("\n是否保存为PNG文件? (y/n): ").strip().lower()
                    if save_file == "y":
                        filename = f"heart_rate_trend_{date.today()}.png"
                        filepath = os.path.join(os.getcwd(), filename)
                        
                        result_with_file = render_heart_rate_trend(
                            dates, resting_hrs, avg_hrs,
                            title=f"心率趋势分析 ({start_date} ~ {end_date})",
                            file_path=filepath
                        )
                        
                        if result_with_file.success:
                            print(f"\n✅ 图表已保存到: {filepath}")
                            
            except Exception as e:
                print(f"\n✗ 图表生成出错: {e}")
    
    def _render_activity_chart(self):
        """渲染运动图表"""
        print("\n正在生成运动统计图表...")
        
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        with self._get_uow() as uow:
            activity_data = uow.activity_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if not activity_data or len(activity_data) < 2:
                print(f"\n✗ 数据不足")
                return
            
            # 按日期汇总
            activity_by_date: Dict[date, Dict[str, Any]] = {}
            for activity in activity_data:
                if activity.date not in activity_by_date:
                    activity_by_date[activity.date] = {
                        "duration": 0,
                        "calories": 0,
                        "steps": 0
                    }
                activity_by_date[activity.date]["duration"] += activity.duration_minutes
                activity_by_date[activity.date]["calories"] += activity.calories_burned
                if activity.steps:
                    activity_by_date[activity.date]["steps"] += activity.steps
            
            sorted_dates = sorted(activity_by_date.keys())
            durations = [activity_by_date[d]["duration"] for d in sorted_dates]
            calories = [activity_by_date[d]["calories"] for d in sorted_dates]
            steps = [activity_by_date[d]["steps"] for d in sorted_dates]
            
            try:
                result = render_activity_trend(
                    sorted_dates,
                    [s if s else 0 for s in steps],
                    durations,
                    calories,
                    title=f"运动统计图表 ({start_date} ~ {end_date})"
                )
                
                if result.success:
                    print(f"\n✅ 图表已生成！")
                    
                    save_file = input("\n是否保存为PNG文件? (y/n): ").strip().lower()
                    if save_file == "y":
                        filename = f"activity_trend_{date.today()}.png"
                        filepath = os.path.join(os.getcwd(), filename)
                        
                        result_with_file = render_activity_trend(
                            sorted_dates,
                            [s if s else 0 for s in steps],
                            durations,
                            calories,
                            title=f"运动统计图表 ({start_date} ~ {end_date})",
                            file_path=filepath
                        )
                        
                        if result_with_file.success:
                            print(f"\n✅ 图表已保存到: {filepath}")
                            
            except Exception as e:
                print(f"\n✗ 图表生成出错: {e}")
    
    def _render_correlation_chart(self):
        """渲染相关性散点图"""
        print("\n正在生成相关性散点图...")
        
        end_date = date.today()
        start_date = end_date - timedelta(days=60)
        
        with self._get_uow() as uow:
            sleep_data = uow.sleep_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            hr_data = uow.heart_rate_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if not sleep_data or not hr_data:
                print(f"\n✗ 数据不足")
                return
            
            # 配对
            sleep_by_date = {s.date: s for s in sleep_data}
            hr_by_date = {h.date: h for h in hr_data}
            
            sleep_durations = []
            next_day_hrs = []
            
            for sleep_date, sleep in sleep_by_date.items():
                next_day = sleep_date + timedelta(days=1)
                if next_day in hr_by_date:
                    sleep_durations.append(sleep.get_duration_hours())
                    next_day_hrs.append(hr_by_date[next_day].resting_heart_rate)
            
            if len(sleep_durations) < 3:
                print(f"\n✗ 有效配对数据不足: {len(sleep_durations)} 对")
                return
            
            print(f"\n✓ 找到 {len(sleep_durations)} 对有效数据")
            
            # 计算相关性
            pearson_result = PearsonCorrelation.calculate(sleep_durations, next_day_hrs)
            
            try:
                result = render_correlation_scatter(
                    sleep_durations, next_day_hrs,
                    "睡眠时长 (小时)", "次日静息心率 (bpm)",
                    "睡眠时长与次日心率相关性",
                    correlation_coefficient=pearson_result.correlation
                )
                
                if result.success:
                    print(f"\n✅ 图表已生成！")
                    
                    save_file = input("\n是否保存为PNG文件? (y/n): ").strip().lower()
                    if save_file == "y":
                        filename = f"correlation_sleep_hr_{date.today()}.png"
                        filepath = os.path.join(os.getcwd(), filename)
                        
                        result_with_file = render_correlation_scatter(
                            sleep_durations, next_day_hrs,
                            "睡眠时长 (小时)", "次日静息心率 (bpm)",
                            "睡眠时长与次日心率相关性",
                            correlation_coefficient=pearson_result.correlation,
                            file_path=filepath
                        )
                        
                        if result_with_file.success:
                            print(f"\n✅ 图表已保存到: {filepath}")
                            
            except Exception as e:
                print(f"\n✗ 图表生成出错: {e}")
    
    def _user_settings_menu(self):
        """用户设置菜单"""
        print("\n" + "=" * 70)
        print("用户设置")
        print("=" * 70)
        
        if not self._current_user:
            print("\n请先登录。")
            return
        
        with self._get_uow() as uow:
            user = uow.users.find_by_id(self._current_user.id)
            
            if user:
                print(f"\n用户信息:")
                print(f"  用户名: {user.username}")
                print(f"  邮箱: {user.email}")
                print(f"  显示名称: {user.display_name}")
                print(f"  角色: {user.role.value}")
                print(f"  状态: {user.status.value}")
                
                age = user.get_age()
                if age:
                    print(f"  年龄: {age} 岁")
                
                bmi = user.get_bmi()
                if bmi:
                    print(f"  BMI: {bmi:.1f} ({user.get_bmi_category()})")
                
                print(f"\n安全信息:")
                print(f"  密码使用安全哈希存储")
        
        print("\n1. 修改个人信息")
        print("2. 修改密码")
        print("3. 返回主菜单")
        print("-" * 70)
        
        choice = input("\n请选择操作: ").strip()
        
        if choice == "1":
            self._update_personal_info()
        elif choice == "2":
            self._change_password()
        elif choice == "3":
            return
        else:
            print("无效的选择，请重新输入。")
    
    def _update_personal_info(self):
        """修改个人信息"""
        print("\n" + "-" * 70)
        print("修改个人信息")
        print("-" * 70)
        
        with self._get_uow() as uow:
            user = uow.users.find_by_id(self._current_user.id)
            
            if not user:
                print("✗ 用户不存在")
                return
            
            print(f"\n当前显示名称: {user.display_name}")
            new_display_name = input("新显示名称 (留空保持不变): ").strip()
            if new_display_name:
                user.display_name = new_display_name
            
            print(f"\n当前邮箱: {user.email}")
            new_email = input("新邮箱 (留空保持不变): ").strip()
            if new_email:
                user.email = new_email
            
            print(f"\n当前身高: {user.height_cm or '未设置'} cm")
            height_input = input("新身高 (厘米，留空保持不变): ").strip()
            if height_input:
                try:
                    user.height_cm = float(height_input)
                except ValueError:
                    print("警告: 无效的身高格式")
            
            print(f"\n当前体重: {user.weight_kg or '未设置'} kg")
            weight_input = input("新体重 (公斤，留空保持不变): ").strip()
            if weight_input:
                try:
                    user.weight_kg = float(weight_input)
                except ValueError:
                    print("警告: 无效的体重格式")
            
            uow.users.save(user)
            self._current_user = user
            
            print("\n✓ 个人信息已更新！")
            
            bmi = user.get_bmi()
            if bmi:
                print(f"\n更新后的BMI: {bmi:.1f} ({user.get_bmi_category()})")
    
    def _change_password(self):
        """修改密码"""
        print("\n" + "-" * 70)
        print("修改密码")
        print("-" * 70)
        
        old_password = input("当前密码: ").strip()
        new_password = input("新密码: ").strip()
        confirm_password = input("确认新密码: ").strip()
        
        if not old_password or not new_password:
            print("✗ 密码不能为空")
            return
        
        if new_password != confirm_password:
            print("✗ 两次输入的新密码不一致")
            return
        
        if len(new_password) < 6:
            print("✗ 密码至少需要6个字符")
            return
        
        with self._get_uow() as uow:
            user = uow.users.find_by_id(self._current_user.id)
            
            if not user:
                print("✗ 用户不存在")
                return
            
            # 验证旧密码
            if not verify_password(old_password, user.hashed_password):
                print("✗ 当前密码错误")
                return
            
            # 更新密码
            uow.users.update_password(user.id, hash_password(new_password))
            
            print("\n✓ 密码已修改成功！")
            print("\n安全提示:")
            print("  - 您的密码已使用安全哈希算法重新加密存储")


def main():
    """主函数"""
    dashboard = HealthDashboardFinal()
    dashboard.run()


if __name__ == "__main__":
    main()
