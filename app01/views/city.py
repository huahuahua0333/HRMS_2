# ============================================================
# 模块：城市列表（教程示例，FileField + MEDIA）
# 作用：演示 FileField 在数据库存相对路径，真实文件放在 MEDIA_ROOT 下；
#       开发环境通过 re_path + static.serve 暴露 media 访问。
# 路由：/city/list/  /city/add/
# ============================================================
from django.shortcuts import render, redirect

from app01 import models
from app01.utils.bootstrap import BootStrapModelForm


def city_list(request):
    """城市列表（缩略图）"""
    queryset = models.City.objects.all()
    return render(request, 'city_list.html', {'queryset': queryset})


class UpModelForm(BootStrapModelForm):
    bootstrap_exclude_fields = ['img']

    class Meta:
        model = models.City
        fields = "__all__"


def city_add(request):
    """新建城市（复用 upload_form.html 表单模板）"""
    title = "新建城市"

    if request.method == "GET":
        form = UpModelForm()
        return render(request, 'upload_form.html', {"form": form, 'title': title})

    form = UpModelForm(data=request.POST, files=request.FILES)
    if form.is_valid():
        form.save()
        return redirect("/city/list/")
    return render(request, 'upload_form.html', {"form": form, 'title': title})
