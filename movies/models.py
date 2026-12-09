import re
from django.db import models
from django.utils.html import escape
from django.contrib.auth.models import User

CATEGORY_CHOICES = [
    ('hindi', 'Hindi Cinema'),
    ('telugu', 'Telugu'),
    ('tamil', 'Tamil'),
    ('bengali', 'Bengali'),
    ('kannada', 'Kannada'),
    ('malayalam', 'Malayalam'),
    ('punjabi', 'Punjabi'),
]

CONTENT_TYPE_CHOICES = [
    ('movie', 'Movie'),
    ('series', 'Series'),
]

VERDICT_CHOICES = [
    ('peak_cinema', 'Peak Cinema'),
    ('perfect', 'perfect'),
    ('its_alright', 'Its Alright'),
    ('why', 'Why ??'),
    ('skip_skip_skip', 'Skip Skip Skip'),
    # Legacy aliases
    ('cinema', 'Peak Cinema'),
    ('ok_good', 'Its Alright'),
    ('skip_it', 'Skip Skip Skip'),
]

VERDICT_CONFIG = {
    'peak_cinema': {
        'label': 'Peak Cinema',
        'emoji': '',
        'subtext': 'Absolute Masterpiece',
        'color': '#ef4444',
        'pill_class': 'pill-peak-cinema',
    },
    'perfect': {
        'label': 'perfect',
        'emoji': '',
        'subtext': 'Flawless & Brilliant',
        'color': '#8b5cf6',
        'pill_class': 'pill-perfect',
    },
    'its_alright': {
        'label': 'Its Alright',
        'emoji': '',
        'subtext': 'Decent / One-Time Watch',
        'color': '#f59e0b',
        'pill_class': 'pill-alright',
    },
    'why': {
        'label': 'Why ??',
        'emoji': '',
        'subtext': 'What Were They Thinking?',
        'color': '#fb923c',
        'pill_class': 'pill-why',
    },
    'skip_skip_skip': {
        'label': 'Skip Skip Skip',
        'emoji': '',
        'subtext': "Don't Waste Your Time",
        'color': '#64748b',
        'pill_class': 'pill-skip',
    },
}

VERDICT_NORMALIZE = {
    'peak_cinema': 'peak_cinema',
    'cinema': 'peak_cinema',
    'peak cinema': 'peak_cinema',
    'peak': 'peak_cinema',
    'perfect': 'perfect',
    'its_alright': 'its_alright',
    'its alright': 'its_alright',
    'alright': 'its_alright',
    'ok_good': 'its_alright',
    'ok': 'its_alright',
    'why': 'why',
    'why ??': 'why',
    'why??': 'why',
    'why?': 'why',
    'why ?': 'why',
    'skip_skip_skip': 'skip_skip_skip',
    'skip skip skip': 'skip_skip_skip',
    'skip_it': 'skip_skip_skip',
    'skip': 'skip_skip_skip',
}

