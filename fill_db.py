from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from core.models import Skill, Proposal, Exchange, Review
from datetime import datetime, timedelta
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными'

    def handle(self, *args, **kwargs):
        self.stdout.write('Очистка базы данных...')

        Review.objects.all().delete()
        Exchange.objects.all().delete()
        Proposal.objects.all().delete()
        Skill.objects.all().delete()
        User.objects.exclude(is_superuser=True).delete()
        
        self.stdout.write('Создание пользователей...')

        users_data = [
            {'email': 'anna@test.ru', 'name': 'Анна Петрова', 'skills': ['Python', 'Дизайн']},
            {'email': 'ivan@test.ru', 'name': 'Иван Сидоров', 'skills': ['JavaScript', 'Английский']},
            {'email': 'maria@test.ru', 'name': 'Мария Иванова', 'skills': ['Figma', 'Копирайтинг']},
            {'email': 'dmitry@test.ru', 'name': 'Дмитрий Козлов', 'skills': ['Django', 'SQL']},
            {'email': 'elena@test.ru', 'name': 'Елена Новикова', 'skills': ['Photoshop', 'Маркетинг']},
            {'email': 'alexey@test.ru', 'name': 'Алексей Морозов', 'skills': ['React', 'Node.js']},
            {'email': 'olga@test.ru', 'name': 'Ольга Волкова', 'skills': ['SEO', 'Аналитика']},
            {'email': 'sergey@test.ru', 'name': 'Сергей Лебедев', 'skills': ['Java', 'Spring']},
        ]
        
        users = []
        for user_data in users_data:
            user = User.objects.create_user(
                email=user_data['email'],
                username=user_data['email'],
                password='1111',
                full_name=user_data['name'],
                rating=round(random.uniform(3.5, 5.0), 2)
            )
            users.append(user)
            self.stdout.write(f'✓ Создан пользователь: {user_data["name"]} ({user_data["email"]})')
        
        self.stdout.write('\nСоздание навыков...')

        skills_dict = {}
        for user in users:
            user_skills_data = next((u for u in users_data if u['email'] == user.email), None)
            if user_skills_data:
                for skill_name in user_skills_data['skills']:
                    skill = Skill.objects.create(
                        author=user,
                        name=skill_name,
                        category=random.choice(['Программирование', 'Дизайн', 'Маркетинг', 'Языки', 'Аналитика']),
                        level=random.randint(3, 5),
                        description=f'Опыт работы с {skill_name} более 2 лет'
                    )
                    skills_dict[(user.id, skill_name)] = skill
                    self.stdout.write(f'✓ Навык: {skill_name} ({user.full_name})')
        
        self.stdout.write('\nСоздание предложений...')

        proposals_data = [
            {'offered': 'Python', 'wanted': 'JavaScript', 'format': 'Онлайн', 'user_idx': 0},
            {'offered': 'Дизайн', 'wanted': 'Figma', 'format': 'Офлайн', 'user_idx': 0},
            {'offered': 'JavaScript', 'wanted': 'Python', 'format': 'Онлайн', 'user_idx': 1},
            {'offered': 'Английский', 'wanted': 'Копирайтинг', 'format': 'Онлайн', 'user_idx': 1},
            {'offered': 'Django', 'wanted': 'React', 'format': 'Онлайн', 'user_idx': 3},
            {'offered': 'SQL', 'wanted': 'Java', 'format': 'Офлайн', 'user_idx': 3},
            {'offered': 'Photoshop', 'wanted': 'SEO', 'format': 'Онлайн', 'user_idx': 4},
            {'offered': 'React', 'wanted': 'Django', 'format': 'Онлайн', 'user_idx': 5},
        ]
        
        for prop_data in proposals_data:
            user = users[prop_data['user_idx']]
            offered_skill = Skill.objects.filter(author=user, name=prop_data['offered']).first()
            wanted_skill = Skill.objects.filter(name=prop_data['wanted']).exclude(author=user).first()
            
            if offered_skill and wanted_skill:
                proposal = Proposal.objects.create(
                    author=user,
                    skill_offered=offered_skill,
                    skill_wanted=wanted_skill,
                    format=prop_data['format'],
                    deadlines='Гибкий график',
                    description=f'Ищу обмен: {prop_data["offered"]} на {prop_data["wanted"]}'
                )
                self.stdout.write(f'✓ Предложение: {proposal}')
        
        self.stdout.write('\nСоздание обменов...')
 
        exchanges_data = [
            {'user1_idx': 0, 'user2_idx': 1, 'skill1': 'Python', 'skill2': 'JavaScript'},
            {'user1_idx': 2, 'user2_idx': 4, 'skill1': 'Figma', 'skill2': 'Photoshop'},
            {'user1_idx': 3, 'user2_idx': 5, 'skill1': 'Django', 'skill2': 'React'},
        ]
        
        for ex_data in exchanges_data:
            user1 = users[ex_data['user1_idx']]
            user2 = users[ex_data['user2_idx']]
            skill1 = Skill.objects.filter(author=user1, name=ex_data['skill1']).first()
            skill2 = Skill.objects.filter(author=user2, name=ex_data['skill2']).first()
            
            if skill1 and skill2:
                exchange = Exchange.objects.create(
                    user1=user1,
                    user2=user2,
                    skill1=skill1,
                    skill2=skill2,
                    status='completed',
                    created_at=datetime.now() - timedelta(days=random.randint(10, 30)),
                    completed_at=datetime.now() - timedelta(days=random.randint(1, 10))
                )
                self.stdout.write(f'✓ Обмен: {user1.full_name} ↔ {user2.full_name}')

                Review.objects.create(
                    exchange=exchange,
                    author=user1,
                    rating=random.randint(4, 5),
                    comment=f'Отличный обмен! {user2.full_name} очень терпеливый учитель.'
                )
                Review.objects.create(
                    exchange=exchange,
                    author=user2,
                    rating=random.randint(4, 5),
                    comment=f'Рекомендую! {user1.full_name} быстро объясняет материал.'
                )
                self.stdout.write('  ✓ Добавлены отзывы')
        
        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.SUCCESS('✓ База данных успешно заполнена!'))
        self.stdout.write(self.style.SUCCESS(f'Создано пользователей: {len(users)}'))
        self.stdout.write(self.style.SUCCESS(f'Создано навыков: {Skill.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'Создано предложений: {Proposal.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'Создано обменов: {Exchange.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'Создано отзывов: {Review.objects.count()}'))
        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.WARNING('Логин: email пользователей (anna@test.ru, ivan@test.ru и т.д.)'))
        self.stdout.write(self.style.WARNING('Пароль: 1111'))