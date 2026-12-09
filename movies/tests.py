from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Movie, Review

class MovieReviewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.test_user = User.objects.create_user(
            username='cinephile1',
            email='cinephile1@example.com',
            password='secretpassword123'
        )
        self.movie_hindi = Movie.objects.create(
            title="Dangal",
            category="hindi",
            release_year=2016,
            genre="Sports, Biography, Drama",
            director="Nitesh Tiwari",
            cast="Aamir Khan, Fatima Sana Shaikh, Sanya Malhotra",
            synopsis="Former wrestler Mahavir Singh Phogat trains his young daughters to become world-class champions.",
            cinema_count=100,
            ok_good_count=20,
            skip_it_count=5
        )
        self.movie_telugu = Movie.objects.create(
            title="Pushpa",
            category="telugu",
            release_year=2021,
            genre="Action, Drama",
            director="Sukumar",
            cast="Allu Arjun, Rashmika Mandanna, Fahadh Faasil",
            synopsis="A laborer rises through the ranks of a red sandalwood smuggling syndicate.",
            cinema_count=150,
            ok_good_count=30,
            skip_it_count=10
        )

    def test_home_page_status(self):
        response = self.client.get(reverse('movies:home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dangal")
        self.assertContains(response, "Pushpa")
        self.assertContains(response, "movies-grid-6")
        self.assertContains(response, "id=\"authModal\"")

    def test_category_filter(self):
        response = self.client.get(reverse('movies:home') + '?category=telugu')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Pushpa")
        self.assertNotContains(response, "Dangal")

    def test_movie_detail_page(self):
        response = self.client.get(reverse('movies:movie_detail', kwargs={'movie_id': self.movie_hindi.id}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dangal")
        self.assertContains(response, "Peak Cinema")
        self.assertContains(response, "perfect")
        self.assertContains(response, "Its Alright")
        self.assertContains(response, "Why ??")
        self.assertContains(response, "Skip Skip Skip")
        self.assertContains(response, "hero-cinematic-wrapper")
        self.assertContains(response, "hero-floating-poster")
        self.assertContains(response, "id=\"authModal\"")

    def test_api_movies_list(self):
        response = self.client.get(reverse('movies:api_movies'))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('movies', data)
        self.assertEqual(data['count'], 2)

    def test_anonymous_user_cannot_rate(self):
        # Unauthenticated rate attempt must return 401
        response = self.client.post(
            reverse('movies:api_react', kwargs={'movie_id': self.movie_hindi.id}),
            data={'verdict': 'peak_cinema'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)
        data = response.json()
        self.assertEqual(data['error'], 'auth_required')

    def test_anonymous_user_cannot_review(self):
        # Unauthenticated review attempt must return 401
        response = self.client.post(
            reverse('movies:api_reviews', kwargs={'movie_id': self.movie_hindi.id}),
            data={'verdict': 'perfect', 'comment': 'Great movie!'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 401)
        data = response.json()
        self.assertEqual(data['error'], 'auth_required')

    def test_authenticated_user_can_rate(self):
        self.client.force_login(self.test_user)
        initial_cinema = self.movie_hindi.peak_cinema_count
        response = self.client.post(
            reverse('movies:api_react', kwargs={'movie_id': self.movie_hindi.id}),
            data={'verdict': 'peak_cinema'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['peak_cinema_count'], initial_cinema + 1)

    def test_one_user_single_rating_per_movie_updates_vote(self):
        self.client.force_login(self.test_user)
        # 1. Vote peak_cinema
        self.client.post(
            reverse('movies:api_react', kwargs={'movie_id': self.movie_hindi.id}),
            data={'verdict': 'peak_cinema'},
            content_type='application/json'
        )
        self.movie_hindi.refresh_from_db()
        cinema_after_first = self.movie_hindi.peak_cinema_count
        perfect_before = self.movie_hindi.perfect_count

        # 2. Change vote to perfect
        response = self.client.post(
            reverse('movies:api_react', kwargs={'movie_id': self.movie_hindi.id}),
            data={'verdict': 'perfect'},
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['is_updated'])
        self.assertEqual(data['verdict'], 'perfect')
        self.assertEqual(data['peak_cinema_count'], cinema_after_first - 1)
        self.assertEqual(data['perfect_count'], perfect_before + 1)

        # Database review count for this user on this movie must be exactly 1
        user_reviews_count = Review.objects.filter(movie=self.movie_hindi, user=self.test_user).count()
        self.assertEqual(user_reviews_count, 1)

    def test_add_and_update_review_endpoint(self):
        self.client.force_login(self.test_user)
        # 1. Post initial review
        response = self.client.post(
            reverse('movies:api_reviews', kwargs={'movie_id': self.movie_hindi.id}),
            data={
                'verdict': 'perfect',
                'comment': 'Outstanding performance and soundtrack!'
            },
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertTrue(data['is_new'])
        self.assertEqual(data['review']['user_name'], self.test_user.username)
        self.assertEqual(data['review']['verdict'], 'perfect')

        # 2. Update existing review
        update_res = self.client.post(
            reverse('movies:api_reviews', kwargs={'movie_id': self.movie_hindi.id}),
            data={
                'verdict': 'peak_cinema',
                'comment': 'Changed my mind: absolute peak cinema!'
            },
            content_type='application/json'
        )
        self.assertEqual(update_res.status_code, 200)
        up_data = update_res.json()
        self.assertFalse(up_data['is_new'])
        self.assertEqual(up_data['review']['comment'], 'Changed my mind: absolute peak cinema!')

        # Exactly 1 review in database
        self.assertEqual(Review.objects.filter(movie=self.movie_hindi, user=self.test_user).count(), 1)

    def test_registration_creates_user_in_django_admin(self):
        # Register a new account
        response = self.client.post(
            reverse('movies:api_register'),
            data={
                'username': 'newcinephile',
                'email': 'newcinephile@example.com',
                'password': 'strongpassword123',
                'confirm_password': 'strongpassword123'
            },
            content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['user']['username'], 'newcinephile')

        # Verify User exists in Django auth system (accessible via Django Admin under Users)
        user_in_db = User.objects.filter(username='newcinephile').first()
        self.assertIsNotNone(user_in_db)
        self.assertEqual(user_in_db.email, 'newcinephile@example.com')
        self.assertTrue(user_in_db.check_password('strongpassword123'))

    def test_login_and_logout_endpoints(self):
        # 1. Login with correct credentials
        login_res = self.client.post(
            reverse('movies:api_login'),
            data={'username': 'cinephile1', 'password': 'secretpassword123'},
            content_type='application/json'
        )
        self.assertEqual(login_res.status_code, 200)
        login_data = login_res.json()
        self.assertTrue(login_data['success'])
        self.assertEqual(login_data['user']['username'], 'cinephile1')

        # 2. Login with incorrect credentials fails
        bad_login = self.client.post(
            reverse('movies:api_login'),
            data={'username': 'cinephile1', 'password': 'wrongpassword'},
            content_type='application/json'
        )
        self.assertEqual(bad_login.status_code, 400)

        # 3. Logout
        logout_res = self.client.post(reverse('movies:api_logout'))
        self.assertEqual(logout_res.status_code, 200)
        logout_data = logout_res.json()
        self.assertTrue(logout_data['success'])

    def test_trailer_methods_and_modal_rendered(self):
        self.movie_hindi.trailer_url = "https://www.youtube.com/watch?v=1zip1rNaNYs"
        self.movie_hindi.save()

        self.assertEqual(self.movie_hindi.get_youtube_id(), "1zip1rNaNYs")
        self.assertIn("1zip1rNaNYs", self.movie_hindi.get_trailer_interactive_embed_url())
        self.assertEqual(self.movie_hindi.get_trailer_watch_url(), "https://www.youtube.com/watch?v=1zip1rNaNYs")

        response = self.client.get(reverse('movies:movie_detail', kwargs={'movie_id': self.movie_hindi.id}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="trailerModal"')
        self.assertContains(response, 'id="playTrailerBtn"')
        self.assertContains(response, 'data-trailer-url')
        self.assertContains(response, '1zip1rNaNYs')

        home_res = self.client.get(reverse('movies:home'))
        self.assertEqual(home_res.status_code, 200)
        self.assertContains(home_res, 'id="trailerModal"')

    def test_admin_movie_and_review_sections_open(self):
        admin_user = User.objects.create_superuser('superadmin', 'admin@cine.com', 'adminpass123')
        self.client.force_login(admin_user)

        # 1. Movie changelist
        r_list = self.client.get('/admin/movies/movie/')
        self.assertEqual(r_list.status_code, 200)
        self.assertContains(r_list, "Dangal")
        self.assertContains(r_list, "Pushpa")

        # 2. Movie change form
        r_change = self.client.get(f'/admin/movies/movie/{self.movie_hindi.id}/change/')
        self.assertEqual(r_change.status_code, 200)
        self.assertContains(r_change, "Dangal")

        # 3. Movie add form
        r_add = self.client.get('/admin/movies/movie/add/')
        self.assertEqual(r_add.status_code, 200)

        # 4. Review changelist
        r_rev = self.client.get('/admin/movies/review/')
        self.assertEqual(r_rev.status_code, 200)
