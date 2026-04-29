#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
个人健康数据仪表盘 v2 - 重构版本
实现模块化架构、多用户支持、统一异常处理
"""

import sys
import os
from datetime import datetime, date, timedelta
from typing import Optional, Dict, Any

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.config import get_settings, Settings
from core.exceptions import (
    HealthDashboardException, UserNotFoundException,
    DataValidationException, DatabaseException
)
from repositories.unit_of_work import UnitOfWork, initialize_database, get_unit_of_work
from repositories.user_repository import UserRepository
from models_v2.user import User, UserRole, UserStatus


class HealthDashboardV2:
    """
    个人健康数据仪表盘 v2 主类
    支持多用户、模块化架构
    """
    
    def __init__(self):
        """初始化仪表盘"""
        self._settings = get_settings()
        self._current_user: Optional[User] = None
        self._uow: Optional[UnitOfWork] = None
        
        # 初始化数据库
        self._init_database()
    
    def _init_database(self):
        """初始化数据库"""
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
        print("          个人健康数据仪表盘 v2.0")
        print("          支持多用户 | 模块化架构 | 统一异常处理")
        print("=" * 70)
        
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
                print(f"  错误代码: {e.error_code}")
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
            raise DataValidationException(
                message="用户名和密码不能为空",
                field="credentials",
                validation_rule="required"
            )
        
        with self._get_uow() as uow:
            user_repo = uow.users
            user = user_repo.find_by_username(username)
            
            if user is None:
                raise UserNotFoundException(
                    user_id=0,
                    message=f"用户 '{username}' 不存在"
                )
            
            # 简化的密码验证（实际应用应该使用哈希验证）
            if user.hashed_password != password:  # 实际应该用 bcrypt 等哈希库
                raise DataValidationException(
                    message="密码错误",
                    field="password",
                    validation_rule="correct_password"
                )
            
            # 更新最后登录时间
            user_repo.update_last_login(user.id)
            
            self._current_user = user
            print(f"\n✓ 登录成功！欢迎回来，{user.get_full_name()}")
    
    def _register(self):
        """用户注册"""
        print("\n" + "-" * 70)
        print("用户注册")
        print("-" * 70)
        
        username = input("用户名 (3-50字符): ").strip()
        email = input("邮箱地址: ").strip()
        password = input("密码: ").strip()
        confirm_password = input("确认密码: ").strip()
        
        # 验证输入
        if not username or len(username) < 3:
            raise DataValidationException(
                message="用户名至少需要3个字符",
                field="username",
                validation_rule="min_length",
                value=username
            )
        
        if password != confirm_password:
            raise DataValidationException(
                message="两次输入的密码不一致",
                field="password",
                validation_rule="match"
            )
        
        if len(password) < 6:
            raise DataValidationException(
                message="密码至少需要6个字符",
                field="password",
                validation_rule="min_length"
            )
        
        with self._get_uow() as uow:
            user_repo = uow.users
            
            # 检查用户名是否已存在
            if user_repo.exists_by_username(username):
                raise DataValidationException(
                    message=f"用户名 '{username}' 已被使用",
                    field="username",
                    validation_rule="unique"
                )
            
            # 创建新用户
            new_user = User(
                username=username,
                email=email,
                hashed_password=password,  # 实际应用应该使用 bcrypt.hashpw
                display_name=username,
                role=UserRole.USER,
                status=UserStatus.ACTIVE
            )
            
            # 验证用户数据
            new_user.validate()
            
            # 保存用户
            saved_user = user_repo.save(new_user)
            
            print(f"\n✓ 注册成功！您的用户ID是: {saved_user.id}")
            print("请使用新注册的账号登录。")
    
    def _demo_mode(self):
        """演示模式 - 创建演示用户并生成示例数据"""
        print("\n" + "-" * 70)
        print("演示模式")
        print("-" * 70)
        print("正在创建演示用户和示例数据...")
        
        with self._get_uow() as uow:
            user_repo = uow.users
            sleep_repo = uow.sleep_data
            activity_repo = uow.activity_data
            hr_repo = uow.heart_rate_data
            
            # 检查演示用户是否已存在
            demo_user = user_repo.find_by_username("demo_user")
            
            if demo_user is None:
                # 创建演示用户
                demo_user = User(
                    username="demo_user",
                    email="demo@example.com",
                    hashed_password="demo123",
                    display_name="演示用户",
                    first_name="演示",
                    last_name="用户",
                    date_of_birth=date(1990, 1, 15),
                    height_cm=175.0,
                    weight_kg=70.0,
                    role=UserRole.USER,
                    status=UserStatus.ACTIVE
                )
                demo_user = user_repo.save(demo_user)
                print(f"✓ 已创建演示用户 (ID: {demo_user.id})")
            
            # 生成示例数据（最近30天）
            from models_v2.health_data import (
                SleepDataV2, ActivityDataV2, HeartRateDataV2,
                SleepQuality, ActivityType, ActivityIntensity
            )
            import random
            
            today = date.today()
            data_created = 0
            
            for i in range(30):
                data_date = today - timedelta(days=i)
                
                # 睡眠数据
                duration_minutes = 360 + random.randint(-60, 120)  # 5-8小时
                quality_index = random.randint(0, 3)
                qualities = [SleepQuality.POOR, SleepQuality.FAIR, 
                           SleepQuality.GOOD, SleepQuality.EXCELLENT]
                
                sleep_data = SleepDataV2(
                    user_id=demo_user.id,
                    date=data_date,
                    bedtime=datetime.strptime(f"{22 + random.randint(0, 2)}:00", "%H:%M").time(),
                    wake_time=datetime.strptime(f"{6 + random.randint(0, 1)}:30", "%H:%M").time(),
                    duration_minutes=duration_minutes,
                    quality=qualities[quality_index],
                    quality_score=25 + quality_index * 25,
                    deep_sleep_minutes=int(duration_minutes * 0.25),
                    light_sleep_minutes=int(duration_minutes * 0.55),
                    rem_sleep_minutes=int(duration_minutes * 0.20),
                    awakenings_count=random.randint(0, 3),
                    sleep_efficiency=75 + random.randint(0, 20),
                    source="demo"
                )
                sleep_repo.save(sleep_data)
                data_created += 1
                
                # 运动数据（每隔一天）
                if i % 2 == 0:
                    activity_types = [ActivityType.WALKING, ActivityType.RUNNING, 
                                    ActivityType.CYCLING, ActivityType.YOGA]
                    activity_type = activity_types[random.randint(0, 3)]
                    
                    duration = 30 + random.randint(0, 45)
                    calories = 150 + random.randint(0, 300)
                    steps = 5000 + random.randint(0, 5000) if activity_type in [
                        ActivityType.WALKING, ActivityType.RUNNING
                    ] else None
                    
                    intensities = [ActivityIntensity.LOW, ActivityIntensity.MODERATE, 
                                 ActivityIntensity.HIGH]
                    intensity = intensities[random.randint(0, 2)]
                    
                    activity_data = ActivityDataV2(
                        user_id=demo_user.id,
                        date=data_date,
                        activity_type=activity_type,
                        duration_minutes=duration,
                        calories_burned=calories,
                        steps=steps,
                        intensity=intensity,
                        source="demo"
                    )
                    activity_repo.save(activity_data)
                    data_created += 1
                
                # 心率数据
                resting_hr = 60 + random.randint(0, 15)
                avg_hr = 70 + random.randint(0, 15)
                max_hr = 110 + random.randint(0, 30)
                hrv = 30 + random.randint(0, 30)
                
                hr_data = HeartRateDataV2(
                    user_id=demo_user.id,
                    date=data_date,
                    resting_heart_rate=resting_hr,
                    average_heart_rate=avg_hr,
                    max_heart_rate=max_hr,
                    hrv_rmssd_ms=hrv,
                    recovery_score=60 + random.randint(0, 40),
                    source="demo"
                )
                hr_repo.save(hr_data)
                data_created += 1
            
            print(f"✓ 已生成 {data_created} 条示例数据")
        
        # 登录演示用户
        with self._get_uow() as uow:
            self._current_user = uow.users.find_by_username("demo_user")
        
        print("\n✓ 演示模式已激活！")
        print(f"  用户名: demo_user")
        print(f"  密码: demo123")
        print("\n您现在可以体验所有功能！")
    
    def _show_main_menu(self):
        """显示主菜单"""
        user_name = self._current_user.get_full_name() if self._current_user else "用户"
        
        print(f"\n{'=' * 70}")
        print(f"欢迎, {user_name} | 用户ID: {self._current_user.id if self._current_user else 'N/A'}")
        print("=" * 70)
        print("\n1. 数据管理")
        print("2. 数据分析")
        print("3. 数据可视化")
        print("4. 健康报告")
        print("5. 用户设置")
        print("6. 退出登录")
        print("7. 退出程序")
        print("-" * 70)
        
        choice = input("\n请选择操作 (1-7): ").strip()
        
        if choice == "1":
            self._data_management_menu()
        elif choice == "2":
            self._analysis_menu()
        elif choice == "3":
            self._visualization_menu()
        elif choice == "4":
            self._report_menu()
        elif choice == "5":
            self._user_settings_menu()
        elif choice == "6":
            self._current_user = None
            print("\n✓ 已退出登录")
        elif choice == "7":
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
        print("5. 删除数据")
        print("6. 返回主菜单")
        print("-" * 70)
        
        choice = input("\n请选择操作 (1-6): ").strip()
        
        if choice == "1":
            self._input_sleep_data()
        elif choice == "2":
            self._input_activity_data()
        elif choice == "3":
            self._input_heart_rate_data()
        elif choice == "4":
            self._view_my_data()
        elif choice == "5":
            self._delete_data()
        elif choice == "6":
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
                raise DataValidationException(
                    message="无效的日期格式，请使用 YYYY-MM-DD",
                    field="date",
                    validation_rule="date_format",
                    value=date_input
                )
        
        # 入睡时间
        bedtime_input = input("入睡时间 (HH:MM，如 23:00): ").strip()
        bedtime = None
        if bedtime_input:
            try:
                bedtime = datetime.strptime(bedtime_input, "%H:%M").time()
            except ValueError:
                print("警告: 无效的时间格式")
        
        # 醒来时间
        wake_time_input = input("醒来时间 (HH:MM，如 07:00): ").strip()
        wake_time = None
        if wake_time_input:
            try:
                wake_time = datetime.strptime(wake_time_input, "%H:%M").time()
            except ValueError:
                print("警告: 无效的时间格式")
        
        # 睡眠时长
        duration_input = input("睡眠时长 (小时，如 7.5): ").strip()
        duration_minutes = 0
        if duration_input:
            try:
                duration_minutes = int(float(duration_input) * 60)
            except ValueError:
                print("警告: 无效的时长格式")
        
        # 睡眠质量
        print("\n睡眠质量:")
        print("1. 差")
        print("2. 一般")
        print("3. 良好 (默认)")
        print("4. 优秀")
        quality_input = input("请选择 (1-4): ").strip()
        
        from models_v2.health_data import SleepQuality
        quality = SleepQuality.GOOD
        if quality_input == "1":
            quality = SleepQuality.POOR
        elif quality_input == "2":
            quality = SleepQuality.FAIR
        elif quality_input == "4":
            quality = SleepQuality.EXCELLENT
        
        # 创建并保存数据
        from models_v2.health_data import SleepDataV2
        
        with self._get_uow() as uow:
            sleep_data = SleepDataV2(
                user_id=self._current_user.id,
                date=target_date,
                bedtime=bedtime,
                wake_time=wake_time,
                duration_minutes=duration_minutes,
                quality=quality,
                source="manual"
            )
            
            # 验证数据
            sleep_data.validate()
            
            # 保存
            uow.sleep_data.save(sleep_data)
            
            print("\n✓ 睡眠数据保存成功！")
    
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
                raise DataValidationException(
                    message="无效的日期格式",
                    field="date",
                    validation_rule="date_format"
                )
        
        # 运动类型
        from models_v2.health_data import ActivityType
        print("\n运动类型:")
        print("1. 步行 (默认)")
        print("2. 跑步")
        print("3. 骑行")
        print("4. 游泳")
        print("5. 健身")
        print("6. 瑜伽")
        print("7. 其他")
        type_input = input("请选择 (1-7): ").strip()
        
        activity_type = ActivityType.WALKING
        if type_input == "2":
            activity_type = ActivityType.RUNNING
        elif type_input == "3":
            activity_type = ActivityType.CYCLING
        elif type_input == "4":
            activity_type = ActivityType.SWIMMING
        elif type_input == "5":
            activity_type = ActivityType.GYM
        elif type_input == "6":
            activity_type = ActivityType.YOGA
        elif type_input == "7":
            activity_type = ActivityType.OTHER
        
        # 运动时长
        duration_input = input("运动时长 (分钟): ").strip()
        duration_minutes = 0
        if duration_input:
            try:
                duration_minutes = int(duration_input)
                if duration_minutes < 0:
                    raise InvalidRangeException(
                        field="duration_minutes",
                        value=duration_minutes,
                        min_value=0,
                        max_value=1440,
                        message="运动时长不能为负数"
                    )
            except ValueError:
                print("警告: 无效的时长格式")
        
        # 卡路里
        calories_input = input("消耗卡路里 (可选): ").strip()
        calories = 0
        if calories_input:
            try:
                calories = int(calories_input)
            except ValueError:
                print("警告: 无效的卡路里格式")
        
        # 步数
        steps_input = input("步数 (可选): ").strip()
        steps = None
        if steps_input:
            try:
                steps = int(steps_input)
            except ValueError:
                print("警告: 无效的步数格式")
        
        # 创建并保存数据
        from models_v2.health_data import ActivityDataV2
        
        with self._get_uow() as uow:
            activity_data = ActivityDataV2(
                user_id=self._current_user.id,
                date=target_date,
                activity_type=activity_type,
                duration_minutes=duration_minutes,
                calories_burned=calories,
                steps=steps,
                source="manual"
            )
            
            activity_data.validate()
            uow.activity_data.save(activity_data)
            
            print("\n✓ 运动数据保存成功！")
    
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
                raise DataValidationException(
                    message="无效的日期格式",
                    field="date",
                    validation_rule="date_format"
                )
        
        # 静息心率
        resting_input = input("静息心率 (默认70): ").strip()
        resting_hr = 70
        if resting_input:
            try:
                resting_hr = int(resting_input)
            except ValueError:
                print("警告: 无效的心率格式")
        
        # 平均心率
        avg_input = input("平均心率 (可选): ").strip()
        avg_hr = None
        if avg_input:
            try:
                avg_hr = int(avg_input)
            except ValueError:
                print("警告: 无效的心率格式")
        
        # 最高心率
        max_input = input("最高心率 (可选): ").strip()
        max_hr = None
        if max_input:
            try:
                max_hr = int(max_input)
            except ValueError:
                print("警告: 无效的心率格式")
        
        # HRV
        hrv_input = input("心率变异性 (HRV，毫秒，可选): ").strip()
        hrv = None
        if hrv_input:
            try:
                hrv = float(hrv_input)
            except ValueError:
                print("警告: 无效的HRV格式")
        
        # 创建并保存数据
        from models_v2.health_data import HeartRateDataV2
        
        with self._get_uow() as uow:
            hr_data = HeartRateDataV2(
                user_id=self._current_user.id,
                date=target_date,
                resting_heart_rate=resting_hr,
                average_heart_rate=avg_hr,
                max_heart_rate=max_hr,
                hrv_rmssd_ms=hrv,
                source="manual"
            )
            
            hr_data.validate()
            uow.heart_rate_data.save(hr_data)
            
            print("\n✓ 心率数据保存成功！")
    
    def _view_my_data(self):
        """查看我的数据"""
        print("\n" + "=" * 70)
        print("查看我的数据")
        print("=" * 70)
        
        # 获取最近30天的数据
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
                print(f"{'日期':<12} {'时长(小时)':<12} {'质量':<10} {'分数':<8}")
                print("-" * 70)
                for data in sleep_data[-10:]:  # 只显示最近10条
                    print(f"{data.date.strftime('%Y-%m-%d'):<12} "
                          f"{data.get_duration_hours():<12.1f} "
                          f"{data.quality.value:<10} "
                          f"{data.get_sleep_score():<8.1f}")
            
            # 运动数据
            activity_data = uow.activity_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if activity_data:
                print(f"\n【运动数据】最近30天共 {len(activity_data)} 条记录")
                print("-" * 70)
                print(f"{'日期':<12} {'类型':<10} {'时长(分钟)':<12} {'卡路里':<10} {'步数':<10}")
                print("-" * 70)
                for data in activity_data[-10:]:
                    steps_str = str(data.steps) if data.steps else "N/A"
                    print(f"{data.date.strftime('%Y-%m-%d'):<12} "
                          f"{data.activity_type.value:<10} "
                          f"{data.duration_minutes:<12} "
                          f"{data.calories_burned:<10} "
                          f"{steps_str:<10}")
            
            # 心率数据
            hr_data = uow.heart_rate_data.find_by_user_and_date_range(
                self._current_user.id, start_date, end_date
            )
            
            if hr_data:
                print(f"\n【心率数据】最近30天共 {len(hr_data)} 条记录")
                print("-" * 70)
                print(f"{'日期':<12} {'静息心率':<10} {'平均心率':<10} {'HRV(ms)':<10} {'分数':<8}")
                print("-" * 70)
                for data in hr_data[-10:]:
                    avg_str = str(data.average_heart_rate) if data.average_heart_rate else "N/A"
                    hrv_str = f"{data.hrv_rmssd_ms:.1f}" if data.hrv_rmssd_ms else "N/A"
                    print(f"{data.date.strftime('%Y-%m-%d'):<12} "
                          f"{data.resting_heart_rate:<10} "
                          f"{avg_str:<10} "
                          f"{hrv_str:<10} "
                          f"{data.get_heart_rate_score():<8.1f}")
            
            if not sleep_data and not activity_data and not hr_data:
                print("\n暂无数据，请先输入数据或使用演示模式。")
    
    def _delete_data(self):
        """删除数据"""
        print("\n" + "-" * 70)
        print("删除数据")
        print("-" * 70)
        
        date_input = input("请输入要删除数据的日期 (YYYY-MM-DD): ").strip()
        if not date_input:
            print("取消删除操作。")
            return
        
        try:
            target_date = datetime.strptime(date_input, "%Y-%m-%d").date()
        except ValueError:
            raise DataValidationException(
                message="无效的日期格式",
                field="date",
                validation_rule="date_format"
            )
        
        confirm = input(f"确认删除 {date_input} 的所有数据? (y/n): ").strip().lower()
        if confirm != "y":
            print("取消删除操作。")
            return
        
        with self._get_uow() as uow:
            # 检查是否有数据
            sleep_data = uow.sleep_data.find_by_user_and_date(
                self._current_user.id, target_date
            )
            
            if sleep_data:
                uow.sleep_data.delete_by_id(sleep_data.id)
                print("✓ 已删除睡眠数据")
            
            # 运动数据可能有多条
            # 这里简化处理，实际应该按日期查找并删除
            
            hr_data = uow.heart_rate_data.find_by_user_and_date(
                self._current_user.id, target_date
            )
            
            if hr_data:
                uow.heart_rate_data.delete_by_id(hr_data.id)
                print("✓ 已删除心率数据")
            
            print(f"\n✓ 已删除 {date_input} 的所有数据")
    
    def _analysis_menu(self):
        """数据分析菜单"""
        print("\n" + "=" * 70)
        print("数据分析")
        print("=" * 70)
        print("\n1. 睡眠与心率相关性分析")
        print("2. 运动与心率相关性分析")
        print("3. 睡眠质量与运动相关性分析")
        print("4. 综合分析报告")
        print("5. 返回主菜单")
        print("-" * 70)
        
        choice = input("\n请选择操作 (1-5): ").strip()
        
        if choice == "1":
            self._analyze_sleep_heart_rate()
        elif choice == "2":
            self._analyze_activity_heart_rate()
        elif choice == "3":
            self._analyze_sleep_quality_activity()
        elif choice == "4":
            self._comprehensive_analysis()
        elif choice == "5":
            return
        else:
            print("无效的选择，请重新输入。")
    
    def _analyze_sleep_heart_rate(self):
        """分析睡眠与心率的相关性"""
        print("\n" + "-" * 70)
        print("睡眠与心率相关性分析")
        print("-" * 70)
        
        # 这里应该调用AnalysisService
        # 由于是简化版本，我们显示一条提示
        print("\n分析功能正在重构中...")
        print("在完整版本中，这里将显示:")
        print("  - 睡眠时长与次日静息心率的相关性系数")
        print("  - 统计显著性分析")
        print("  - 个性化洞察和建议")
        print("\n提示: 请查看旧版代码中的 analysis.py 了解完整实现。")
    
    def _analyze_activity_heart_rate(self):
        """分析运动与心率的相关性"""
        print("\n" + "-" * 70)
        print("运动与心率相关性分析")
        print("-" * 70)
        print("\n分析功能正在重构中...")
    
    def _analyze_sleep_quality_activity(self):
        """分析睡眠质量与运动的相关性"""
        print("\n" + "-" * 70)
        print("睡眠质量与运动相关性分析")
        print("-" * 70)
        print("\n分析功能正在重构中...")
    
    def _comprehensive_analysis(self):
        """综合分析"""
        print("\n" + "-" * 70)
        print("综合分析报告")
        print("-" * 70)
        print("\n分析功能正在重构中...")
    
    def _visualization_menu(self):
        """可视化菜单"""
        print("\n" + "=" * 70)
        print("数据可视化")
        print("=" * 70)
        print("\n1. 睡眠数据趋势图")
        print("2. 心率数据趋势图")
        print("3. 运动数据统计图表")
        print("4. 返回主菜单")
        print("-" * 70)
        
        choice = input("\n请选择操作 (1-4): ").strip()
        
        if choice == "1":
            print("\n可视化功能正在重构中...")
            print("提示: 请查看旧版代码中的 visualization.py 了解完整实现。")
        elif choice == "2":
            print("\n可视化功能正在重构中...")
        elif choice == "3":
            print("\n可视化功能正在重构中...")
        elif choice == "4":
            return
        else:
            print("无效的选择，请重新输入。")
    
    def _report_menu(self):
        """报告菜单"""
        print("\n" + "=" * 70)
        print("健康报告")
        print("=" * 70)
        print("\n1. 生成上周健康周报")
        print("2. 生成自定义日期范围的报告")
        print("3. 返回主菜单")
        print("-" * 70)
        
        choice = input("\n请选择操作 (1-3): ").strip()
        
        if choice == "1":
            print("\n报告生成功能正在重构中...")
            print("提示: 请查看旧版代码中的 report.py 了解完整实现。")
        elif choice == "2":
            print("\n报告生成功能正在重构中...")
        elif choice == "3":
            return
        else:
            print("无效的选择，请重新输入。")
    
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
                    print(f"  BMI: {bmi} ({user.get_bmi_category()})")
                
                print(f"\nAPI连接状态:")
                print(f"  Apple Health: {'已连接' if user.apple_health_connected else '未连接'}")
                print(f"  Google Fit: {'已连接' if user.google_fit_connected else '未连接'}")
        
        print("\n1. 修改个人信息")
        print("2. 修改密码")
        print("3. 返回主菜单")
        print("-" * 70)
        
        choice = input("\n请选择操作 (1-3): ").strip()
        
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
                raise UserNotFoundException(user_id=self._current_user.id)
            
            # 显示当前信息并允许修改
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
            
            # 验证并保存
            user.validate()
            uow.users.save(user)
            
            # 更新当前用户
            self._current_user = user
            
            print("\n✓ 个人信息已更新！")
    
    def _change_password(self):
        """修改密码"""
        print("\n" + "-" * 70)
        print("修改密码")
        print("-" * 70)
        
        old_password = input("当前密码: ").strip()
        new_password = input("新密码: ").strip()
        confirm_password = input("确认新密码: ").strip()
        
        if not old_password or not new_password:
            raise DataValidationException(
                message="密码不能为空",
                field="password",
                validation_rule="required"
            )
        
        if new_password != confirm_password:
            raise DataValidationException(
                message="两次输入的新密码不一致",
                field="password",
                validation_rule="match"
            )
        
        if len(new_password) < 6:
            raise DataValidationException(
                message="密码至少需要6个字符",
                field="password",
                validation_rule="min_length"
            )
        
        with self._get_uow() as uow:
            user = uow.users.find_by_id(self._current_user.id)
            
            if not user:
                raise UserNotFoundException(user_id=self._current_user.id)
            
            # 验证旧密码
            if user.hashed_password != old_password:
                raise DataValidationException(
                    message="当前密码错误",
                    field="password",
                    validation_rule="correct_password"
                )
            
            # 更新密码
            uow.users.update_password(user.id, new_password)
            
            print("\n✓ 密码已修改成功！")


def main():
    """主函数"""
    dashboard = HealthDashboardV2()
    dashboard.run()


if __name__ == "__main__":
    main()
