from django.shortcuts import render, redirect
from django.contrib.auth import logout
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_protect

def home(request):
    return render(request, "home.html")

@login_required
@require_POST
@csrf_protect
def custom_logout(request):
    """
    カスタムログアウトビュー
    POSTメソッドでログアウトを実行し、メッセージを表示
    """
    username = request.user.username
    logout(request)
    messages.success(request, f"{username}さん、ログアウトしました。")
    return redirect('home')
