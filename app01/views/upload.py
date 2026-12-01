# ============================================================
# 模块：文件上传（教程示例）
# 作用：演示三种上传方式
#   1. 原始方式：request.FILES 拿文件，chunks() 分块写盘（适合大文件）
#   2. 普通 Form：自己决定文件存哪、数据库存什么路径（Boss.img 为 CharField）
#   3. ModelForm：FileField 自动存到 MEDIA_ROOT/upload_to，数据库只存相对路径
# 路由：/upload/list/  /upload/form/  /upload/modal/form/  /tt/
# ============================================================
import os

from django.conf import settings
from django.shortcuts import render, HttpResponse
from django import forms

from app01 import models
from app01.utils.bootstrap import BootStrapForm, BootStrapModelForm


# ============================================================
# 20.1 原始方式：分块写盘
# ============================================================
def upload_list(request):
    if request.method == "GET":
        return render(request, 'upload_list.html')

    file_object = request.FILES.get("avatar")
    if not file_object:
        return HttpResponse("未选择文件")

    # 写到 media/upload/ 目录，避免在项目根目录散落文件
    upload_dir = os.path.join(settings.MEDIA_ROOT, "upload")
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    media_path = os.path.join(upload_dir, file_object.name)
    with open(media_path, mode='wb') as f:
        for chunk in file_object.chunks():   # 分块读取，不一次性把文件读进内存
            f.write(chunk)

    return HttpResponse(f"上传成功：{file_object.name}")


# ============================================================
# 20.2 普通 Form 上传（配合 Boss 表，手动落盘）
# ============================================================
class UpForm(BootStrapForm):
    bootstrap_exclude_fields = ['img']

    name = forms.CharField(label="姓名")
    age = forms.IntegerField(label="年龄")
    img = forms.FileField(label="头像")


def upload_form(request):
    title = "Form上传"
    if request.method == "GET":
        form = UpForm()
        return render(request, 'upload_form.html', {"form": form, "title": title})

    form = UpForm(data=request.POST, files=request.FILES)
    if form.is_valid():
        image_object = form.cleaned_data.get("img")

        # 文件写到 media/boss/，与数据库中保存的相对路径保持一致
        boss_dir = os.path.join(settings.MEDIA_ROOT, "boss")
        if not os.path.exists(boss_dir):
            os.makedirs(boss_dir)

        media_path = os.path.join(boss_dir, image_object.name)
        with open(media_path, mode='wb') as f:
            for chunk in image_object.chunks():
                f.write(chunk)

        models.Boss.objects.create(
            name=form.cleaned_data['name'],
            age=form.cleaned_data['age'],
            img="boss/" + image_object.name,
        )
        return HttpResponse("上传成功")
    return render(request, 'upload_form.html', {"form": form, "title": title})


# ============================================================
# 20.3 ModelForm 上传（City 表，文件自动保存）
# ============================================================
class UpModelForm(BootStrapModelForm):
    bootstrap_exclude_fields = ['img']

    class Meta:
        model = models.City
        fields = "__all__"


def upload_modal_form(request):
    """上传文件和数据（ModelForm）"""
    title = "ModelForm上传文件"
    if request.method == "GET":
        form = UpModelForm()
        return render(request, 'upload_form.html', {"form": form, 'title': title})

    form = UpModelForm(data=request.POST, files=request.FILES)
    if form.is_valid():
        form.save()      # 文件自动保存到 upload_to 目录，路径写入数据库
        return HttpResponse("成功")
    return render(request, 'upload_form.html', {"form": form, 'title': title})


# ============================================================
# 20.4 头像预览（XX 表，FileReader 本地预览）
# ============================================================
class XXModelForm(BootStrapModelForm):
    class Meta:
        model = models.XX
        fields = "__all__"


def tt(request):
    if request.method == "GET":
        form = XXModelForm()
        return render(request, 'tt.html', {"form": form})

    form = XXModelForm(data=request.POST, files=request.FILES)
    if form.is_valid():
        form.save()
    return render(request, 'tt.html', {"form": form})
