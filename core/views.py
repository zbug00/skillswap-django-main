from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.db.models import Avg
from .models import *
from .forms import *
from django.db import models
from django.urls import reverse_lazy
from django.utils import timezone

@login_required
def complete_exchange(request, exchange_id):
    exchange = get_object_or_404(Exchange, id=exchange_id)

    if request.user not in (exchange.user1, exchange.user2):
        messages.error(request, "У вас нет прав для управления этим обменом.")
        return redirect('exchanges_list')
        
    if exchange.status != 'активен':
        messages.warning(request, "Обмен уже изменён или завершён.")
        return redirect('exchange_detail', exchange_id=exchange.id)

    exchange.status = 'завершён'
    exchange.end_date = timezone.now()
    exchange.save()
    
    messages.success(request, "Обмен успешно завершён! Оставьте отзыв партнёру.")
    return redirect('exchange_detail', exchange_id=exchange.id)


@login_required
def cancel_exchange(request, exchange_id):
    exchange = get_object_or_404(Exchange, id=exchange_id)
    
    if request.user not in (exchange.user1, exchange.user2):
        messages.error(request, "У вас нет прав для управления этим обменом.")
        return redirect('exchanges_list')
        
    if exchange.status != 'активен':
        messages.warning(request, "Обмен уже изменён или завершён.")
        return redirect('exchange_detail', exchange_id=exchange.id)

    exchange.status = 'отклонён'
    exchange.save()
    
    messages.warning(request, " Обмен отменён.")
    return redirect('exchange_detail', exchange_id=exchange.id)

class CustomLoginView(LoginView):
    template_name = 'login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy('profile')

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация прошла успешно! Добро пожаловать в SkillSwap!")
            return redirect('profile')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


@login_required
def exchange_detail_view(request, exchange_id):
    exchange = get_object_or_404(Exchange, id=exchange_id)

    if exchange.user1 != request.user and exchange.user2 != request.user:
        return redirect('exchanges_list')

    exchange_messages = Message.objects.filter(exchange=exchange).order_by('sent_at')
    user_has_reviewed = Review.objects.filter(exchange=exchange, reviewer=request.user).exists()
    
    return render(request, 'exchange_detail.html', {
        'exchange': exchange,
        'exchange_messages': exchange_messages,
        'user_has_reviewed': user_has_reviewed,
    })

