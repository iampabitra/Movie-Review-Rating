import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'moviereview.settings')
django.setup()

from django.contrib.auth.models import User
from movies.models import Movie, Review

def seed():
    print("--- Seeding Database with Backdrops & Trailers ---")

    # 1. Create or get superuser
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("Created superuser: admin / admin123")
    else:
        print("Superuser admin already exists.")

    # 2. Movie Data
    movies_data = [
        # HINDI CINEMA
        {
            'title': 'Ramayana: Part One',
            'category': 'hindi',
            'release_year': 2026,
            'genre': 'Mythological Epic, Action, Drama, Fantasy',
            'director': 'Nitesh Tiwari',
            'cast': 'Ranbir Kapoor, Sai Pallavi, Yash, Sunny Deol, Arun Govil',
            'synopsis': 'The grand visual retelling of the timeless epic Ramayana, tracing the divine incarnation of Lord Rama, his journey of righteousness (Dharma), and the battle against darkness.',
            'poster_url': 'https://images.unsplash.com/photo-1579783902614-a3fb3927b675?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=sN75MPxgvX8',
            'cinema_count': 3240,
            'ok_good_count': 180,
            'skip_it_count': 22,
            'reviews': [
                ('Aryan K.', 'cinema', 'Ranbir Kapoor as Lord Rama and Yash as Ravana is peak casting! Cannot wait for this spectacle.'),
                ('Shruti Roy', 'cinema', 'Nitesh Tiwari direction with global VFX artists will redefine Indian cinema history.')
            ]
        },
        {
            'title': 'Tumbbad',
            'category': 'hindi',
            'release_year': 2018,
            'genre': 'Horror, Period Fantasy, Mythological Drama',
            'director': 'Rahi Anil Barve, Anand Gandhi',
            'cast': 'Sohum Shah, Jyoti Malshe, Anita Date-Kelkar',
            'synopsis': 'A mythological horror masterpiece about greed and human obsession, centered on a family who builds a shrine for Hastar, a monster who is never meant to be worshipped.',
            'poster_url': 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=sN75MPxgvX8',
            'cinema_count': 1420,
            'ok_good_count': 180,
            'skip_it_count': 32,
            'reviews': [
                ('Rahul Sharma', 'cinema', 'Pure artistic brilliance! Atmospheric horror at its absolute peak in Indian cinema.'),
                ('Priya Verma', 'cinema', 'The sound design and Hastar mythology will give you chills. A generational film.')
            ]
        },
        {
            'title': '3 Idiots',
            'category': 'hindi',
            'release_year': 2009,
            'genre': 'Comedy, Drama, Coming-of-Age',
            'director': 'Rajkumar Hirani',
            'cast': 'Aamir Khan, R. Madhavan, Sharman Joshi, Kareena Kapoor, Boman Irani',
            'synopsis': 'Two friends search for their long-lost college buddy while revisiting their hilarious college days and challenging an outdated rote-learning educational system.',
            'poster_url': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=K0eDlFX9GMc',
            'cinema_count': 2350,
            'ok_good_count': 110,
            'skip_it_count': 15,
            'reviews': [
                ('Kabir Saxena', 'cinema', 'Timeless masterpiece. You laugh, you cry, and you learn what true passion means.'),
                ('Simran K.', 'cinema', 'All Izz Well! Can watch this film 100 times without ever getting bored.')
            ]
        },
        {
            'title': 'Stree 2',
            'category': 'hindi',
            'release_year': 2024,
            'genre': 'Comedy, Horror, Fantasy',
            'director': 'Amar Kaushik',
            'cast': 'Rajkummar Rao, Shraddha Kapoor, Pankaj Tripathi, Abhishek Banerjee',
            'synopsis': 'The town of Chanderi is haunted once again, this time by a headless entity named Sarkata that abducts modern independent women. The gang reunites with Stree to save the town.',
            'poster_url': 'https://images.unsplash.com/photo-1509281373149-e957c6296406?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1478760329108-5c3ed9d495a0?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=KVnhefZvTz4',
            'cinema_count': 920,
            'ok_good_count': 410,
            'skip_it_count': 85,
            'reviews': [
                ('Aman Joshi', 'cinema', 'Rajkummar Rao and Pankaj Tripathi comedic timing is unbeatable!'),
                ('Rohan Gupta', 'ok_good', 'Fun watch with friends, though the first part had slightly better punchlines.')
            ]
        },
        {
            'title': 'Gangs of Wasseypur',
            'category': 'hindi',
            'release_year': 2012,
            'genre': 'Crime, Action, Drama',
            'director': 'Anurag Kashyap',
            'cast': 'Manoj Bajpayee, Nawazuddin Siddiqui, Richa Chadha, Tigmanshu Dhulia',
            'synopsis': 'A clash between Sultan and Shahid Khan leads to the expulsion of Khan from Wasseypur, sparking a blood-soaked generational feud lasting over six decades.',
            'poster_url': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1534447677768-be436bb09401?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=j-rV3-mK-1I',
            'cinema_count': 1890,
            'ok_good_count': 140,
            'skip_it_count': 45,
            'reviews': [
                ('Vikramaditya', 'cinema', 'Defines modern Indian crime cinema. Legendary dialogues and raw realism.')
            ]
        },

        # TELUGU
        {
            'title': 'RRR',
            'category': 'telugu',
            'release_year': 2022,
            'genre': 'Action, Historical Fiction, Epic',
            'director': 'S. S. Rajamouli',
            'cast': 'N. T. Rama Rao Jr., Ram Charan, Alia Bhatt, Ajay Devgn',
            'synopsis': 'A fearless warrior on a perilous mission comes face to face with a steadfast cop serving British forces in 1920s pre-independent India. A bond of brotherhood ignites a fiery revolution.',
            'poster_url': 'https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=NgBoMJy386M',
            'cinema_count': 2840,
            'ok_good_count': 220,
            'skip_it_count': 38,
            'reviews': [
                ('Karthik Reddy', 'cinema', 'The interval scene alone is better than most entire franchises. Rajamouli is a wizard!'),
                ('Suresh G.', 'cinema', 'Naatu Naatu energy and the jaw-dropping tiger fight! Pure unadulterated high voltage cinema.')
            ]
        },
        {
            'title': 'Kalki 2898 AD',
            'category': 'telugu',
            'release_year': 2024,
            'genre': 'Sci-Fi, Action, Mythological Dystopia',
            'director': 'Nag Ashwin',
            'cast': 'Prabhas, Amitabh Bachchan, Kamal Haasan, Deepika Padukone',
            'synopsis': 'Set in a post-apocalyptic world in the year 2898 AD, the immortal Ashwatthama rises to safeguard the unborn child destined to be the final avatar Kalki.',
            'poster_url': 'https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1508700115892-45ecd05ae2ad?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=kQDd1AhGIHk',
            'cinema_count': 1650,
            'ok_good_count': 580,
            'skip_it_count': 92,
            'reviews': [
                ('Teja Ch.', 'cinema', 'Amitabh Bachchan as Ashwatthama owned the entire screen! Incredible Mahabharata flashback sequences.'),
                ('Anil V.', 'ok_good', 'Visual effects are grand. First half has a few pacing hiccups, but climax blew my mind.')
            ]
        },
        {
            'title': 'Sita Ramam',
            'category': 'telugu',
            'release_year': 2022,
            'genre': 'Romantic Drama, Period Military',
            'director': 'Hanu Raghavapudi',
            'cast': 'Dulquer Salmaan, Mrunal Thakur, Rashmika Mandanna',
            'synopsis': 'An orphaned army lieutenant serving at the Kashmir border receives anonymous love letters from a girl named Sita Mahalakshmi. He embarks on a journey to find her.',
            'poster_url': 'https://images.unsplash.com/photo-1518199266791-5375a83190b7?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=L3pSgAEvMCo',
            'cinema_count': 1520,
            'ok_good_count': 190,
            'skip_it_count': 24,
            'reviews': [
                ('Divya S.', 'cinema', 'A classic tragic romance with poetry in every frame. Dulquer and Mrunal were spellbinding.')
            ]
        },

        # TAMIL
        {
            'title': 'Vikram',
            'category': 'tamil',
            'release_year': 2022,
            'genre': 'Action, Thriller, Neo-Noir',
            'director': 'Lokesh Kanagaraj',
            'cast': 'Kamal Haasan, Vijay Sethupathi, Fahadh Faasil, Suriya',
            'synopsis': 'A special investigator uncovers a syndicate of masked vigilantes led by an old ghost agent seeking retribution and dismantling a massive narcotics cartel.',
            'poster_url': 'https://images.unsplash.com/photo-1534447677768-be436bb09401?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=OKBMCLzuvTW',
            'cinema_count': 2140,
            'ok_good_count': 160,
            'skip_it_count': 29,
            'reviews': [
                ('Arun Kumar', 'cinema', 'Rolex entry made theatres explode! Kamal Haasan and Anirudh BGM created history.'),
                ('Murugan P.', 'cinema', 'Lokesh Cinematic Universe at its very peak. Non-stop adrenaline.')
            ]
        },
        {
            'title': 'Super Deluxe',
            'category': 'tamil',
            'release_year': 2019,
            'genre': 'Anthology, Neo-Noir, Dark Comedy',
            'director': 'Thiagarajan Kumararaja',
            'cast': 'Vijay Sethupathi, Fahadh Faasil, Samantha Ruth Prabhu, Ramya Krishnan',
            'synopsis': 'Four interconnected stories unfold on a fateful day in Chennai involving an unfaithful wife, an estranged transgender mother, a gang of mischievous teens, and a corrupt cop.',
            'poster_url': 'https://images.unsplash.com/photo-1478760329108-5c3ed9d495a0?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1544620347-c4fd4a3d5957?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=3-Xq_Zz3nPA',
            'cinema_count': 1380,
            'ok_good_count': 140,
            'skip_it_count': 40,
            'reviews': [
                ('Siddharth R.', 'cinema', 'One of the most audacious and philosophically profound films ever made in India.')
            ]
        },
        {
            'title': 'Leo',
            'category': 'tamil',
            'release_year': 2023,
            'genre': 'Action, Thriller',
            'director': 'Lokesh Kanagaraj',
            'cast': 'Thalapathy Vijay, Sanjay Dutt, Arjun Sarja, Trisha',
            'synopsis': 'A mild-mannered café owner in Himachal Pradesh becomes a viral hero after defending his town, attracting gangsters who claim he is their long-lost enforcer.',
            'poster_url': 'https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=Po3jVh_yRxU',
            'cinema_count': 1410,
            'ok_good_count': 620,
            'skip_it_count': 190,
            'reviews': [
                ('Dhanush V.', 'cinema', 'Thalapathy Vijay café action sequence was pure fire!'),
                ('Raghav N.', 'ok_good', 'First half is a 10/10 masterclass, second half falters a bit but still super entertaining.')
            ]
        },

        # BENGALI
        {
            'title': 'Pather Panchali',
            'category': 'bengali',
            'release_year': 1955,
            'genre': 'Humanist Drama, Classic',
            'director': 'Satyajit Ray',
            'cast': 'Subir Banerjee, Kanu Banerjee, Karuna Banerjee, Chunibala Devi',
            'synopsis': 'The pioneering classic depicting the impoverished childhood of young Apu and his elder sister Durga in rural Bengal. A monument in global world cinema.',
            'poster_url': 'https://images.unsplash.com/photo-1579783902614-a3fb3927b675?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=7uK2xO3P8-w',
            'cinema_count': 2600,
            'ok_good_count': 90,
            'skip_it_count': 12,
            'reviews': [
                ('Sourav Banerjee', 'cinema', 'The train scene and rain dance are immortal. Satyajit Ray taught the world how cinema breathes.'),
                ('Anindita D.', 'cinema', 'Akira Kurosawa said not having seen Ray is like living without seeing the sun. Absolutely true.')
            ]
        },
        {
            'title': 'Bhooter Bhabishyat',
            'category': 'bengali',
            'release_year': 2012,
            'genre': 'Satirical Comedy, Fantasy',
            'director': 'Anik Dutta',
            'cast': 'Sabyasachi Chakrabarty, Parambrata Chatterjee, Swastika Mukherjee',
            'synopsis': 'A diverse group of ghosts from different eras of Bengal inhabit an old mansion facing demolition by ruthless real-estate promoters, banding together to defend their sanctuary.',
            'poster_url': 'https://images.unsplash.com/photo-1508700115892-45ecd05ae2ad?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=sN75MPxgvX8',
            'cinema_count': 1180,
            'ok_good_count': 160,
            'skip_it_count': 18,
            'reviews': [
                ('Debanjan M.', 'cinema', 'Razor-sharp Bengali satire, hilarious dialogues, and incredible performances!')
            ]
        },
        {
            'title': 'Feluda: Sonar Kella',
            'category': 'bengali',
            'release_year': 1974,
            'genre': 'Mystery, Adventure, Detective',
            'director': 'Satyajit Ray',
            'cast': 'Soumitra Chatterjee, Santosh Dutta, Siddhartha Chatterjee',
            'synopsis': 'Private detective Prodosh C. Mitter (Feluda) journeys to the golden deserts of Rajasthan to rescue a young boy claiming memories of his past life and hidden jewels.',
            'poster_url': 'https://images.unsplash.com/photo-1544620347-c4fd4a3d5957?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1518199266791-5375a83190b7?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=7uK2xO3P8-w',
            'cinema_count': 1750,
            'ok_good_count': 85,
            'skip_it_count': 9,
            'reviews': [
                ('Buddhadeb S.', 'cinema', 'Jatayu and Feluda in Rajasthan is pure nostalgia and timeless brilliance.')
            ]
        },

        # KANNADA
        {
            'title': 'Kantara',
            'category': 'kannada',
            'release_year': 2022,
            'genre': 'Action, Folklore, Mythological Thriller',
            'director': 'Rishab Shetty',
            'cast': 'Rishab Shetty, Kishore, Achyuth Kumar, Sapthami Gowda',
            'synopsis': 'In coastal Karnataka, a rebel champion stands up against village feudal lords and forest officers to protect his sacred tribal forest under the divine guardianship of the Panjurli Daiva.',
            'poster_url': 'https://images.unsplash.com/photo-1470071459604-3b5ec3a7fe05?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=8mrVmf239GU',
            'cinema_count': 2490,
            'ok_good_count': 180,
            'skip_it_count': 35,
            'reviews': [
                ('Chethan Gowda', 'cinema', 'The last 20 minutes is a spiritual and visceral cinematic trance. Goosebumps guaranteed!'),
                ('Harish Kumar', 'cinema', 'Varaha Roopam and Rishab Shetty’s acting redefined Indian folklore on screen.')
            ]
        },
        {
            'title': 'K.G.F: Chapter 2',
            'category': 'kannada',
            'release_year': 2022,
            'genre': 'Action, Crime, Period Thriller',
            'director': 'Prashanth Neel',
            'cast': 'Yash, Sanjay Dutt, Raveena Tandon, Srinidhi Shetty',
            'synopsis': 'Rocky, now the undisputed kingpin of Kolar Gold Fields, must defend his blood-won empire against relentless adversaries including Adheera and Prime Minister Ramika Sen.',
            'poster_url': 'https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1534447677768-be436bb09401?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=JKa05nyUmuQ',
            'cinema_count': 2670,
            'ok_good_count': 340,
            'skip_it_count': 72,
            'reviews': [
                ('Prajwal Rao', 'cinema', 'Rocky Bhai mass hysteria in its rawest form! The Kalashnikov police station scene is unmatched.')
            ]
        },
        {
            'title': '777 Charlie',
            'category': 'kannada',
            'release_year': 2022,
            'genre': 'Adventure, Drama, Emotional',
            'director': 'Kiranraj K.',
            'cast': 'Rakshit Shetty, Charlie (the Labrador), Sangeetha Sringeri',
            'synopsis': 'Dharma, a lonely and cynical factory worker with a solitary existence, finds his life transformed when an abandoned, spirited Labrador pup enters his home.',
            'poster_url': 'https://images.unsplash.com/photo-1543466835-00a7907e9de1?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=1b-3_d3j0Yw',
            'cinema_count': 1820,
            'ok_good_count': 120,
            'skip_it_count': 14,
            'reviews': [
                ('Meghana K.', 'cinema', 'Take tissues with you. The bond between Dharma and Charlie will melt even the hardest heart.')
            ]
        },

        # MALAYALAM
        {
            'title': 'Manjummel Boys',
            'category': 'malayalam',
            'release_year': 2024,
            'genre': 'Survival Thriller, Friendship, Drama',
            'director': 'Chidambaram',
            'cast': 'Soubin Shahir, Sreenath Bhasi, Balu Varghese, Ganapathi',
            'synopsis': 'Based on a true story, a close-knit group of friends from Kochi travel to Kodaikanal where one of them falls into the dreaded Devil’s Kitchen Guna Cave. His friends risk everything to pull him out.',
            'poster_url': 'https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1514306191717-452ec28c7814?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=b0wFv_Wl14Q',
            'cinema_count': 2550,
            'ok_good_count': 130,
            'skip_it_count': 19,
            'reviews': [
                ('Nivin Thomas', 'cinema', 'Kanmani Anbodu song placement brought tears and collective cheers in the climax. Masterwork!'),
                ('Ashwin Nair', 'cinema', 'True brotherhood on the big screen. Malayalam cinema continues to push the boundary.')
            ]
        },
        {
            'title': 'Aavesham',
            'category': 'malayalam',
            'release_year': 2024,
            'genre': 'Action, Dark Comedy, Gangster',
            'director': 'Jithu Madhavan',
            'cast': 'Fahadh Faasil, Hipzster, Mithun Jai Shankar, Sajin Gopu',
            'synopsis': 'Three engineering students facing bullying in Bangalore hire an eccentric, white-clad local rowdy named Ranga to intimidate their seniors, leading to chaotic hilarity.',
            'poster_url': 'https://images.unsplash.com/photo-1514306191717-452ec28c7814?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1516450360452-9312f5e86fc7?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=L0yEMl8PXnw',
            'cinema_count': 2380,
            'ok_good_count': 190,
            'skip_it_count': 26,
            'reviews': [
                ('Faris M.', 'cinema', 'Fahadh Faasil as Ranga is pure electricity! "Eda Mone" is an instant classic catchphrase.')
            ]
        },
        {
            'title': 'Kumbalangi Nights',
            'category': 'malayalam',
            'release_year': 2019,
            'genre': 'Slice-of-Life, Family Drama',
            'director': 'Madhu C. Narayanan',
            'cast': 'Shane Nigam, Soubin Shahir, Fahadh Faasil, Anna Ben',
            'synopsis': 'Four brothers living in a dilapidated house by the backwaters of Kumbalangi navigate estrangement, sibling rivalry, and personal growth until love and calamity unite them.',
            'poster_url': 'https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1465847899084-d164df4dedc6?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=T_B2v7Y7U20',
            'cinema_count': 1990,
            'ok_good_count': 110,
            'skip_it_count': 16,
            'reviews': [
                ('Biju Kurian', 'cinema', 'Shammi the complete man! Beautifully shot, heartwarming, and deeply empathetic.')
            ]
        },

        # PUNJABI
        {
            'title': 'Carry On Jatta 3',
            'category': 'punjabi',
            'release_year': 2023,
            'genre': 'Comedy, Family Romance',
            'director': 'Smeep Kang',
            'cast': 'Gippy Grewal, Sonam Bajwa, Binnu Dhillon, Gurpreet Ghuggi, Jaswinder Bhalla',
            'synopsis': 'Jass falls in love with Meet and weaves an elaborate web of hilarious deceptions and mistaken identities involving his strict father Advocate Dhillon to win her hand.',
            'poster_url': 'https://images.unsplash.com/photo-1516450360452-9312f5e86fc7?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1518199266791-5375a83190b7?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=s5F5e7bWkC4',
            'cinema_count': 1480,
            'ok_good_count': 320,
            'skip_it_count': 45,
            'reviews': [
                ('Gurpreet Singh', 'cinema', 'Laugh-out-loud Punjabi comedy gold. Jaswinder Bhalla and Binnu Dhillon are hilarious!'),
                ('Harpreet Kaur', 'cinema', 'Pure family entertainer with nonstop punchlines.')
            ]
        },
        {
            'title': 'Angrej',
            'category': 'punjabi',
            'release_year': 2015,
            'genre': 'Period Romance, Comedy',
            'director': 'Simerjit Singh',
            'cast': 'Amrinder Gill, Sargun Mehta, Aditi Sharma, Binnu Dhillon',
            'synopsis': 'Set in 1945 pre-partition rural Punjab, a thoughtful young man named Geja tries to woo a girl from an affluent family with genuine innocence and sweet persistence.',
            'poster_url': 'https://images.unsplash.com/photo-1465847899084-d164df4dedc6?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=79n8mX9g_y0',
            'cinema_count': 1620,
            'ok_good_count': 150,
            'skip_it_count': 18,
            'reviews': [
                ('Maninder S.', 'cinema', 'Brought back the vintage soul and cultural beauty of old Punjab. Amrinder Gill at his best.')
            ]
        },
        {
            'title': 'Qismat',
            'category': 'punjabi',
            'release_year': 2018,
            'genre': 'Romantic Drama, Musical',
            'director': 'Jagdeep Sidhu',
            'cast': 'Ammy Virk, Sargun Mehta, Guggu Gill',
            'synopsis': 'A carefree student pretending to be in love to dodge marriage discovers profound love with a terminally ill woman who redefines the meaning of sacrifice.',
            'poster_url': 'https://images.unsplash.com/photo-1518199266791-5375a83190b7?w=600&auto=format&fit=crop&q=80',
            'backdrop_url': 'https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=1600&auto=format&fit=crop&q=80',
            'trailer_url': 'https://www.youtube.com/watch?v=0wQv7T1qYg8',
            'cinema_count': 1350,
            'ok_good_count': 210,
            'skip_it_count': 39,
            'reviews': [
                ('Navneet K.', 'cinema', 'Heartbreakingly emotional story with soul-stirring songs by B Praak.')
            ]
        }
    ]

    # Clean: zero out any bot reviews and ratings
    Review.objects.all().delete()
    print("Cleared all bot reviews from database.")

    for mdata in movies_data:
        mdata.pop('reviews', None)
        mdata['cinema_count'] = 0
        mdata['ok_good_count'] = 0
        mdata['skip_it_count'] = 0
        mdata['peak_cinema_count'] = 0
        mdata['perfect_count'] = 0
        mdata['its_alright_count'] = 0
        mdata['why_count'] = 0
        mdata['skip_skip_skip_count'] = 0

        movie, created = Movie.objects.update_or_create(
            title=mdata['title'],
            category=mdata['category'],
            defaults=mdata
        )
        if created:
            print(f"Created movie: {movie.title} ({movie.get_category_display()})")
        else:
            print(f"Updated movie: {movie.title} (reset to 0 ratings)")

    print("--- Database seeding finished successfully! ---")

if __name__ == '__main__':
    seed()