class Movie(models.Model):
    title = models.CharField(max_length=200, help_text="Title of the movie")
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default='hindi',
        db_index=True,
        help_text="Film industry / Language category"
    )
    release_year = models.PositiveIntegerField(default=2024)
    content_type = models.CharField(
        max_length=20,
        choices=CONTENT_TYPE_CHOICES,
        default='movie',
        help_text="Format: Movie or Series"
    )
    genre = models.CharField(max_length=120, blank=True, help_text="e.g. Action, Drama, Thriller, Comedy")
    director = models.CharField(max_length=150, blank=True)
    cast = models.CharField(max_length=250, blank=True, help_text="Starring cast")
    synopsis = models.TextField(help_text="Plot summary or overview")
    poster = models.ImageField(upload_to='posters/', blank=True, null=True, help_text="Upload poster image")
    poster_url = models.CharField(max_length=500, blank=True, help_text="Or paste image URL (useful for web links)")
    backdrop_url = models.CharField(max_length=500, blank=True, help_text="Wide landscape banner image URL")
    trailer_url = models.CharField(max_length=500, blank=True, help_text="YouTube trailer URL (e.g. https://www.youtube.com/watch?v=...)")

    # Verdict counts
    peak_cinema_count = models.PositiveIntegerField(default=0, verbose_name="Peak Cinema count")
    perfect_count = models.PositiveIntegerField(default=0, verbose_name="perfect count")
    its_alright_count = models.PositiveIntegerField(default=0, verbose_name="Its Alright count")
    why_count = models.PositiveIntegerField(default=0, verbose_name="Why ?? count")
    skip_skip_skip_count = models.PositiveIntegerField(default=0, verbose_name="Skip Skip Skip count")

    # Legacy fields kept for backward compatibility with migrations and database
    cinema_count = models.PositiveIntegerField(default=0, verbose_name="Legacy Cinema count")
    ok_good_count = models.PositiveIntegerField(default=0, verbose_name="Legacy ok good count")
    skip_it_count = models.PositiveIntegerField(default=0, verbose_name="Legacy Skip it count")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-id']
        verbose_name = 'Movie'
        verbose_name_plural = 'Movies'

    def __str__(self):
        return f"{self.title} ({self.get_category_display()} - {self.release_year})"

    def save(self, *args, **kwargs):
        # Sync legacy counts if new counts are 0 but legacy was set
        if self.peak_cinema_count == 0 and self.cinema_count > 0:
            self.peak_cinema_count = self.cinema_count
        elif self.peak_cinema_count > 0 and self.cinema_count == 0:
            self.cinema_count = self.peak_cinema_count

        if self.its_alright_count == 0 and self.ok_good_count > 0:
            self.its_alright_count = self.ok_good_count
        elif self.its_alright_count > 0 and self.ok_good_count == 0:
            self.ok_good_count = self.its_alright_count

        if self.skip_skip_skip_count == 0 and self.skip_it_count > 0:
            self.skip_skip_skip_count = self.skip_it_count
        elif self.skip_skip_skip_count > 0 and self.skip_it_count == 0:
            self.skip_it_count = self.skip_skip_skip_count

        super().save(*args, **kwargs)

    @property
    def total_votes(self):
        return (
            self.peak_cinema_count +
            self.perfect_count +
            self.its_alright_count +
            self.why_count +
            self.skip_skip_skip_count
        )

    @property
    def percentages(self):
        total = self.total_votes
        if total == 0:
            return {
                'peak_cinema': 0,
                'perfect': 0,
                'its_alright': 0,
                'why': 0,
                'skip_skip_skip': 0,
                'cinema': 0,
                'ok_good': 0,
                'skip_it': 0,
            }
        p_peak = round((self.peak_cinema_count / total) * 100)
        p_perf = round((self.perfect_count / total) * 100)
        p_alr = round((self.its_alright_count / total) * 100)
        p_why = round((self.why_count / total) * 100)
        p_skip = round((self.skip_skip_skip_count / total) * 100)
        return {
            'peak_cinema': p_peak,
            'perfect': p_perf,
            'its_alright': p_alr,
            'why': p_why,
            'skip_skip_skip': p_skip,
            # Legacy keys
            'cinema': p_peak,
            'ok_good': p_alr,
            'skip_it': p_skip,
        }

    @property
    def dominant_verdict(self):
        if self.total_votes == 0:
            return None
        counts = [
            (self.peak_cinema_count, 'peak_cinema', 'Peak Cinema'),
            (self.perfect_count, 'perfect', 'perfect'),
            (self.its_alright_count, 'its_alright', 'Its Alright'),
            (self.why_count, 'why', 'Why ??'),
            (self.skip_skip_skip_count, 'skip_skip_skip', 'Skip Skip Skip'),
        ]
        counts.sort(key=lambda x: x[0], reverse=True)
        return {'key': counts[0][1], 'label': counts[0][2], 'count': counts[0][0]}

    def get_poster_url(self):
        if self.poster and hasattr(self.poster, 'url'):
            return self.poster.url
        if self.poster_url and self.poster_url.strip():
            return self.poster_url.strip()
        # Fallback SVG poster placeholder
        return (
            "data:image/svg+xml;charset=UTF-8,%3Csvg%20width%3D%22400%22%20height%3D%22600%22%20"
            "xmlns%3D%22http%3A%2F%2Fwww.w3.org%2F2000%2Fsvg%22%20viewBox%3D%220%200%20400%20600%22%3E"
            "%3Crect%20fill%3D%22%231a202c%22%20width%3D%22400%22%20height%3D%22600%22%20rx%3D%2212%22%2F%3E"
            "%3Ccircle%20cx%3D%22200%22%20cy%3D%22260%22%20r%3D%2270%22%20fill%3D%22%23e50914%22%20opacity%3D%220.85%22%2F%3E"
            "%3Cpolygon%20points%3D%22185%2C230%20225%2C260%20185%2C290%22%20fill%3D%22%23ffffff%22%2F%3E"
            "%3Ctext%20fill%3D%22%23ffffff%22%20font-family%3D%22sans-serif%22%20font-size%3D%2222%22%20"
            "font-weight%3D%22bold%22%20text-anchor%3D%22middle%22%20x%3D%22200%22%20y%3D%22390%22%3E"
            f"{escape(self.title[:20])}%3C%2Ftext%3E"
            "%3Ctext%20fill%3D%22%23cbd5e0%22%20font-family%3D%22sans-serif%22%20font-size%3D%2215%22%20"
            "text-anchor%3D%22middle%22%20x%3D%22200%22%20y%3D%22425%22%3E"
            f"{escape(self.get_category_display())}%3C%2Ftext%3E%3C%2Fsvg%3E"
        )

    def get_backdrop_url(self):
        if self.backdrop_url and self.backdrop_url.strip():
            return self.backdrop_url.strip()
        return self.get_poster_url()

    def get_youtube_id(self):
        if not self.trailer_url:
            return ""
        yt_match = re.search(r'(?:v=|\/embed\/|youtu\.be\/|\/v\/|\/e\/|watch\?v=|\&v=)([A-Za-z0-9_-]{11})', self.trailer_url)
        return yt_match.group(1) if yt_match else ""

    def get_trailer_embed_url(self):
        if not self.trailer_url:
            return ""
        yt_id = self.get_youtube_id()
        if yt_id:
            return f"https://www.youtube.com/embed/{yt_id}?autoplay=1&mute=1&loop=1&playlist={yt_id}&controls=0&modestbranding=1&enablejsapi=1"
        return self.trailer_url

    def get_trailer_interactive_embed_url(self):
        yt_id = self.get_youtube_id()
        if yt_id:
            return f"https://www.youtube.com/embed/{yt_id}?autoplay=1&controls=1&rel=0"
        return self.trailer_url or ""

    def get_trailer_watch_url(self):
        yt_id = self.get_youtube_id()
        if yt_id:
            return f"https://www.youtube.com/watch?v={yt_id}"
        return self.trailer_url or ""

    def get_interested_count(self):
        if self.total_votes == 0:
            return "0"
        if self.total_votes >= 1000:
            return f"{self.total_votes / 1000:.1f}k"
        return str(self.total_votes)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'category': self.category,
            'category_display': self.get_category_display(),
            'release_year': self.release_year,
            'content_type': self.content_type,
            'content_type_display': self.get_content_type_display(),
            'genre': self.genre,
            'director': self.director,
            'cast': self.cast,
            'synopsis': self.synopsis,
            'poster_url': self.get_poster_url(),
            'backdrop_url': self.get_backdrop_url(),
            'trailer_embed_url': self.get_trailer_embed_url(),
            'trailer_interactive_url': self.get_trailer_interactive_embed_url(),
            'trailer_watch_url': self.get_trailer_watch_url(),
            'youtube_id': self.get_youtube_id(),
            'peak_cinema_count': self.peak_cinema_count,
            'perfect_count': self.perfect_count,
            'its_alright_count': self.its_alright_count,
            'why_count': self.why_count,
            'skip_skip_skip_count': self.skip_skip_skip_count,
            # Backwards compatibility keys
            'cinema_count': self.peak_cinema_count,
            'ok_good_count': self.its_alright_count,
            'skip_it_count': self.skip_skip_skip_count,
            'total_votes': self.total_votes,
            'percentages': self.percentages,
            'dominant_verdict': self.dominant_verdict,
            'interested_count': self.get_interested_count(),
            'created_at': self.created_at.strftime('%Y-%m-%d')
        }


