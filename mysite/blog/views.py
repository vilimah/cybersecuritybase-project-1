from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .models import Post
from django.db.models import Q


import json

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = User.objects.create_user(username=username, password=password)
        return redirect('login')
    return render(request, 'blog/register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('post_index')
        return render(request, 'blog/login.html', {'error': "Wrong password or username"})
    return render(request, 'blog/login.html')

def index_view(request):
    return render(request, 'blog/index.html')

@login_required
def logout_view(request):
    logout(request)
    return redirect('index')

@login_required
def post_listed(request):
    posts_own = list(Post.objects.filter(owner=request.user))
    posts_others = list(Post.objects.filter(is_private=False).exclude(owner=request.user))
    posts = posts_own + posts_others
    return render(request, 'blog/post_index.html', {'posts': posts})

@login_required
def post_create(request):
    if request.method == 'POST':
        title = request.POST['title']
        content = request.POST['content']
        is_private = request.POST.get('is_private') == 'on'
        post = Post.objects.create(title=title, content=content, owner=request.user, is_private=is_private)
        return redirect('post_single', id=post.id)
    return render(request, 'blog/post_create.html')

@login_required
def post_single(request, id):
    post = Post.objects.get(id=id)
    return render(request, 'blog/post_single.html', {'post': post})

@login_required
def post_edit(request, id):
    post = Post.objects.get(id=id)

    # FLAW (1) BROKEN ACCESS CONTROL
    # solution:
    #if post.owner != request.user:
    #    return HttpResponseForbidden("No permission to edit post")

    if request.method == 'POST':
        post.title = request.POST['title']
        post.content = request.POST['content']
        post.is_private = request.POST.get('is_private') == 'on'
        post.save()
        return redirect('post_single', id=post.id)
    return render(request, 'blog/post_edit.html', {'post': post})

@login_required
def post_delete(request, id):
    post = Post.objects.get(id=id)

    if post.owner != request.user:
        return HttpResponseForbidden("No permission to remove post")
   
    post.delete()
    return redirect('post_index')

@login_required
def post_search(request):
    search = request.GET.get('q', '')
    if search:
        posts = Post.objects.raw(f"SELECT * FROM blog_post WHERE title LIKE '%{search}%' OR content LIKE '%{search}%'")
        
        # FLAW (3) SQL Injection
        # Solution:
        #from django.db.models import Q
        #posts_own = list(Post.objects.filter(owner=request.user).filter(Q(title__icontains=search) | Q(content__icontains=search)))
        #posts_others = list(Post.objects.filter(is_private=False).filter(Q(title__icontains=search) | Q(content__icontains=search)).exclude(owner=request.user))
        #posts = posts_own + posts_others
        
    else:
        posts = []


    return render(request, 'blog/post_search.html', {'posts': posts, 'search': search})
