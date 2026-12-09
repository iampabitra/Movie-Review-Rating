/**
 * CineVerdict - Client-Side Application
 * Handles category filtering, instant search, sorting, movie detail voting, and review submission.
 */

// Helper: Get CSRF token (reads fresh cookie first, falls back to meta tag)
function getCsrfToken() {
  const match = document.cookie.match(/csrftoken=([^;]+)/);
  if (match && match[1]) {
    return match[1];
  }
  const metaTag = document.querySelector('meta[name="csrf-token"]');
  if (metaTag && metaTag.getAttribute('content')) {
    return metaTag.getAttribute('content');
  }
  return '';
}

// Global Auth Modal Controls (immediately accessible for inline onclick & external events)
window.openAuthModal = function(tab = 'signin', notice = '') {
  const modal = document.getElementById('authModal');
  if (!modal) return;

  const authNoticeBanner = document.getElementById('authNoticeBanner');
  if (authNoticeBanner) {
    if (notice) {
      authNoticeBanner.textContent = notice;
      authNoticeBanner.style.display = 'block';
    } else {
      authNoticeBanner.style.display = 'none';
    }
  }

  const signInError = document.getElementById('signInError');
  const signUpError = document.getElementById('signUpError');
  if (signInError) {
    signInError.textContent = '';
    signInError.style.display = 'none';
  }
  if (signUpError) {
    signUpError.textContent = '';
    signUpError.style.display = 'none';
  }

  window.switchAuthTab(tab);

  if (!modal.open) {
    try {
      if (typeof modal.showModal === 'function') {
        modal.showModal();
      } else {
        modal.setAttribute('open', '');
      }
    } catch (e) {
      modal.setAttribute('open', '');
    }
  }

  setTimeout(() => {
    if (tab === 'signin') {
      const inp = document.getElementById('loginUsername');
      if (inp) inp.focus();
    } else {
      const inp = document.getElementById('registerUsername');
      if (inp) inp.focus();
    }
  }, 60);
};

window.closeAuthModal = function() {
  const modal = document.getElementById('authModal');
  if (!modal) return;
  try {
    if (typeof modal.close === 'function') {
      modal.close();
    } else {
      modal.removeAttribute('open');
    }
  } catch (e) {
    modal.removeAttribute('open');
  }
};

window.switchAuthTab = function(tab) {
  const tabSignIn = document.getElementById('tabSignIn');
  const tabSignUp = document.getElementById('tabSignUp');
  const panelSignIn = document.getElementById('panelSignIn');
  const panelSignUp = document.getElementById('panelSignUp');
  const heading = document.getElementById('authModalHeading');

  if (tab === 'signup') {
    if (tabSignUp) {
      tabSignUp.classList.add('active');
      tabSignUp.setAttribute('aria-selected', 'true');
    }
    if (tabSignIn) {
      tabSignIn.classList.remove('active');
      tabSignIn.setAttribute('aria-selected', 'false');
    }
    if (panelSignUp) panelSignUp.style.display = 'block';
    if (panelSignIn) panelSignIn.style.display = 'none';
    if (heading) heading.textContent = 'Create an Account';
  } else {
    if (tabSignIn) {
      tabSignIn.classList.add('active');
      tabSignIn.setAttribute('aria-selected', 'true');
    }
    if (tabSignUp) {
      tabSignUp.classList.remove('active');
      tabSignUp.setAttribute('aria-selected', 'false');
    }
    if (panelSignIn) panelSignIn.style.display = 'block';
    if (panelSignUp) panelSignUp.style.display = 'none';
    if (heading) heading.textContent = 'Sign In to CineVerdict';
  }
};

// Global Trailer Lightbox Modal Controls (immediately accessible for inline onclick & events)
window.openTrailerModal = function(trailerEmbedUrl, youtubeWatchUrl, movieTitle) {
  const trailerModal = document.getElementById('trailerModal');
  const modalTrailerIframe = document.getElementById('modalTrailerIframe');
  const modalTrailerTitle = document.getElementById('trailerModalTitle');
  const modalYoutubeFallback = document.getElementById('modalYoutubeFallback');

  if (!trailerModal || !modalTrailerIframe) return;

  if (modalTrailerTitle && movieTitle) {
    modalTrailerTitle.textContent = `${movieTitle} — Official Trailer`;
  }
  if (modalYoutubeFallback && youtubeWatchUrl) {
    modalYoutubeFallback.href = youtubeWatchUrl;
  }

  let embedUrl = trailerEmbedUrl || '';
  if (embedUrl) {
    embedUrl = embedUrl.replace('mute=1', 'mute=0');
    if (!embedUrl.includes('autoplay=1')) {
      embedUrl += (embedUrl.includes('?') ? '&' : '?') + 'autoplay=1';
    }
  }
  modalTrailerIframe.src = embedUrl;

  try {
    if (typeof trailerModal.showModal === 'function') {
      trailerModal.showModal();
    } else {
      trailerModal.setAttribute('open', '');
    }
  } catch (e) {
    trailerModal.setAttribute('open', '');
  }
};

