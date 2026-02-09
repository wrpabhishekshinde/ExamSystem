from django.contrib import admin
from .models import Exam, Question, Option, Result

class OptionInline(admin.TabularInline):
    model = Option
    extra = 4

class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'exam']
    list_filter = ['exam']
    search_fields = ['text']
    inlines = [OptionInline]

class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1

class ExamAdmin(admin.ModelAdmin):
    list_display = ['title', 'duration_minutes', 'pass_percentage', 'created_at']
    search_fields = ['title']
    inlines = [QuestionInline]

class ResultAdmin(admin.ModelAdmin):
    list_display = ['user', 'exam', 'marks_obtained', 'total_questions', 'percentage', 'taken_at']
    list_filter = ['exam', 'taken_at']
    search_fields = ['user__username', 'exam__title']

admin.site.register(Exam, ExamAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Option)
admin.site.register(Result, ResultAdmin)
