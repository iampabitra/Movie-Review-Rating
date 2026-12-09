from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from .models import Movie, Review

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = (
        'poster_preview',
        'title',
        'category_badge',
        'content_type_badge',
        'release_year',
        'genre',
        'cinema_votes',
        'perfect_votes',
        'ok_votes',
        'why_votes',
        'skip_votes',
        'total_votes_display',
        'dominant_verdict_display',
        'created_at'
    )
    list_filter = ('category', 'content_type', 'release_year', 'created_at')
    search_fields = ('title', 'director', 'cast', 'genre', 'synopsis')
    list_per_page = 50
    readonly_fields = ('poster_preview_large', 'created_at', 'updated_at', 'total_votes_display')
    
    fieldsets = (
        ('Basic Movie Information', {
            'fields': ('title', 'category', 'content_type', 'release_year', 'genre')
        }),
        ('Crew & Plot', {
            'fields': ('director', 'cast', 'synopsis')
        }),
        ('Poster & Media Banner/Trailer', {
            'description': 'Upload a poster file or image URL, backdrop banner URL, and YouTube trailer link.',
            'fields': ('poster', 'poster_url', 'backdrop_url', 'trailer_url', 'poster_preview_large')
        }),
        ('User Verdicts & Voting Stats', {
            'description': 'Counters for the 5 audience verdict options.',
            'fields': (
                'peak_cinema_count',
                'perfect_count',
                'its_alright_count',
                'why_count',
                'skip_skip_skip_count',
                'total_votes_display'
            )
        }),
        ('System Timestamps', {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at')
        })
    )

    def poster_preview(self, obj):
        url = obj.get_poster_url()
        return format_html(
            '<img src="{}" style="width: 48px; height: 68px; object-fit: cover; border-radius: 4px; box-shadow: 0 1px 3px rgba(0,0,0,0.2);" />',
            url
        )
    poster_preview.short_description = 'Poster'

    def poster_preview_large(self, obj):
        if not obj.pk:
            return "Save movie first to see preview."
        url = obj.get_poster_url()
        return format_html(
            '<div style="text-align: left;"><img src="{}" style="max-width: 200px; max-height: 280px; object-fit: cover; border-radius: 8px; border: 1px solid #ddd;" /><br><span style="font-size: 11px; color: #666;">Current Poster</span></div>',
            url
        )
    poster_preview_large.short_description = 'Poster Preview'

    def category_badge(self, obj):
        colors = {
            'hindi': '#e50914',
            'telugu': '#ff7849',
            'tamil': '#13ce66',
            'bengali': '#9b59b6',
            'kannada': '#f39c12',
            'malayalam': '#00bcd4',
            'punjabi': '#e91e63'
        }
        color = colors.get(obj.category, '#607d8b')
        return format_html(
            '<span style="background-color: {}; color: #fff; padding: 3px 8px; border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase;">{}</span>',
            color,
            obj.get_category_display()
        )
    category_badge.short_description = 'Category / Language'

    def content_type_badge(self, obj):
        is_series = obj.content_type == 'series'
        bg = '#7c3aed' if is_series else '#334155'
        return format_html(
            '<span style="background-color: {}; color: #fff; padding: 2px 7px; border-radius: 4px; font-size: 10px; font-weight: 700; text-transform: uppercase;">{}</span>',
            bg,
            obj.get_content_type_display()
        )
    content_type_badge.short_description = 'Format'

    def cinema_votes(self, obj):
        return format_html('<span style="color: #ef4444; font-weight: bold;">{}</span>', obj.peak_cinema_count)
    cinema_votes.short_description = 'Peak Cinema'

    def perfect_votes(self, obj):
        return format_html('<span style="color: #8b5cf6; font-weight: bold;">{}</span>', obj.perfect_count)
    perfect_votes.short_description = 'perfect'

    def ok_votes(self, obj):
        return format_html('<span style="color: #f59e0b; font-weight: bold;">{}</span>', obj.its_alright_count)
    ok_votes.short_description = 'Its Alright'

    def why_votes(self, obj):
        return format_html('<span style="color: #fb923c; font-weight: bold;">{}</span>', obj.why_count)
    why_votes.short_description = 'Why ??'

    def skip_votes(self, obj):
        return format_html('<span style="color: #64748b; font-weight: bold;">{}</span>', obj.skip_skip_skip_count)
    skip_votes.short_description = 'Skip Skip Skip'

    def total_votes_display(self, obj):
        return obj.total_votes
    total_votes_display.short_description = 'Total Votes'

    def dominant_verdict_display(self, obj):
        dom = obj.dominant_verdict
        if not dom:
            return mark_safe('<span style="color: #888;">No votes yet</span>')
        badges = {
            'peak_cinema': ('#fee2e2', '#dc2626', 'Peak Cinema'),
            'perfect': ('#ede9fe', '#7c3aed', 'perfect'),
            'its_alright': ('#fef3c7', '#d97706', 'Its Alright'),
            'why': ('#ffedd5', '#ea580c', 'Why ??'),
            'skip_skip_skip': ('#f1f5f9', '#475569', 'Skip Skip Skip'),
            # Legacy fallbacks
            'cinema': ('#fee2e2', '#dc2626', 'Peak Cinema'),
            'ok_good': ('#fef3c7', '#d97706', 'Its Alright'),
            'skip_it': ('#f1f5f9', '#475569', 'Skip Skip Skip'),
        }
        bg, text, label = badges.get(dom['key'], ('#eee', '#333', dom['label']))
        return format_html(
            '<span style="background:{}; color:{}; padding: 3px 8px; border-radius: 6px; font-weight: 600; font-size: 12px;">{}</span>',
            bg, text, label
        )
    dominant_verdict_display.short_description = 'Top Verdict'


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user_name', 'movie', 'verdict_tag', 'comment_snippet', 'created_at')
    list_filter = ('verdict', 'created_at', 'movie__category')
    search_fields = ('user_name', 'comment', 'movie__title')
    list_per_page = 25

    def verdict_tag(self, obj):
        badges = {
            'peak_cinema': ('#dc2626', 'Peak Cinema'),
            'perfect': ('#7c3aed', 'perfect'),
            'its_alright': ('#d97706', 'Its Alright'),
            'why': ('#ea580c', 'Why ??'),
            'skip_skip_skip': ('#475569', 'Skip Skip Skip'),
            # Legacy fallbacks
            'cinema': ('#dc2626', 'Peak Cinema'),
            'ok_good': ('#d97706', 'Its Alright'),
            'skip_it': ('#475569', 'Skip Skip Skip'),
        }
        color, label = badges.get(obj.verdict, ('#666', obj.get_verdict_display_clean()))
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, label
        )
    verdict_tag.short_description = 'Verdict Given'

    def comment_snippet(self, obj):
        if not obj.comment:
            return mark_safe('<span style="color: #999; font-style: italic;">(No text review)</span>')
        return (obj.comment[:60] + '...') if len(obj.comment) > 60 else obj.comment
    comment_snippet.short_description = 'Comment'
