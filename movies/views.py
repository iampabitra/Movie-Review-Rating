import json
from collections import defaultdict
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from django.db.models import F, Q
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from .models import Movie, Review, CATEGORY_CHOICES, VERDICT_CHOICES

CATEGORIES = [
    {'key': 'all', 'name': 'All Movies', 'icon': ''},
    {'key': 'hindi', 'name': 'Hindi Cinema', 'icon': ''},
    {'key': 'telugu', 'name': 'Telugu', 'icon': ''},
    {'key': 'tamil', 'name': 'Tamil', 'icon': ''},
    {'key': 'bengali', 'name': 'Bengali', 'icon': ''},
    {'key': 'kannada', 'name': 'Kannada', 'icon': ''},
    {'key': 'malayalam', 'name': 'Malayalam', 'icon': ''},
    {'key': 'punjabi', 'name': 'Punjabi', 'icon': ''},
]

def interleave_by_category(movies_list):
    """
    Interleave movies across languages so that 'All Movies' is not grouped
    by category (e.g., Hindi then Telugu then Tamil then Bengali, etc.).
    """
    category_groups = defaultdict(list)
    for m in movies_list:
        category_groups[m.category].append(m)

    keys = ['hindi', 'telugu', 'tamil', 'bengali', 'kannada', 'malayalam', 'punjabi']
    for k in list(category_groups.keys()):
        if k not in keys:
            keys.append(k)

    interleaved = []
    max_len = max([len(v) for v in category_groups.values()]) if category_groups else 0
    for i in range(max_len):
        for k in keys:
            if i < len(category_groups[k]):
                interleaved.append(category_groups[k][i])
    return interleaved


@ensure_csrf_cookie
def home_view(request):
    selected_category = request.GET.get('category', 'all').lower().strip()
    search_query = request.GET.get('q', '').strip()
    sort_by = request.GET.get('sort', 'latest').strip()

    movies = Movie.objects.all()

    if selected_category and selected_category != 'all':
        movies = movies.filter(category=selected_category)

    if search_query:
        movies = movies.filter(
            Q(title__icontains=search_query) |
            Q(director__icontains=search_query) |
            Q(cast__icontains=search_query) |
            Q(genre__icontains=search_query)
        )

    # Ordering logic
    if sort_by in ['peak_cinema', 'cinema']:
        movies_list = list(movies.order_by('-peak_cinema_count', '-id'))
    elif sort_by == 'votes':
        movies_list = sorted(list(movies), key=lambda m: m.total_votes, reverse=True)
    elif sort_by == 'year':
        movies_list = list(movies.order_by('-release_year', '-id'))
    else:
        # Default: if 'all' categories and no search query, interleave categories
        if (not selected_category or selected_category == 'all') and not search_query:
            movies_list = interleave_by_category(list(movies))
        else:
            movies_list = list(movies.order_by('-id'))

    total_count = Movie.objects.count()

    context = {
        'movies': movies_list,
        'categories': CATEGORIES,
        'selected_category': selected_category,
        'search_query': search_query,
        'sort_by': sort_by,
        'total_count': total_count,
        'visible_count': len(movies_list),
    }
    return render(request, 'movies/index.html', context)


def _decrement_verdict(movie_id, verdict):
    if verdict == 'peak_cinema':
        Movie.objects.filter(id=movie_id, peak_cinema_count__gt=0).update(
            peak_cinema_count=F('peak_cinema_count') - 1,
            cinema_count=F('cinema_count') - 1
        )
    elif verdict == 'perfect':
        Movie.objects.filter(id=movie_id, perfect_count__gt=0).update(perfect_count=F('perfect_count') - 1)
    elif verdict == 'its_alright':
        Movie.objects.filter(id=movie_id, its_alright_count__gt=0).update(
            its_alright_count=F('its_alright_count') - 1,
            ok_good_count=F('ok_good_count') - 1
        )
    elif verdict == 'why':
        Movie.objects.filter(id=movie_id, why_count__gt=0).update(why_count=F('why_count') - 1)
    elif verdict == 'skip_skip_skip':
        Movie.objects.filter(id=movie_id, skip_skip_skip_count__gt=0).update(
            skip_skip_skip_count=F('skip_skip_skip_count') - 1,
            skip_it_count=F('skip_it_count') - 1
        )


def _increment_verdict(movie_id, verdict):
    if verdict == 'peak_cinema':
        Movie.objects.filter(id=movie_id).update(
            peak_cinema_count=F('peak_cinema_count') + 1,
            cinema_count=F('cinema_count') + 1
        )
    elif verdict == 'perfect':
        Movie.objects.filter(id=movie_id).update(perfect_count=F('perfect_count') + 1)
    elif verdict == 'its_alright':
        Movie.objects.filter(id=movie_id).update(
            its_alright_count=F('its_alright_count') + 1,
            ok_good_count=F('ok_good_count') + 1
        )
    elif verdict == 'why':
        Movie.objects.filter(id=movie_id).update(why_count=F('why_count') + 1)
    elif verdict == 'skip_skip_skip':
        Movie.objects.filter(id=movie_id).update(
            skip_skip_skip_count=F('skip_skip_skip_count') + 1,
            skip_it_count=F('skip_it_count') + 1
        )


