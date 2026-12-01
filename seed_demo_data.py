# ============================================================
# 演示数据种子脚本（幂等，可重复执行）
# 用法：python seed_demo_data.py
# 说明：
#   - 按业务键（部门名 / 手机号 / 标题）去重，重复运行不会产生重复数据；
#   - 密码统一使用系统约定的 MD5 摘要，演示账号初始密码为 123456；
#   - 仅用于本地与演示环境填充数据，生产环境请勿直接运行。
# ============================================================
import os
import hashlib
from datetime import date

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ems.settings")

import django
django.setup()

from app01 import models


def md5(pwd: str) -> str:
    obj = hashlib.md5()
    obj.update(pwd.encode("utf-8"))
    return obj.hexdigest()


# ------------------------------------------------------------
# 1. 清理明显的无意义测试数据
# ------------------------------------------------------------
junk_task_titles = {"睡觉", "吃法", "111", "困"}
junk_notice_titles = {"1111", "明天放假"}

deleted_tasks = models.Task.objects.filter(title__in=junk_task_titles).delete()[0]
deleted_notices = models.Notice.objects.filter(title__in=junk_notice_titles).delete()[0]
print(f"清理测试任务 {deleted_tasks} 条，测试公告 {deleted_notices} 条")

# ------------------------------------------------------------
# 2. 确保部门齐全（按部门名去重）
# ------------------------------------------------------------
dept_names = ["技术部", "市场部", "财务部", "人事部", "运营部", "客服部", "产品部"]
depart_map = {}
for name in dept_names:
    obj, _ = models.Department.objects.get_or_create(title=name)
    depart_map[name] = obj

# ------------------------------------------------------------
# 3. 补充员工（按手机号唯一去重）
# ------------------------------------------------------------
# 姓名, 性别(1男/2女), 年龄, 手机号, 部门, 入职日期, 账户余额, 基本工资(用于薪资参考)
employee_seed = [
    ("林悦", 2, 24, "13700000001", "客服部", date(2025, 3, 10), 3200.00, 5200),
    ("黄浩", 1, 27, "13700000002", "客服部", date(2025, 5, 16), 2800.00, 5000),
    ("徐静", 2, 26, "13700000003", "客服部", date(2025, 8, 1), 3000.00, 5300),
    ("陈默", 1, 29, "13700000004", "产品部", date(2024, 11, 20), 5600.00, 8000),
    ("刘畅", 2, 28, "13700000005", "产品部", date(2025, 2, 14), 5200.00, 7500),
]

employee_map = {}
for name, gender, age, mobile, dept_name, join_date, account, _base in employee_seed:
    obj, created = models.UserInfo.objects.get_or_create(
        mobile=mobile,
        defaults={
            "name": name,
            "password": md5("123456"),
            "age": age,
            "account": account,
            "create_time": join_date,
            "gender": gender,
            "depart": depart_map[dept_name],
        },
    )
    employee_map[name] = obj
    if created:
        print(f"新增员工：{name}（{dept_name}）")

# ------------------------------------------------------------
# 4. 补充规范任务（按标题去重），覆盖各级别与状态
#    级别：1紧急 2重要 3普通；状态：1待完成 2待审批 3已完成 4已退回 5已归档
# ------------------------------------------------------------
task_seed = [
    ("完成新版官网首页改版", 1, "梳理首页信息架构，完成视觉稿切图与前端联调，确保移动端适配。", "张伟", 1),
    ("整理三季度部门工作总结", 2, "汇总三季度部门关键指标、重点项目进展与问题风险，形成书面总结。", "李娜", 2),
    ("更新员工通讯录与紧急联系人", 3, "核对全员手机号、部门与紧急联系人，更新后台通讯录并同步公告。", "赵六", 3),
    ("策划客户回访与满意度跟进方案", 2, "制定回访话术、回访周期与满意度问卷，输出可落地的跟进计划。", "林悦", 1),
    ("修复线上反馈的登录异常问题", 1, "复现登录偶发失败问题，定位会话与校验环节并提交修复版本。", "王强", 4),
    ("整理产品需求文档评审记录", 3, "归档历次评审会议纪要、需求变更与结论，形成产品需求基线文档。", "陈默", 5),
]

