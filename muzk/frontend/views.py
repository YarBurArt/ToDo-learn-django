from django.shortcuts import redirect, render


def index(request):
    return render(request, 'frontend/index.html')


def frnt(request):
    return redirect('todo')