window.closeTrailerModal = function() {
  const trailerModal = document.getElementById('trailerModal');
  const modalTrailerIframe = document.getElementById('modalTrailerIframe');
  if (!trailerModal) return;

  if (modalTrailerIframe) {
    modalTrailerIframe.src = '';
  }

  try {
    if (typeof trailerModal.close === 'function') {
      trailerModal.close();
    } else {
      trailerModal.removeAttribute('open');
    }
  } catch (e) {
    trailerModal.removeAttribute('open');
  }
};

// Delegated click handler for all auth & trailer triggers
document.addEventListener('click', (e) => {
  // Trailer Play Triggers (Banner & Watch Trailer Buttons)
  const playTrigger = e.target.closest('#playTrailerBtn, .hero-center-play, .cinematic-play-btn, .play-btn-label, .hero-media-backdrop');
  if (playTrigger) {
    e.preventDefault();
    e.stopPropagation();
    const sourceEl = playTrigger.closest('[data-trailer-url]') ||
                     playTrigger.querySelector('[data-trailer-url]') ||
                     document.getElementById('playTrailerBtn') ||
                     document.getElementById('heroCenterPlay') ||
                     playTrigger;
    const trailerUrl = sourceEl.getAttribute('data-trailer-url') || playTrigger.getAttribute('data-trailer-url');
    const ytUrl = sourceEl.getAttribute('data-youtube-url') || playTrigger.getAttribute('data-youtube-url');
    const title = sourceEl.getAttribute('data-movie-title') || playTrigger.getAttribute('data-movie-title') || document.querySelector('.hero-movie-title')?.textContent || 'Movie';
    if (trailerUrl) {
      window.openTrailerModal(trailerUrl, ytUrl, title);
    }
    return;
  }

  // Trailer Close Trigger
  const closeTrailerTrigger = e.target.closest('#closeTrailerBtn, .trailer-modal-close');
  if (closeTrailerTrigger) {
    e.preventDefault();
    window.closeTrailerModal();
    return;
  }

  // Auth Modal Triggers
  const authTrigger = e.target.closest('#openSignInBtn, #openSignUpBtn, .btn-auth-login, .btn-auth-register, [data-open-auth], .auth-gate-banner');
  if (authTrigger) {
    e.preventDefault();
    const tab = authTrigger.getAttribute('data-auth-tab') ||
      (authTrigger.id === 'openSignUpBtn' || authTrigger.classList.contains('btn-auth-register') ? 'signup' : 'signin');
    const notice = authTrigger.classList.contains('auth-gate-banner') ? 'Please sign in or create an account to post your review!' : '';
    window.openAuthModal(tab, notice);
    return;
  }

  const closeTrigger = e.target.closest('#closeAuthModalBtn, .auth-modal-close');
  if (closeTrigger) {
    e.preventDefault();
    window.closeAuthModal();
    return;
  }

  const tabTrigger = e.target.closest('#tabSignIn, #tabSignUp');
  if (tabTrigger) {
    e.preventDefault();
    const tab = tabTrigger.id === 'tabSignUp' ? 'signup' : 'signin';
    window.switchAuthTab(tab);
  }
});