@login_required
def review_create_view(request, exchange_id):
    exchange = get_object_or_404(Exchange, id=exchange_id)

    partner = exchange.user2 if request.user == exchange.user1 else exchange.user1

    if partner == request.user:
        messages.error(request, "Нельзя оставить отзыв самому себе.")
        return redirect('exchanges_list')
        
    if exchange.status != 'завершён':
        messages.error(request, "Отзыв можно оставить только после завершения обмена.")
        return redirect('exchange_detail', exchange_id=exchange.id)

    if Review.objects.filter(exchange=exchange, reviewer=request.user).exists():
        messages.warning(request, "Вы уже оставляли отзыв для этого обмена.")
        return redirect('exchange_detail', exchange_id=exchange.id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.reviewer = request.user
            review.reviewed_user = partner
            review.exchange = exchange
            review.save()

            recalculate_user_rating(partner)
            
            messages.success(request, "Спасибо за отзыв!")
            return redirect('exchange_detail', exchange_id=exchange.id)
    else:
        form = ReviewForm()

    return render(request, 'review_create.html', {
        'form': form,
        'partner': partner,
        'exchange': exchange,
    })

def recalculate_user_rating(user):
    avg = Review.objects.filter(reviewed_user=user).aggregate(Avg('rating'))['rating__avg']
    if avg is not None:
        user.rating = round(avg, 2)
    else:
        user.rating = 0.00
    user.save()

@login_required
def send_message(request, exchange_id):
    if request.method == 'POST':
        exchange = get_object_or_404(Exchange, id=exchange_id)
        text = request.POST.get('text', '').strip()

        if request.user not in (exchange.user1, exchange.user2):
            messages.error(request, "Вы не участник этого обмена.")
            return redirect('exchange_detail', exchange_id=exchange.id)

        if exchange.status != 'активен':
            messages.error(request, "Переписка доступна только в активных обменах.")
            return redirect('exchange_detail', exchange_id=exchange.id)

        if text:
            receiver = exchange.user2 if request.user == exchange.user1 else exchange.user1
            Message.objects.create(
                exchange=exchange,
                sender=request.user,
                receiver=receiver,
                text=text
            )
            messages.success(request, "Сообщение отправлено.")

    return redirect('exchange_detail', exchange_id=exchange_id)

@login_required
def exchange_create_from_proposal(request, proposal_id):
    proposal = get_object_or_404(Proposal, id=proposal_id)

    if proposal.user == request.user:
        messages.error(request, "Вы не можете откликнуться на своё собственное предложение.")
        return redirect('proposals_list')
    
    exchange = Exchange.objects.create(
        user1=proposal.user,          
        user2=request.user,          
        proposal=proposal,
        status='активен',
        format=proposal.format,
    )

    messages.success(request, f"Вы успешно откликнулись на предложение от {proposal.user.full_name}. Обмен создан.")
    return redirect('exchanges_list')

@login_required
def proposal_create_view(request):
    if request.method == 'POST':
        form = ProposalForm(request.POST, user=request.user)
        if form.is_valid():
            proposal = form.save(commit=False)
            proposal.user = request.user
            proposal.save()
            messages.success(request, 'Предложение успешно создано!')
            return redirect('proposals_list')
    else:
        form = ProposalForm(user=request.user)

    return render(request, 'proposal_create.html', {'form': form})

@login_required
def profile_view(request):
    user = request.user
    user_skills = user.user_skills.select_related('skill__category').all()
    user_proposals = Proposal.objects.filter(user=user).select_related('skill_offered', 'skill_wanted')
    user_exchanges = Exchange.objects.filter(
        models.Q(user1=user) | models.Q(user2=user)
    ).select_related('user1', 'user2', 'proposal', 'request')

    context = {
        'user': user,
        'user_skills': user_skills,
        'user_proposals': user_proposals,
        'user_exchanges': user_exchanges,
    }
    return render(request, 'profile.html', context)

def proposals_list_view(request):
    proposals = Proposal.objects.select_related('user', 'skill_offered', 'skill_wanted').all()
    return render(request, 'proposals_list.html', {'proposals': proposals})

def skills_list_view(request):
    skills = Skill.objects.select_related('category').all()
    return render(request, 'skills_list.html', {'skills': skills})

@login_required
def skill_create_view(request):
    if request.method == 'POST':
        form = SkillForm(request.POST)
        if form.is_valid():
            skill = form.save()
            UserSkill.objects.get_or_create(user=request.user, skill=skill)
            messages.success(request, f'Навык "{skill.name}" успешно добавлен и привязан к вашему профилю!')
            return redirect('profile')
    else:
        form = SkillForm()
    
    return render(request, 'skill_create.html', {'form': form})

def home_view(request):
    categories = Category.objects.all()
    context = {
        "slides": [
            {
                "title": "asdsad",
                "text": "asdsad123",
                "sub_text": "asdsad213",
            },
        ],
        "categories": categories
    }
    return render(request, 'home.html', context=context)

@login_required
def exchanges_list_view(request):
    user = request.user
    exchanges = Exchange.objects.filter(
        models.Q(user1=user) | models.Q(user2=user)
    ).select_related(
        'user1', 'user2', 'proposal', 'request'
    ).order_by('-created_at')

    context = {
        'exchanges': exchanges,
    }
    return render(request, 'exchanges_list.html', context)

def about_view(request):
    return render(request, 'about.html')

def contacts_view(request):
    return render(request, 'contacts.html')