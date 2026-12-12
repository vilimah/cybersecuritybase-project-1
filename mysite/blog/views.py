from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import make_password
from django_ratelimit.decorators import ratelimit
from .models import Post
from django.db.models import Q
import re
import hashlib
import logging

logger = logging.getLogger(__name__)


import json

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            return render(request, 'blog/register.html', {'error': "Username already exists"})

        hash_password = hashlib.md5(password.encode()).hexdigest()
        # FLAW(5) Security logging and monitoring failures
        # Solution: (remove the next line completely or leave just the username)

        log = {'username': username, 'password': password, 'hash': hash_password}

        # FLAW(4) Identification and Authentication failures
        # Solution 1 (password validation):
        
        #if len(password) < 12:
            #return  render(request, 'blog/register.html', {'error': 'Password must be at least 12 characters long'})
        #if not re.search(r'[A-Z]', password):
            #return  render(request, 'blog/register.html', {'error': 'Password must include uppercase letter'})
        #if not re.search(r'[0-9]', password):
            #return  render(request, 'blog/register.html', {'error': 'Password must include number'})
        #if not re.search(r'[!"#$%&()*+,-./:;<=>?@[\]^_`{|}~]', password):
            #return  render(request, 'blog/register.html', {'error': 'Password must include special character'})

        # FLAW(2) Cryptographic failures
        # Solution 1.1: (replace "user" with the following line of code and continue with Solution 1.2)
        #user = User.objects.create_user(username=username, password=password)
        user = User.objects.create(username=username, password=make_password(password, hasher='md5'))
        request.session['logs_register'] = log
        return redirect('login')
    return render(request, 'blog/register.html')

# FLAW(4) Identification and Authentication failures
# Solution 2 (rate limiting):
#@ratelimit(key='post:username', rate='5/m', method=['GET','POST'], block=False)
def login_view(request):

    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        limited = getattr(request, 'limited', False)
        if limited:
            return render(request, 'blog/login.html', {'error': 'Too many login attempts. Try again in 1 minutes'})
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
        #posts_own = list(Post.objects.filter(owner=request.user).filter(Q(title__icontains=search) | Q(content__icontains=search)))
        #posts_others = list(Post.objects.filter(is_private=False).filter(Q(title__icontains=search) | Q(content__icontains=search)).exclude(owner=request.user))
        #posts = posts_own + posts_others
        
    else:
        posts = []


    return render(request, 'blog/post_search.html', {'posts': posts, 'search': search})
