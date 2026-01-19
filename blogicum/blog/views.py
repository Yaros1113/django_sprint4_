from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Post, Category, Comment
from .forms import PostForm, CommentForm


def index(request):
    post_list = Post.objects.select_related(
        'category', 'location', 'author'
    ).annotate(
        comment_count=Count('comments')
    ).filter(
        pub_date__lte=timezone.now(),
        is_published=True,
        category__is_published=True
    ).order_by('-pub_date')
    
    paginator = Paginator(post_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'blog/index.html', context)


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )
    
    post_list = Post.objects.select_related(
        'category', 'location', 'author'
    ).annotate(
        comment_count=Count('comments')
    ).filter(
        category=category,
        is_published=True,
        pub_date__lte=timezone.now()
    ).order_by('-pub_date')
    
    paginator = Paginator(post_list, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, 'blog/category.html', context)


def post_detail(request, post_id):
    """Страница отдельного поста"""
    # Пробуем получить пост с фильтрацией для обычных пользователей
    try:
        post = Post.objects.select_related('category', 'location', 'author').get(
            pk=post_id,
            is_published=True,
            category__is_published=True,
            pub_date__lte=timezone.now()
        )
    except Post.DoesNotExist:
        # Если пост не найден с публикационными фильтрами,
        # проверяем, может ли автор видеть неопубликованный пост
        post = get_object_or_404(Post.objects.select_related('category', 'location', 'author'), pk=post_id)
        
        # Проверяем, является ли пользователь автором
        if request.user != post.author:
            # Не автор пытается получить доступ к неопубликованному посту - 404
            from django.http import Http404
            raise Http404("Страница не найдена")
    
    form = CommentForm()
    comments = post.comments.all()
    
    context = {
        'post': post,
        'form': form,
        'comments': comments,
        'comment_count': len(comments)
    }
    return render(request, 'blog/detail.html', context)


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    form = CommentForm(request.POST or None)
    
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)
    
    # Если форма не валидна, показать страницу поста с формой
    return render(request, 'blog/detail.html', {
        'post': post,
        'form': form
    })


class CommentMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Базовый миксин для комментариев"""
    model = Comment
    form_class = CommentForm
    pk_url_kwarg = 'comment_id'
    template_name = 'blog/comment.html'
    
    def test_func(self):
        comment = self.get_object()
        return self.request.user == comment.author
    
    def get_success_url(self):
        return reverse_lazy(
            'blog:post_detail',
            kwargs={'post_id': self.object.post.pk}
        )


class CommentUpdateView(CommentMixin, UpdateView):
    pass


class CommentDeleteView(CommentMixin, DeleteView):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comment'] = self.get_object()
        return context


class PostMixin(LoginRequiredMixin):
    """Базовый миксин для постов"""
    model = Post
    form_class = PostForm
    pk_url_kwarg = 'post_id'
    template_name = 'blog/create.html'


class PostCreateView(PostMixin, CreateView):
    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy(
            'blog:profile',
            kwargs={'username': self.request.user.username}
        )


class PostUpdateView(PostMixin, UserPassesTestMixin, UpdateView):
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author
    
    def handle_no_permission(self):
        """Обработка случаев, когда пользователь не проходит проверку"""
        if not self.request.user.is_authenticated:
            return redirect('login')
        else:
            post = self.get_object()
            return redirect('blog:post_detail', post_id=post.pk)
    
    def get_success_url(self):
        return reverse_lazy(
            'blog:post_detail',
            kwargs={'post_id': self.object.pk}
        )


class PostDeleteView(PostMixin, UserPassesTestMixin, DeleteView):
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = self.get_form()
        return context
    
    def handle_no_permission(self):
        """Обработка случаев, когда пользователь не проходит проверку"""
        if not self.request.user.is_authenticated:
            return redirect('login')
        else:
            post = self.get_object()
            return redirect('blog:post_detail', post_id=post.pk)
    
    def get_success_url(self):
        return reverse_lazy(
            'blog:profile',
            kwargs={'username': self.request.user.username}
        )