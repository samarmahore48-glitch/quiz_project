from django.contrib import admin
from .models import Category, Quiz, Question, Option, Attempt, Answer


# ✅ Inline options inside Question
class OptionInline(admin.TabularInline):
    model = Option
    extra = 2
    max_num = 4


# ✅ Question Admin
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'quiz')
    search_fields = ('text',)
    list_filter = ('quiz',)
    inlines = [OptionInline]


# ✅ Quiz Admin
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'created_at')
    list_filter = ('category',)
    search_fields = ('title',)
    ordering = ('-created_at',)


# ✅ Attempt Admin (ONLY ONE)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz', 'score', 'total', 'completed_at')
    list_filter = ('quiz', 'user')
    search_fields = ('user__username', 'quiz__title')
    ordering = ('-completed_at',)


# ✅ Answer Admin
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('attempt', 'question', 'selected_option')
    list_filter = ('attempt',)


# ✅ Register Models
admin.site.register(Category)
admin.site.register(Quiz, QuizAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Option)  # ✅ important
admin.site.register(Attempt, AttemptAdmin)
admin.site.register(Answer, AnswerAdmin)