@ensure_csrf_cookie
def movie_detail_view(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)
    reviews = movie.reviews.filter(Q(comment__isnull=False) & ~Q(comment='')).order_by('-created_at')[:30]
    related_movies = Movie.objects.filter(category=movie.category).exclude(id=movie.id)[:3]

    user_review = None
    if request.user.is_authenticated:
        user_review = Review.objects.filter(movie=movie, user=request.user).first()

    context = {
        'movie': movie,
        'reviews': reviews,
        'related_movies': related_movies,
        'categories': CATEGORIES,
        'user_review': user_review,
    }
    return render(request, 'movies/detail.html', context)


def api_movies_list(request):
    selected_category = request.GET.get('category', 'all').lower().strip()
    search_query = request.GET.get('q', '').strip()
    sort_by = request.GET.get('sort', 'latest').strip()

    movies_qs = Movie.objects.all()

    if selected_category and selected_category != 'all':
        movies_qs = movies_qs.filter(category=selected_category)

    if search_query:
        movies_qs = movies_qs.filter(
            Q(title__icontains=search_query) |
            Q(director__icontains=search_query) |
            Q(cast__icontains=search_query) |
            Q(genre__icontains=search_query)
        )

    movies_list = list(movies_qs)
    if sort_by in ['peak_cinema', 'cinema']:
        movies_list.sort(key=lambda m: m.peak_cinema_count, reverse=True)
    elif sort_by == 'votes':
        movies_list.sort(key=lambda m: m.total_votes, reverse=True)
    elif sort_by == 'year':
        movies_list.sort(key=lambda m: m.release_year, reverse=True)
    else:
        if (not selected_category or selected_category == 'all') and not search_query:
            movies_list = interleave_by_category(movies_list)
        else:
            movies_list.sort(key=lambda m: m.id, reverse=True)

    data = [m.to_dict() for m in movies_list]
    return JsonResponse({'movies': data, 'count': len(data)})