for title, level, detail, owner_name, status in task_seed:
    owner = employee_map.get(owner_name) or models.UserInfo.objects.filter(name=owner_name).first()
    if not owner:
        continue
    if not models.Task.objects.filter(title=title).exists():
        models.Task.objects.create(level=level, title=title, detail=detail, owner=owner, status=status)
        print(f"新增任务：{title}（{owner.name}）")

# ------------------------------------------------------------
# 5. 补充规范公告（按标题去重），发布人取超级管理员 admin
# ------------------------------------------------------------
admin_obj = models.Admin.objects.filter(username="admin").first()
notice_seed = [
    ("关于规范上下班打卡时间的通知",
     "全体员工应于工作日 09:00 前完成上班打卡，18:00 后完成下班打卡；因公外出或请假需提前在系统中登记，迟到、早退与缺勤按考勤制度处理。",
     False),
    ("年度优秀员工评选方案公示",
     "本年度优秀员工评选面向全体正式员工，依据绩效考核、团队协作与突出贡献综合评定，候选人由各部门推荐，结果经公示后在年会上表彰。",
     True),
    ("办公区域设备领用与归还须知",
     "领用电脑、显示器、办公外设需在系统登记；离职或岗位调整时应将设备完好归还行政部，如有损坏或遗失按公司资产管理制度处理。",
     False),
]

for title, content, is_top in notice_seed:
    if not models.Notice.objects.filter(title=title).exists() and admin_obj:
        models.Notice.objects.create(title=title, content=content, publisher=admin_obj, is_top=is_top)
        print(f"新增公告：{title}")

# ------------------------------------------------------------
# 6. 为新员工补 2026-10 薪资（实发 = 基本 + 奖金 - 扣款，按员工+月份去重）
# ------------------------------------------------------------
salary_seed = [
    ("林悦", 5200, 800, 200),
    ("黄浩", 5000, 600, 150),
    ("徐静", 5300, 900, 0),
    ("陈默", 8000, 2000, 300),
    ("刘畅", 7500, 1500, 200),
]
month = "2026-10"
for name, base, bonus, deduction in salary_seed:
    emp = employee_map.get(name)
    if not emp:
        continue
    if not models.Salary.objects.filter(employee=emp, month=month).exists():
        models.Salary.objects.create(
            employee=emp, month=month, base=base, bonus=bonus,
            deduction=deduction, total=base + bonus - deduction,
        )
        print(f"新增薪资：{name} {month}")

# ------------------------------------------------------------
# 7. 为新员工补最近工作日考勤（按时 / 迟到，按员工+日期去重）
# ------------------------------------------------------------
attendance_seed = [
    ("林悦", date(2026, 10, 30), "08:55:00", "18:05:00", 1),
    ("林悦", date(2026, 10, 31), "09:10:00", "18:02:00", 2),
    ("黄浩", date(2026, 10, 30), "08:58:00", "18:00:00", 1),
    ("黄浩", date(2026, 10, 31), "08:57:00", "18:04:00", 1),
    ("徐静", date(2026, 10, 30), "08:52:00", "18:06:00", 1),
    ("徐静", date(2026, 10, 31), "09:05:00", "18:01:00", 2),
    ("陈默", date(2026, 10, 30), "08:50:00", "18:10:00", 1),
    ("陈默", date(2026, 10, 31), "08:49:00", "18:08:00", 1),
    ("刘畅", date(2026, 10, 30), "08:56:00", "18:03:00", 1),
    ("刘畅", date(2026, 10, 31), "08:54:00", "18:07:00", 1),
]
for name, d, cin, cout, status in attendance_seed:
    emp = employee_map.get(name)
    if not emp:
        continue
    if not models.Attendance.objects.filter(employee=emp, date=d).exists():
        models.Attendance.objects.create(employee=emp, date=d, clock_in=cin, clock_out=cout, status=status)

print("演示数据写入完成。")

# 汇总当前数据量
for m in [models.Department, models.UserInfo, models.Admin, models.Role,
          models.Attendance, models.Salary, models.Notice, models.Task, models.Policy]:
    print(f"{m.__name__}: {m.objects.count()}")