document.addEventListener('DOMContentLoaded', () => {
  // Elements
  const searchInput = document.getElementById('movieSearchInput');
  const clearSearchBtn = document.getElementById('clearSearchBtn');
  const sortDropdown = document.getElementById('sortDropdown');
  const moviesGrid = document.getElementById('moviesGrid');
  const movieCards = Array.from(document.querySelectorAll('.movie-card-link-wrapper'));
  const visibleCountEl = document.getElementById('visibleCount');
  const emptyStateEl = document.getElementById('noMoviesMessage');
  const activeHeadingEl = document.getElementById('activeCategoryHeading');
  const toastContainer = document.getElementById('toastContainer');

  // Detail Page Elements
  const detailReviewForm = document.getElementById('detailReviewForm');
  const playTrailerBtn = document.getElementById('playTrailerBtn');
  const trailerIframe = document.getElementById('trailerIframe');

  // Toast Notification
  function showToast(message, type = 'cinema') {
    if (!toastContainer) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `<span class="toast-text">${message}</span>`;
    toastContainer.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(10px)';
      toast.style.transition = 'all 0.3s ease';
      setTimeout(() => toast.remove(), 300);
    }, 3200);
  }

  // Restore LocalStorage user votes on detail page
  function restoreSavedVotes() {
    // If user has a server-rendered verdict on the page, that takes precedence!
    if (window.USER_VERDICT) {
      const serverBtn = document.querySelector(`.detail-verdict-btn[data-verdict="${window.USER_VERDICT}"]`);
      if (serverBtn) {
        document.querySelectorAll('.detail-verdict-btn').forEach(b => b.classList.remove('active'));
        serverBtn.classList.add('active');
        return;
      }
    }

    try {
      const savedVotes = JSON.parse(localStorage.getItem('cineverdict_user_votes') || '{}');
      
      // On detail page
      const detailBtns = document.querySelectorAll('.detail-verdict-btn');
      if (detailBtns.length > 0) {
        const movieId = detailBtns[0].getAttribute('data-movie-id');
        const userVote = savedVotes[movieId];
        if (userVote) {
          const legacyMap = { 'cinema': 'peak_cinema', 'ok_good': 'its_alright', 'skip_it': 'skip_skip_skip' };
          const normalizedVote = legacyMap[userVote] || userVote;
          const matchedBtn = document.querySelector(`.detail-verdict-btn[data-verdict="${normalizedVote}"]`);
          if (matchedBtn) {
            detailBtns.forEach(b => b.classList.remove('active'));
            matchedBtn.classList.add('active');
          }
        }
      }
    } catch (e) {
      console.warn('Could not read user votes from localStorage:', e);
    }
  }

  // Save vote to LocalStorage
  function saveUserVote(movieId, verdict) {
    try {
      const savedVotes = JSON.parse(localStorage.getItem('cineverdict_user_votes') || '{}');
      savedVotes[movieId] = verdict;
      localStorage.setItem('cineverdict_user_votes', JSON.stringify(savedVotes));
    } catch (e) {
      console.warn('Could not save vote to localStorage:', e);
    }
  }

  // =========================================================================
  // HOME PAGE: DYNAMIC SLIDING GLASS CATEGORY NAVIGATION & FILTERING
  // =========================================================================
  const categoryList = document.getElementById('categoryList');
  const categorySlider = document.getElementById('categoryGlassSlider');
  const categoryTabs = Array.from(document.querySelectorAll('.category-tab'));

  let currentCategory = 'all';
  const initialActiveTab = categoryTabs.find(t => t.classList.contains('active'));
  if (initialActiveTab) {
    currentCategory = initialActiveTab.getAttribute('data-category') || 'all';
  }

  // Smoothly position and slide the glowing red glass layer
  function updateGlassSlider(targetTab, animated = true) {
    if (!categorySlider || !categoryList || !targetTab) return;

    const listRect = categoryList.getBoundingClientRect();
    const tabRect = targetTab.getBoundingClientRect();

    const left = tabRect.left - listRect.left;
    const width = tabRect.width;
    const height = tabRect.height;
    // Precisely center the slider vertically within the dock capsule, with a 1px downward nudge
    const top = Math.round((listRect.height - height) / 2) + 1;

    if (!animated) {
      categorySlider.style.transition = 'none';
    } else {
      categorySlider.style.transition = 'transform 0.42s cubic-bezier(0.25, 1, 0.3, 1), width 0.42s cubic-bezier(0.25, 1, 0.3, 1), height 0.42s cubic-bezier(0.25, 1, 0.3, 1), opacity 0.25s ease';
    }

    categorySlider.style.width = `${width}px`;
    categorySlider.style.height = `${height}px`;
    categorySlider.style.transform = `translate3d(${left}px, ${top}px, 0)`;
    categorySlider.classList.add('visible');

    if (!animated) {
      void categorySlider.offsetWidth; // Force repaint
      categorySlider.style.transition = 'transform 0.42s cubic-bezier(0.25, 1, 0.3, 1), width 0.42s cubic-bezier(0.25, 1, 0.3, 1), height 0.42s cubic-bezier(0.25, 1, 0.3, 1), opacity 0.25s ease';
    }
  }

  // Helper: Create card element from API JSON
  function createCardElement(m) {
    const wrapper = document.createElement('a');
    wrapper.href = `/movie/${m.id}/`;
    wrapper.className = 'movie-card-link-wrapper';
    wrapper.id = `movie-card-link-${m.id}`;
    wrapper.setAttribute('data-id', m.id);
    wrapper.setAttribute('data-category', m.category);
    wrapper.setAttribute('data-title', (m.title || '').toLowerCase());
    wrapper.setAttribute('data-director', (m.director || '').toLowerCase());
    wrapper.setAttribute('data-cast', (m.cast || '').toLowerCase());
    wrapper.setAttribute('data-genre', (m.genre || '').toLowerCase());
    wrapper.setAttribute('data-year', m.release_year);
    wrapper.setAttribute('data-cinema', m.cinema_count);
    wrapper.setAttribute('data-votes', m.total_votes);

    wrapper.innerHTML = `
      <article class="movie-card clean-card compact-card" id="movie-card-${m.id}">
        <div class="card-media">
          <img src="${m.poster_url}" alt="Poster for ${m.title}" class="movie-poster" loading="lazy">
          <div class="poster-overlay-top">
            <span class="category-tag tag-${m.category}">${m.category_display}</span>
          </div>
        </div>
        <div class="card-info-lower">
          <h2 class="movie-title">${escapeHtml(m.title)}</h2>
          <div class="movie-meta-bottom">
            <span class="content-type-pill">${escapeHtml(m.content_type_display || 'Movie')}</span>
            <span class="meta-dot">•</span>
            <span class="release-date-text">${m.release_year}</span>
          </div>
        </div>
      </article>
    `;
    return wrapper;
  }

  // Ensure movies for category are available in DOM
  async function ensureCategoryMoviesLoaded(category) {
    if (!moviesGrid) return;
    const existing = document.querySelectorAll(`.movie-card-link-wrapper[data-category="${category}"]`);
    if (category !== 'all' && existing.length > 0) return;
    if (category === 'all' && document.querySelectorAll('.movie-card-link-wrapper').length >= 15) return;

    try {
      const url = category === 'all' ? '/api/movies/' : `/api/movies/?category=${category}`;
      const res = await fetch(url);
      if (!res.ok) return;
      const data = await res.json();
      if (!data.movies) return;

      data.movies.forEach(m => {
        if (!document.getElementById(`movie-card-link-${m.id}`)) {
          const cardEl = createCardElement(m);
          moviesGrid.appendChild(cardEl);
        }
      });
    } catch (e) {
      console.warn('Could not fetch movies for category:', e);
    }
  }

  // Filter movies by category and current search
  async function filterAndDisplayMovies(animatedGrid = true) {
    await ensureCategoryMoviesLoaded(currentCategory);
    const cards = Array.from(document.querySelectorAll('.movie-card-link-wrapper'));
    const query = searchInput ? searchInput.value.toLowerCase().trim() : '';
    let visible = 0;

    const performFilter = () => {
      cards.forEach(card => {
        const cardCategory = card.getAttribute('data-category') || '';
        const catMatch = (currentCategory === 'all' || cardCategory === currentCategory);

        let searchMatch = true;
        if (query) {
          const title = (card.getAttribute('data-title') || '').toLowerCase();
          const cast = (card.getAttribute('data-cast') || '').toLowerCase();
          const director = (card.getAttribute('data-director') || '').toLowerCase();
          const genre = (card.getAttribute('data-genre') || '').toLowerCase();
          searchMatch = title.includes(query) || cast.includes(query) || director.includes(query) || genre.includes(query);
        }

        if (catMatch && searchMatch) {
          card.style.display = 'flex';
          visible++;
        } else {
          card.style.display = 'none';
        }
      });

      if (visibleCountEl) visibleCountEl.textContent = visible;
      if (emptyStateEl) emptyStateEl.style.display = (visible === 0) ? 'flex' : 'none';

      // Update Section Heading
      if (activeHeadingEl) {
        const names = {
          'all': 'All Indian Movies',
          'hindi': 'Hindi Cinema Movies',
          'telugu': 'Telugu Cinema Movies',
          'tamil': 'Tamil Cinema Movies',
          'bengali': 'Bengali Cinema Movies',
          'kannada': 'Kannada Cinema Movies',
          'malayalam': 'Malayalam Cinema Movies',
          'punjabi': 'Punjabi Cinema Movies'
        };
        activeHeadingEl.textContent = names[currentCategory] || `${currentCategory.charAt(0).toUpperCase() + currentCategory.slice(1)} Movies`;
      }

      if (moviesGrid && animatedGrid) {
        moviesGrid.style.opacity = '1';
        moviesGrid.style.transform = 'translateY(0)';
      }
    };

    if (moviesGrid && animatedGrid) {
      moviesGrid.style.opacity = '0.35';
      moviesGrid.style.transform = 'translateY(4px)';
      moviesGrid.style.transition = 'opacity 0.18s ease, transform 0.18s ease';
      setTimeout(performFilter, 140);
    } else {
      performFilter();
    }
  }

  // Initialize sliding glass bar
  if (categoryList && categorySlider && categoryTabs.length > 0) {
    categoryList.classList.add('has-slider');

    // Initial position without animation
    const activeTab = categoryTabs.find(t => t.classList.contains('active')) || categoryTabs[0];
    setTimeout(() => {
      updateGlassSlider(activeTab, false);
    }, 40);

    // Click handler with smooth glide
    categoryTabs.forEach(tab => {
      tab.addEventListener('click', (e) => {
        e.preventDefault();
        if (tab.classList.contains('active')) return;

        // Switch active tab
        categoryTabs.forEach(t => {
          t.classList.remove('active');
          t.setAttribute('aria-selected', 'false');
        });
        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');

        // Smoothly glide the glass layer to this tab!
        updateGlassSlider(tab, true);

        // Update category and filter movies
        currentCategory = tab.getAttribute('data-category') || 'all';
        filterAndDisplayMovies(true);

        // Update browser URL without reload
        const newUrl = currentCategory === 'all' ? '/' : `/?category=${currentCategory}`;
        window.history.pushState({ category: currentCategory }, '', newUrl);
      });
    });

    // Handle browser Back / Forward buttons
    window.addEventListener('popstate', () => {
      const urlParams = new URLSearchParams(window.location.search);
      const cat = urlParams.get('category') || 'all';
      currentCategory = cat;

      const targetTab = categoryTabs.find(t => t.getAttribute('data-category') === cat) || categoryTabs[0];
      categoryTabs.forEach(t => {
        t.classList.remove('active');
        t.setAttribute('aria-selected', 'false');
      });
      targetTab.classList.add('active');
      targetTab.setAttribute('aria-selected', 'true');

      updateGlassSlider(targetTab, true);
      filterAndDisplayMovies(true);
    });

    // Window resize tracking
    window.addEventListener('resize', () => {
      const active = categoryTabs.find(t => t.classList.contains('active'));
      if (active) {
        updateGlassSlider(active, false);
      }
    });

    // Font load readiness
    if (document.fonts) {
      document.fonts.ready.then(() => {
        const active = categoryTabs.find(t => t.classList.contains('active'));
        if (active) {
          updateGlassSlider(active, false);
        }
      });
    }
  }

  // =========================================================================
  // HOME PAGE: SEARCH & CLIENT-SIDE SORTING
  // =========================================================================
  if (searchInput && movieCards.length > 0) {
    searchInput.addEventListener('input', () => {
      const query = searchInput.value;
      if (clearSearchBtn) {
        clearSearchBtn.style.display = query ? 'block' : 'none';
      }
      filterAndDisplayMovies(false);
    });

    if (clearSearchBtn) {
      clearSearchBtn.addEventListener('click', () => {
        searchInput.value = '';
        clearSearchBtn.style.display = 'none';
        filterAndDisplayMovies(false);
        searchInput.focus();
      });
    }

    if (sortDropdown) {
      sortDropdown.addEventListener('change', (e) => {
        const sortVal = e.target.value;
        const cardsArray = Array.from(movieCards);
        cardsArray.sort((a, b) => {
          if (sortVal === 'peak_cinema' || sortVal === 'cinema') {
            const valB = parseInt(b.getAttribute('data-peak-cinema') || b.getAttribute('data-cinema') || '0', 10);
            const valA = parseInt(a.getAttribute('data-peak-cinema') || a.getAttribute('data-cinema') || '0', 10);
            return valB - valA;
          } else if (sortVal === 'votes') {
            return parseInt(b.getAttribute('data-votes') || '0', 10) - parseInt(a.getAttribute('data-votes') || '0', 10);
          } else if (sortVal === 'year') {
            return parseInt(b.getAttribute('data-year') || '0', 10) - parseInt(a.getAttribute('data-year') || '0', 10);
          } else {
            return 0; // Keep current interleaved order
          }
        });
        cardsArray.forEach(c => moviesGrid.appendChild(c));
      });
    }
  }

  // =========================================================================
  // DETAIL PAGE: VERDICT BUTTONS (5 Ratings)
  // =========================================================================
  const verdictMeta = {
    'peak_cinema': { label: 'Peak Cinema', badgeClass: 'pill-peak-cinema', type: 'cinema' },
    'perfect': { label: 'perfect', badgeClass: 'pill-perfect', type: 'perfect' },
    'its_alright': { label: 'Its Alright', badgeClass: 'pill-alright', type: 'ok' },
    'why': { label: 'Why ??', badgeClass: 'pill-why', type: 'why' },
    'skip_skip_skip': { label: 'Skip Skip Skip', badgeClass: 'pill-skip', type: 'skip' },
    // Legacy fallbacks
    'cinema': { label: 'Peak Cinema', badgeClass: 'pill-peak-cinema', type: 'cinema' },
    'ok_good': { label: 'Its Alright', badgeClass: 'pill-alright', type: 'ok' },
    'skip_it': { label: 'Skip Skip Skip', badgeClass: 'pill-skip', type: 'skip' }
  };

  const detailVerdictBtns = document.querySelectorAll('.detail-verdict-btn');
  detailVerdictBtns.forEach(btn => {
    btn.addEventListener('click', async () => {
      const movieId = btn.getAttribute('data-movie-id');
      const verdict = btn.getAttribute('data-verdict');

      // Check authentication gate!
      if (!window.IS_AUTHENTICATED) {
        window.PENDING_RATING_BTN = btn;
        if (typeof window.openAuthModal === 'function') {
          window.openAuthModal('signin', 'Please sign in or create an account to rate this movie!');
        }
        return;
      }

      detailVerdictBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');

      const info = verdictMeta[verdict] || { label: verdict, type: 'cinema' };

      try {
        const response = await fetch(`/api/movies/${movieId}/react/`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
          },
          body: JSON.stringify({ verdict: verdict })
        });

        if (response.status === 401) {
          window.IS_AUTHENTICATED = false;
          window.PENDING_RATING_BTN = btn;
          if (typeof window.openAuthModal === 'function') {
            window.openAuthModal('signin', 'Your session expired. Please sign in again to rate.');
          }
          return;
        }

        if (!response.ok) throw new Error('Failed to record verdict');

        const data = await response.json();

        // Update all 5 counts
        const countPeak = document.getElementById(`count-peak_cinema-${movieId}`);
        const countPerf = document.getElementById(`count-perfect-${movieId}`);
        const countAlr = document.getElementById(`count-its_alright-${movieId}`);
        const countWhy = document.getElementById(`count-why-${movieId}`);
        const countSkip = document.getElementById(`count-skip_skip_skip-${movieId}`);
        const totalVotesCountEl = document.getElementById('totalVotesCount');
        const dominantLeaderEl = document.getElementById('dominantLeader');

        if (countPeak) countPeak.textContent = data.peak_cinema_count;
        if (countPerf) countPerf.textContent = data.perfect_count;
        if (countAlr) countAlr.textContent = data.its_alright_count;
        if (countWhy) countWhy.textContent = data.why_count;
        if (countSkip) countSkip.textContent = data.skip_skip_skip_count;
        if (totalVotesCountEl) totalVotesCountEl.textContent = data.total_votes;

        if (dominantLeaderEl && data.dominant_verdict) {
          dominantLeaderEl.innerHTML = `Current Consensus: <strong>${data.dominant_verdict.label}</strong>`;
        }

        const emptyPlaceholder = document.getElementById(`barEmptyPlaceholder-${movieId}`);
        if (emptyPlaceholder) emptyPlaceholder.style.display = 'none';

        const interestedEl = document.querySelector('.engagement-chip .interested-text');
        if (interestedEl && data.total_votes !== undefined) {
          interestedEl.textContent = `${data.total_votes} vote${data.total_votes === 1 ? '' : 's'}`;
        }

        // Update progress bar with 5 segments
        const bar = document.getElementById(`verdict-bar-${movieId}`);
        if (bar && data.percentages) {
          const barPeak = bar.querySelector('.bar-peak-cinema');
          const barPerf = bar.querySelector('.bar-perfect');
          const barAlr = bar.querySelector('.bar-alright');
          const barWhy = bar.querySelector('.bar-why');
          const barSkip = bar.querySelector('.bar-skip');

          const p = data.percentages;
          if (barPeak) {
            barPeak.style.width = `${p.peak_cinema}%`;
            barPeak.textContent = p.peak_cinema > 8 ? `${p.peak_cinema}%` : '';
          }
          if (barPerf) {
            barPerf.style.width = `${p.perfect}%`;
            barPerf.textContent = p.perfect > 8 ? `${p.perfect}%` : '';
          }
          if (barAlr) {
            barAlr.style.width = `${p.its_alright}%`;
            barAlr.textContent = p.its_alright > 8 ? `${p.its_alright}%` : '';
          }
          if (barWhy) {
            barWhy.style.width = `${p.why}%`;
            barWhy.textContent = p.why > 8 ? `${p.why}%` : '';
          }
          if (barSkip) {
            barSkip.style.width = `${p.skip_skip_skip}%`;
            barSkip.textContent = p.skip_skip_skip > 8 ? `${p.skip_skip_skip}%` : '';
          }
        }

        saveUserVote(movieId, verdict);
        const msg = data.is_updated ? `Verdict updated to "${info.label}"!` : `You voted "${info.label}"!`;
        showToast(msg, info.type);

      } catch (err) {
        console.error('Error recording verdict:', err);
        showToast('Could not register vote. Please try again.', 'skip');
      }
    });
  });

  // =========================================================================
  // DETAIL PAGE: REVIEW SUBMISSION FORM
  // =========================================================================
  if (detailReviewForm) {
    detailReviewForm.addEventListener('submit', async (e) => {
      e.preventDefault();

      // Check authentication gate!
      if (!window.IS_AUTHENTICATED) {
        if (typeof window.openAuthModal === 'function') {
          window.openAuthModal('signin', 'Please sign in or create an account to post your review!');
        }
        return;
      }

      const movieId = document.getElementById('detailMovieId').value;
      const userName = window.CURRENT_USER || document.getElementById('detailReviewerName')?.value.trim() || 'Cinephile';
      const comment = document.getElementById('detailReviewComment').value.trim();
      const verdictEl = detailReviewForm.querySelector('input[name="verdict_choice"]:checked');
      const verdict = verdictEl ? verdictEl.value : 'peak_cinema';
      const submitBtn = document.getElementById('detailSubmitReviewBtn');

      submitBtn.disabled = true;
      submitBtn.textContent = 'Posting...';

      try {
        const response = await fetch(`/api/movies/${movieId}/reviews/`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
          },
          body: JSON.stringify({
            verdict: verdict,
            comment: comment
          })
        });

        if (response.status === 401) {
          window.IS_AUTHENTICATED = false;
          if (typeof window.openAuthModal === 'function') {
            window.openAuthModal('signin', 'Your session expired. Please sign in again.');
          }
          return;
        }

        if (!response.ok) throw new Error('Failed to post review');

        const data = await response.json();

        // Update all 5 counts
        const countPeak = document.getElementById(`count-peak_cinema-${movieId}`);
        const countPerf = document.getElementById(`count-perfect-${movieId}`);
        const countAlr = document.getElementById(`count-its_alright-${movieId}`);
        const countWhy = document.getElementById(`count-why-${movieId}`);
        const countSkip = document.getElementById(`count-skip_skip_skip-${movieId}`);
        const totalVotesCountEl = document.getElementById('totalVotesCount');

        if (countPeak) countPeak.textContent = data.peak_cinema_count;
        if (countPerf) countPerf.textContent = data.perfect_count;
        if (countAlr) countAlr.textContent = data.its_alright_count;
        if (countWhy) countWhy.textContent = data.why_count;
        if (countSkip) countSkip.textContent = data.skip_skip_skip_count;
        if (totalVotesCountEl) totalVotesCountEl.textContent = data.total_votes;

        // Add or update review in feed
        const reviewsFeed = document.getElementById('detailReviewsList');
        const noNotice = document.getElementById('noReviewsNotice');
        if (noNotice) noNotice.remove();

        const meta = verdictMeta[verdict] || { label: verdict, badgeClass: 'pill-peak-cinema' };
        const badgeClass = meta.badgeClass;
        const badgeLabel = meta.label;

        // If comment was provided, display in list
        if (data.review && data.review.comment) {
          // Remove any existing review item from this same user to maintain single review
          const existingUserItem = reviewsFeed ? Array.from(reviewsFeed.querySelectorAll('.review-item')).find(item => {
            const nameEl = item.querySelector('.reviewer-name');
            return nameEl && nameEl.textContent.trim().toLowerCase() === (data.review.user_name || '').toLowerCase();
          }) : null;

          if (existingUserItem) {
            existingUserItem.remove();
          }

          const reviewEl = document.createElement('div');
          reviewEl.className = 'review-item';
          reviewEl.innerHTML = `
            <div class="review-item-header">
              <span class="reviewer-name">${escapeHtml(data.review.user_name)}</span>
              <span class="review-verdict-badge ${badgeClass}">${badgeLabel}</span>
            </div>
            <p class="review-comment-text">${escapeHtml(data.review.comment)}</p>
            <span class="review-date">Just now</span>
          `;
          if (reviewsFeed) {
            reviewsFeed.prepend(reviewEl);
          }
        }

        // Highlight matching verdict button
        detailVerdictBtns.forEach(b => {
          if (b.getAttribute('data-verdict') === verdict) {
            b.classList.add('active');
          } else {
            b.classList.remove('active');
          }
        });
        saveUserVote(movieId, verdict);

        const noticeTag = document.querySelector('.existing-review-tag');
        if (!noticeTag) {
          const infoBox = document.querySelector('.auth-reviewer-info');
          if (infoBox) {
            const tag = document.createElement('span');
            tag.className = 'existing-review-tag';
            tag.textContent = 'You already reviewed this movie (will update)';
            infoBox.appendChild(tag);
          }
        }
        submitBtn.textContent = 'Update Your Review';

        showToast(data.is_new ? 'Your verdict and review have been posted!' : 'Your review has been updated!', 'cinema');

      } catch (err) {
        console.error('Error posting review:', err);
        showToast('Error posting review. Please try again.', 'skip');
      } finally {
        submitBtn.disabled = false;
      }
    });
  }

  // =========================================================================
  // CINEMATIC TRAILER LIGHTBOX MODAL EVENT LISTENERS
  // =========================================================================
  const trailerModal = document.getElementById('trailerModal');
  const modalTrailerIframe = document.getElementById('modalTrailerIframe');

  // Handle native dialog close (Esc key, form method="dialog")
  if (trailerModal) {
    trailerModal.addEventListener('close', () => {
      if (modalTrailerIframe) {
        modalTrailerIframe.src = '';
      }
      trailerModal.returnValue = '';
    });

    // Light-dismiss fallback for browsers without native 'closedby' attribute support
    if (!('closedBy' in HTMLDialogElement.prototype)) {
      const outside = (e, dialog) => {
        const r = dialog.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      let pressedOutside = false;
      trailerModal.addEventListener('pointerdown', (e) => {
        pressedOutside = outside(e, trailerModal);
      });
      trailerModal.addEventListener('pointerup', (e) => {
        if (pressedOutside && outside(e, trailerModal)) {
          window.closeTrailerModal();
        }
      });
    }
  }

  window.scrollToReviews = function() {
    const rev = document.getElementById('reviewsSection');
    if (rev) rev.scrollIntoView({ behavior: 'smooth' });
  };

  window.shareMovie = function() {
    if (navigator.share) {
      navigator.share({
        title: document.title,
        url: window.location.href
      }).catch(() => {});
    } else {
      navigator.clipboard.writeText(window.location.href);
      showToast('Link copied to clipboard!', 'cinema');
    }
  };

  // =========================================================================
  // USER AUTHENTICATION & MODAL CONTROLS (Sign In / Register)
  // =========================================================================
  const authModal = document.getElementById('authModal');
  const signInForm = document.getElementById('signInForm');
  const signUpForm = document.getElementById('signUpForm');

  // Light-dismiss & backdrop click for Auth Modal
  if (authModal) {
    authModal.addEventListener('close', () => {
      authModal.returnValue = '';
    });

    if (!('closedBy' in HTMLDialogElement.prototype)) {
      const outsideModal = (e, dialog) => {
        const r = dialog.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      let pressedOutsideAuth = false;
      authModal.addEventListener('pointerdown', (e) => {
        pressedOutsideAuth = outsideModal(e, authModal);
      });
      authModal.addEventListener('pointerup', (e) => {
        if (pressedOutsideAuth && outsideModal(e, authModal)) {
          window.closeAuthModal();
        }
      });
    }
  }

  function updateHeaderAuthState(username) {
    const authArea = document.getElementById('headerAuthArea');
    if (authArea) {
      authArea.innerHTML = `
        <div class="user-profile-menu">
          <span class="user-greeting">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            <strong class="auth-username">${escapeHtml(username)}</strong>
          </span>
          <a href="/logout/?next=${encodeURIComponent(window.location.pathname)}" class="btn-auth-logout" id="headerLogoutBtn" title="Log out">Sign Out</a>
        </div>
      `;
    }
    const postingBadge = document.getElementById('postingAsUser');
    if (postingBadge) {
      postingBadge.textContent = username;
    }
    const gateBanner = document.querySelector('.auth-gate-banner');
    if (gateBanner) {
      gateBanner.style.display = 'none';
    }
    const reviewerNameInput = document.getElementById('detailReviewerName');
    if (reviewerNameInput) {
      reviewerNameInput.value = username;
    }
  }

  // Sign In Form Submission
  if (signInForm) {
    signInForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const submitBtn = document.getElementById('signInSubmitBtn');
      const errorBox = document.getElementById('signInError');
      const usernameInput = document.getElementById('loginUsername');
      const passwordInput = document.getElementById('loginPassword');

      if (errorBox) errorBox.style.display = 'none';
      submitBtn.disabled = true;
      submitBtn.textContent = 'Signing in...';

      try {
        const res = await fetch('/api/auth/login/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
          },
          body: JSON.stringify({
            username: usernameInput.value.trim(),
            password: passwordInput.value
          })
        });

        const data = await res.json();
        if (!res.ok || !data.success) {
          throw new Error(data.error || 'Login failed. Please check your credentials.');
        }

        window.IS_AUTHENTICATED = true;
        window.CURRENT_USER = data.user.username;
        updateHeaderAuthState(data.user.username);
        window.closeAuthModal();
        showToast(data.message || `Welcome back, ${data.user.username}!`, 'cinema');

        // Automatically trigger pending verdict vote if user had clicked one
        if (window.PENDING_RATING_BTN) {
          const btn = window.PENDING_RATING_BTN;
          window.PENDING_RATING_BTN = null;
          btn.click();
        }

      } catch (err) {
        if (errorBox) {
          errorBox.textContent = err.message;
          errorBox.style.display = 'block';
        }
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Sign In';
      }
    });
  }

  // Sign Up / Register Form Submission
  if (signUpForm) {
    signUpForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const submitBtn = document.getElementById('signUpSubmitBtn');
      const errorBox = document.getElementById('signUpError');
      const username = document.getElementById('registerUsername').value.trim();
      const email = document.getElementById('registerEmail').value.trim();
      const password = document.getElementById('registerPassword').value;
      const confirmPassword = document.getElementById('registerConfirmPassword').value;

      if (errorBox) errorBox.style.display = 'none';

      if (password !== confirmPassword) {
        if (errorBox) {
          errorBox.textContent = 'Passwords do not match.';
          errorBox.style.display = 'block';
        }
        return;
      }

      submitBtn.disabled = true;
      submitBtn.textContent = 'Creating Account...';

      try {
        const res = await fetch('/api/auth/register/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
          },
          body: JSON.stringify({
            username: username,
            email: email,
            password: password,
            confirm_password: confirmPassword
          })
        });

        const data = await res.json();
        if (!res.ok || !data.success) {
          throw new Error(data.error || 'Registration failed.');
        }

        window.IS_AUTHENTICATED = true;
        window.CURRENT_USER = data.user.username;
        updateHeaderAuthState(data.user.username);
        window.closeAuthModal();
        showToast(`Account created! Welcome, ${data.user.username}!`, 'cinema');

        // Automatically trigger pending verdict vote if user had clicked one
        if (window.PENDING_RATING_BTN) {
          const btn = window.PENDING_RATING_BTN;
          window.PENDING_RATING_BTN = null;
          btn.click();
        }

      } catch (err) {
        if (errorBox) {
          errorBox.textContent = err.message;
          errorBox.style.display = 'block';
        }
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Create Account & Join';
      }
    });
  }

  function escapeHtml(text) {
    if (!text) return '';
    const map = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' };
    return text.replace(/[&<>"']/g, m => map[m]);
  }

  // Init
  restoreSavedVotes();
});