@csrf_exempt
def api_react_verdict(request, movie_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({
            'error': 'auth_required',
            'message': 'Please sign in or create an account to rate this movie.'
        }, status=401)

    movie = get_object_or_404(Movie, id=movie_id)

    try:
        body = json.loads(request.body) if request.body else {}
        raw_verdict = body.get('verdict', '').lower().strip()
    except Exception:
        raw_verdict = request.POST.get('verdict', '').lower().strip()

    from .models import VERDICT_NORMALIZE
    verdict = VERDICT_NORMALIZE.get(raw_verdict, raw_verdict)

    if verdict not in ['peak_cinema', 'perfect', 'its_alright', 'why', 'skip_skip_skip']:
        return JsonResponse({'error': f"Invalid verdict '{raw_verdict}'. Must be Peak Cinema, perfect, Its Alright, Why ??, or Skip Skip Skip."}, status=400)

    # Check existing review by this user on this movie (One user, single review to each movie)
    existing_review = Review.objects.filter(movie=movie, user=request.user).first()
    old_verdict = existing_review.verdict if existing_review else None

    if old_verdict == verdict:
        # User already voted this exact verdict; no vote counter change needed
        is_updated = False
    else:
        # Decrement previous verdict count if this user had an old vote
        if old_verdict:
            _decrement_verdict(movie.id, old_verdict)
        # Increment the new verdict count
        _increment_verdict(movie.id, verdict)
        is_updated = bool(old_verdict)

        if existing_review:
            existing_review.verdict = verdict
            existing_review.user_name = request.user.username
            existing_review.save()
        else:
            Review.objects.create(
                movie=movie,
                user=request.user,
                verdict=verdict,
                user_name=request.user.username,
                comment=''
            )

    # Refresh instance from database
    movie.refresh_from_db()

    return JsonResponse({
        'success': True,
        'is_updated': is_updated,
        'movie_id': movie.id,
        'verdict': verdict,
        'user_name': request.user.username,
        'peak_cinema_count': movie.peak_cinema_count,
        'perfect_count': movie.perfect_count,
        'its_alright_count': movie.its_alright_count,
        'why_count': movie.why_count,
        'skip_skip_skip_count': movie.skip_skip_skip_count,
        # Legacy counts
        'cinema_count': movie.peak_cinema_count,
        'ok_good_count': movie.its_alright_count,
        'skip_it_count': movie.skip_skip_skip_count,
        'total_votes': movie.total_votes,
        'percentages': movie.percentages,
        'dominant_verdict': movie.dominant_verdict,
    })


@csrf_exempt
def api_movie_reviews(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'GET':
        reviews = movie.reviews.filter(Q(comment__isnull=False) & ~Q(comment='')).order_by('-created_at')[:30]
        return JsonResponse({
            'movie_id': movie.id,
            'movie_title': movie.title,
            'reviews': [r.to_dict() for r in reviews]
        })

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({
                'error': 'auth_required',
                'message': 'Please sign in or create an account to post a review.'
            }, status=401)

        try:
            body = json.loads(request.body) if request.body else {}
        except Exception:
            body = request.POST

        raw_verdict = body.get('verdict', 'its_alright').lower().strip()
        comment = body.get('comment', '').strip()

        from .models import VERDICT_NORMALIZE
        verdict = VERDICT_NORMALIZE.get(raw_verdict, 'its_alright')

        # One user, single review per movie
        existing_review = Review.objects.filter(movie=movie, user=request.user).first()
        old_verdict = existing_review.verdict if existing_review else None

        if old_verdict != verdict:
            if old_verdict:
                _decrement_verdict(movie.id, old_verdict)
            _increment_verdict(movie.id, verdict)

        if existing_review:
            existing_review.verdict = verdict
            existing_review.user_name = request.user.username
            existing_review.comment = comment
            existing_review.save()
            review = existing_review
            is_new = False
        else:
            review = Review.objects.create(
                movie=movie,
                user=request.user,
                verdict=verdict,
                user_name=request.user.username,
                comment=comment
            )
            is_new = True

        movie.refresh_from_db()

        return JsonResponse({
            'success': True,
            'is_new': is_new,
            'review': review.to_dict(),
            'peak_cinema_count': movie.peak_cinema_count,
            'perfect_count': movie.perfect_count,
            'its_alright_count': movie.its_alright_count,
            'why_count': movie.why_count,
            'skip_skip_skip_count': movie.skip_skip_skip_count,
            # Legacy counts
            'cinema_count': movie.peak_cinema_count,
            'ok_good_count': movie.its_alright_count,
            'skip_it_count': movie.skip_skip_skip_count,
            'total_votes': movie.total_votes,
            'percentages': movie.percentages,
            'dominant_verdict': movie.dominant_verdict,
        })

    return JsonResponse({'error': 'Method not allowed'}, status=405)


# =========================================================================
# USER AUTHENTICATION APIS (Register, Login, Logout, Status)
# =========================================================================

@csrf_exempt
def api_auth_register(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)

    try:
        body = json.loads(request.body) if request.body else {}
    except Exception:
        body = request.POST

    username = body.get('username', '').strip()
    email = body.get('email', '').strip().lower()
    password = body.get('password', '').strip()
    confirm_password = body.get('confirm_password', '').strip()

    if not username:
        return JsonResponse({'error': 'Please provide a username.'}, status=400)
    if len(username) < 3:
        return JsonResponse({'error': 'Username must be at least 3 characters.'}, status=400)
    if ' ' in username:
        return JsonResponse({'error': 'Username cannot contain spaces.'}, status=400)
    if User.objects.filter(username__iexact=username).exists():
        return JsonResponse({'error': 'This username is already taken. Please choose another.'}, status=400)
    if email and User.objects.filter(email__iexact=email).exists():
        return JsonResponse({'error': 'An account with this email address already exists.'}, status=400)
    if not password:
        return JsonResponse({'error': 'Please provide a password.'}, status=400)
    if len(password) < 6:
        return JsonResponse({'error': 'Password must be at least 6 characters long.'}, status=400)
    if confirm_password and password != confirm_password:
        return JsonResponse({'error': 'Passwords do not match.'}, status=400)

    # Create Django User -> Automatically registered and listed in Django Admin Users section!
    user = User.objects.create_user(username=username, email=email, password=password)
    auth_login(request, user)

    return JsonResponse({
        'success': True,
        'message': f'Welcome, {user.username}! Your account has been created.',
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email
        }
    })


@csrf_exempt
def api_auth_login(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)

    try:
        body = json.loads(request.body) if request.body else {}
    except Exception:
        body = request.POST

    identifier = body.get('username', '').strip()
    password = body.get('password', '').strip()

    if not identifier or not password:
        return JsonResponse({'error': 'Please provide both username and password.'}, status=400)

    # Support login with either username or email
    user = authenticate(request, username=identifier, password=password)
    if user is None and '@' in identifier:
        user_by_email = User.objects.filter(email__iexact=identifier).first()
        if user_by_email:
            user = authenticate(request, username=user_by_email.username, password=password)
    if user is None:
        user_by_uname = User.objects.filter(username__iexact=identifier).first()
        if user_by_uname:
            user = authenticate(request, username=user_by_uname.username, password=password)

    if user is not None:
        if not user.is_active:
            return JsonResponse({'error': 'This account has been disabled.'}, status=403)
        auth_login(request, user)
        return JsonResponse({
            'success': True,
            'message': f'Welcome back, {user.username}!',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        })
    else:
        return JsonResponse({'error': 'Invalid username or password. Please try again.'}, status=400)


@csrf_exempt
def api_auth_logout(request):
    auth_logout(request)
    return JsonResponse({'success': True, 'message': 'You have been logged out.'})


def logout_view(request):
    auth_logout(request)
    next_url = request.GET.get('next', '/')
    return redirect(next_url)


def api_auth_status(request):
    return JsonResponse({
        'authenticated': request.user.is_authenticated,
        'username': request.user.username if request.user.is_authenticated else None,
        'email': request.user.email if request.user.is_authenticated else None,
    })
