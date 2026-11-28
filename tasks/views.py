from django.shortcuts import render, redirect
from django.utils import timezone
from django.db.models import Q
from django.contrib import messages
from .models import Task


def home(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        priority = request.POST.get('priority', 'Medium')
        due_date = request.POST.get('due_date') or None

        if title:
            Task.objects.create(
                title=title,
                description=description,
                priority=priority,
                due_date=due_date
            )

            messages.success(request, 'Task added successfully!')

        return redirect('home')

    filter_option = request.GET.get('filter', 'all')
    search_query = request.GET.get('search', '')
    sort_option = request.GET.get('sort', 'newest')

    total_tasks = Task.objects.count()
    completed_tasks = Task.objects.filter(completed=True).count()
    pending_tasks = Task.objects.filter(completed=False).count()

    tasks = Task.objects.all()

    # Search
    if search_query:
        tasks = tasks.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # Filter
    if filter_option == 'pending':
        tasks = tasks.filter(completed=False)

    elif filter_option == 'completed':
        tasks = tasks.filter(completed=True)

    elif filter_option == 'high':
        tasks = tasks.filter(priority='High')

    elif filter_option == 'medium':
        tasks = tasks.filter(priority='Medium')

    elif filter_option == 'low':
        tasks = tasks.filter(priority='Low')

    # Sort
    if sort_option == 'oldest':
        tasks = tasks.order_by('created_at')

    elif sort_option == 'due_date':
        tasks = tasks.order_by('due_date', '-created_at')

    elif sort_option == 'priority':
        tasks = tasks.order_by('priority', '-created_at')

    else:
        tasks = tasks.order_by('-created_at')

    context = {
        'tasks': tasks,
        'filter_option': filter_option,
        'search_query': search_query,
        'sort_option': sort_option,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'today': timezone.localdate(),
    }

    return render(request, 'tasks/home.html', context)


def delete_task(request, task_id):
    task = Task.objects.get(id=task_id)
    task.delete()

    messages.success(request, 'Task deleted successfully!')

    return redirect('home')


def complete_task(request, task_id):
    task = Task.objects.get(id=task_id)
    task.completed = True
    task.save()

    messages.success(request, 'Task completed successfully!')

    return redirect('home')


def edit_task(request, task_id):
    task = Task.objects.get(id=task_id)

    if request.method == 'POST':
        task.title = request.POST.get('title')
        task.description = request.POST.get('description', '')
        task.priority = request.POST.get('priority', 'Medium')
        task.due_date = request.POST.get('due_date') or None
        task.save()

        messages.success(request, 'Task updated successfully!')

        return redirect('home')

    return render(request, 'tasks/edit_task.html', {'task': task})