class Review(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews', null=True, blank=True)
    verdict = models.CharField(max_length=40, choices=VERDICT_CHOICES, default='peak_cinema')
    user_name = models.CharField(max_length=100, default='Cinephile')
    comment = models.TextField(blank=True, help_text="Short user review or reason")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'User Review & Verdict'
        verbose_name_plural = 'User Reviews & Verdicts'
        constraints = [
            models.UniqueConstraint(
                fields=['movie', 'user'],
                condition=models.Q(user__isnull=False),
                name='unique_user_movie_review'
            )
        ]

    def __str__(self):
        return f"{self.user_name} on {self.movie.title}: {self.get_verdict_display()}"

    def get_verdict_display_clean(self):
        display_map = {
            'peak_cinema': 'Peak Cinema',
            'perfect': 'perfect',
            'its_alright': 'Its Alright',
            'why': 'Why ??',
            'skip_skip_skip': 'Skip Skip Skip',
            'cinema': 'Peak Cinema',
            'ok_good': 'Its Alright',
            'skip_it': 'Skip Skip Skip',
        }
        return display_map.get(self.verdict, self.get_verdict_display())

    def to_dict(self):
        return {
            'id': self.id,
            'movie_id': self.movie_id,
            'user_name': self.user_name,
            'verdict': self.verdict,
            'verdict_display': self.get_verdict_display_clean(),
            'comment': self.comment,
            'created_at': self.created_at.strftime('%b %d, %Y - %H:%M')
        }
