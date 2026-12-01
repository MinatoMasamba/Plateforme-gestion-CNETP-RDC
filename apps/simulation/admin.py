from django.contrib import admin

from .models import (
    SimulationAction,
    SimulationParticipant,
    SimulationScenario,
    SimulationSession,
)


class SimulationParticipantInline(admin.TabularInline):
    model = SimulationParticipant
    extra = 0


@admin.register(SimulationScenario)
class SimulationScenarioAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'difficulty', 'max_team_size', 'is_active', 'order')
    list_filter = ('difficulty', 'is_active')
    search_fields = ('code', 'title', 'description')
    prepopulated_fields = {'code': ('title',)}


@admin.register(SimulationSession)
class SimulationSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'scenario', 'mode', 'status', 'current_step', 'facilitator', 'created_at')
    list_filter = ('mode', 'status', 'scenario')
    search_fields = ('join_code', 'scenario__title')
    inlines = [SimulationParticipantInline]
    readonly_fields = ('join_code', 'started_at', 'completed_at')


@admin.register(SimulationParticipant)
class SimulationParticipantAdmin(admin.ModelAdmin):
    list_display = ('session', 'user', 'role', 'created_at')
    list_filter = ('role',)


@admin.register(SimulationAction)
class SimulationActionAdmin(admin.ModelAdmin):
    list_display = ('session', 'user', 'action', 'step_index', 'created_at')
    list_filter = ('action',)
    search_fields = ('content',)
