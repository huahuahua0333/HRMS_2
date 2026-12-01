# ============================================================
# 模块：订单管理（教程示例）
# 作用：演示 ModelForm 排除字段、Ajax 增删改查、后端生成订单号、绑定当前登录人
# 路由：/order/list/  /order/add/  /order/delete/  /order/detail/  /order/edit/
# ============================================================
import random
from datetime import datetime

from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from app01 import models
from app01.utils.bootstrap import BootStrapModelForm
from app01.utils.pagination import Pagination


class OrderModelForm(BootStrapModelForm):
    class Meta:
        model = models.Order
        exclude = ["oid", "admin"]      # 订单号、管理员由后端生成/绑定，不让用户填写


def order_list(request):
    """订单列表（分页）"""
    queryset = models.Order.objects.all().order_by('-id')
    page_object = Pagination(request, queryset)
    form = OrderModelForm()

    context = {
        'form': form,
        "queryset": page_object.page_queryset,   # 分完页的数据
        "page_string": page_object.html(),      # 页码 HTML
    }
    return render(request, 'order_list.html', context)


@csrf_exempt
def order_add(request):
    """新建订单（Ajax 请求）"""
    form = OrderModelForm(data=request.POST)
    if form.is_valid():
        # 订单号：时间戳 + 4 位随机数，保证唯一
        form.instance.oid = datetime.now().strftime("%Y%m%d%H%M%S") + str(random.randint(1000, 9999))
        # 管理员：取当前登录用户（session 中已写入 id）
        form.instance.admin_id = request.session["info"]["id"]
        form.save()
        return JsonResponse({"status": True})
    return JsonResponse({"status": False, 'error': form.errors})


def order_delete(request):
    """删除订单（Ajax）"""
    uid = request.GET.get('uid')
    exists = models.Order.objects.filter(id=uid).exists()
    if not exists:
        return JsonResponse({"status": False, 'error': "删除失败，数据不存在。"})

    models.Order.objects.filter(id=uid).delete()
    return JsonResponse({"status": True})


def order_detail(request):
    """根据 ID 获取订单详情（Ajax 回填弹窗）"""
    uid = request.GET.get("uid")
    row_dict = models.Order.objects.filter(id=uid).values("title", 'price', 'status').first()
    if not row_dict:
        return JsonResponse({"status": False, 'error': "数据不存在。"})

    return JsonResponse({"status": True, "data": row_dict})


@csrf_exempt
def order_edit(request):
    """编辑订单（Ajax）"""
    uid = request.GET.get("uid")
    row_object = models.Order.objects.filter(id=uid).first()
    if not row_object:
        return JsonResponse({"status": False, 'tips': "数据不存在，请刷新重试。"})

    form = OrderModelForm(data=request.POST, instance=row_object)
    if form.is_valid():
        form.save()
        return JsonResponse({"status": True})

    return JsonResponse({"status": False, 'error': form.errors})
