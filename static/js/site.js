(() => {
  'use strict';

  // -------------------------------------------------------
  // 1. Экспертно.by-style Mega-Menu & Mobile Accordion Drawer
  // -------------------------------------------------------
  const header = document.getElementById('site-header');
  const megaNavItem = document.getElementById('mega-nav-item');
  const megaTrigger = document.getElementById('mega-trigger');
  const megaMenu = document.getElementById('mega-menu');

  if (megaNavItem && megaTrigger && megaMenu) {
    let closeTimer = null;
    let openedByHover = false;

    const openMega = (viaHover = false) => {
      clearTimeout(closeTimer);
      megaMenu.hidden = false;
      megaTrigger.setAttribute('aria-expanded', 'true');
      openedByHover = viaHover;
    };

    const closeMega = () => {
      clearTimeout(closeTimer);
      megaMenu.hidden = true;
      megaTrigger.setAttribute('aria-expanded', 'false');
      openedByHover = false;
    };

    const activateCategory = (slug) => {
      megaMenu.querySelectorAll('[data-mega-cat]').forEach((tab) => {
        const match = tab.dataset.megaCat === slug;
        tab.classList.toggle('is-active', match);
        tab.setAttribute('aria-selected', String(match));
      });
      megaMenu.querySelectorAll('[data-mega-panel]').forEach((panel) => {
        const match = panel.dataset.megaPanel === slug;
        panel.hidden = !match;
        panel.classList.toggle('is-hidden', !match);
      });
    };

    megaNavItem.addEventListener('pointerenter', (e) => {
      if (e.pointerType !== 'touch' && window.matchMedia('(hover: hover)').matches) {
        if (megaMenu.hidden) openMega(true);
        else clearTimeout(closeTimer);
      }
    });

    megaNavItem.addEventListener('pointerleave', (e) => {
      if (e.pointerType !== 'touch' && window.matchMedia('(hover: hover)').matches) {
        closeTimer = setTimeout(closeMega, 120);
      }
    });

    megaTrigger.addEventListener('click', (e) => {
      if (megaMenu.hidden) {
        openMega(false);
      } else if (openedByHover && e.detail > 0) {
        // First pointer click while already open from hover pins the menu instead of collapsing it
        openedByHover = false;
      } else {
        closeMega();
      }
    });

    megaMenu.querySelectorAll('[data-mega-cat]').forEach((tab) => {
      tab.addEventListener('mouseenter', () => activateCategory(tab.dataset.megaCat));
      tab.addEventListener('focus', () => activateCategory(tab.dataset.megaCat));
    });

    document.addEventListener('click', (e) => {
      if (!megaMenu.hidden && !megaNavItem.contains(e.target)) {
        closeMega();
      }
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && !megaMenu.hidden) {
        closeMega();
        megaTrigger.focus();
      }
    });
  }

  // Mobile Drawer + nested Services accordion
  const mobileToggle = document.getElementById('mobile-menu-toggle');
  const mobileDrawer = document.getElementById('mobile-drawer');
  const mobileServicesToggle = document.getElementById('mobile-services-toggle');
  const mobileServicesList = document.getElementById('mobile-services-list');

  if (mobileToggle && mobileDrawer) {
    const iconOpen = mobileToggle.querySelector('.icon-open');
    const iconClose = mobileToggle.querySelector('.icon-close');

    const setMobileOpen = (open) => {
      mobileDrawer.hidden = !open;
      mobileToggle.setAttribute('aria-expanded', String(open));
      mobileToggle.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
      if (iconOpen && iconClose) {
        iconOpen.hidden = open;
        iconClose.hidden = !open;
      }
    };

    mobileToggle.addEventListener('click', () => {
      setMobileOpen(mobileDrawer.hidden);
    });

    mobileDrawer.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => setMobileOpen(false));
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && !mobileDrawer.hidden) {
        setMobileOpen(false);
        mobileToggle.focus();
      }
    });
  }

  if (mobileServicesToggle && mobileServicesList) {
    mobileServicesToggle.addEventListener('click', () => {
      const nextOpen = mobileServicesList.hidden;
      mobileServicesList.hidden = !nextOpen;
      mobileServicesToggle.setAttribute('aria-expanded', String(nextOpen));
    });

    mobileServicesList.querySelectorAll('[data-mobile-cat]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const slug = btn.dataset.mobileCat;
        const targetPanel = mobileServicesList.querySelector(`[data-mobile-cat-panel="${slug}"]`);
        if (!targetPanel) return;
        const willOpen = targetPanel.hidden;

        mobileServicesList.querySelectorAll('[data-mobile-cat]').forEach((b) => {
          b.setAttribute('aria-expanded', 'false');
        });
        mobileServicesList.querySelectorAll('[data-mobile-cat-panel]').forEach((p) => {
          p.hidden = true;
        });

        targetPanel.hidden = !willOpen;
        btn.setAttribute('aria-expanded', String(willOpen));
      });
    });
  }

  // Sticky header elevation
  if (header) {
    const sentinel = document.createElement('div');
    sentinel.setAttribute('aria-hidden', 'true');
    sentinel.style.cssText = 'position:absolute;top:0;left:0;width:1px;height:1px;pointer-events:none;';
    document.body.prepend(sentinel);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(
        ([entry]) => header.classList.toggle('is-stuck', !entry.isIntersecting),
        { threshold: [1] },
      ).observe(sentinel);
    }
  }

  // -------------------------------------------------------
  // 2. Native Modal Dialogs + Invoker Fallback
  // -------------------------------------------------------
  const leadDialog = document.getElementById('lead-modal');
  if (leadDialog) {
    if (!('commandForElement' in HTMLButtonElement.prototype)) {
      document.addEventListener('click', (event) => {
        const trigger = event.target.closest('[commandfor]');
        if (!trigger) return;
        const target = document.getElementById(trigger.getAttribute('commandfor'));
        if (!(target instanceof HTMLDialogElement)) return;
        const cmd = trigger.getAttribute('command');
        if (cmd === 'show-modal' && !target.open) target.showModal();
        if (cmd === 'close' && target.open) target.close();
      });
    }

    if (!('closedBy' in HTMLDialogElement.prototype)) {
      let pressedOutside = false;
      const outside = (e) => {
        const r = leadDialog.getBoundingClientRect();
        return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
      };
      leadDialog.addEventListener('pointerdown', (e) => {
        pressedOutside = outside(e);
      });
      leadDialog.addEventListener('pointerup', (e) => {
        if (pressedOutside && outside(e) && leadDialog.open) leadDialog.close();
      });
    }
  }

  // -------------------------------------------------------
  // 3. Accessible Form Validation & Live Error Announcer
  // -------------------------------------------------------
  const announcer = document.createElement('div');
  announcer.setAttribute('aria-live', 'polite');
  announcer.classList.add('visually-hidden');
  document.body.append(announcer);

  let announceTimer;
  let announcedField;
  const flagged = new WeakSet();
  const announced = new WeakSet();
  const supportsUserInvalid = CSS.supports('selector(:user-invalid)');

  const linkError = (el, shown) => {
    const errorId = el.dataset.error;
    if (!errorId) return;
    const ids = (el.getAttribute('aria-describedby') || '')
      .split(/\s+/)
      .filter((id) => id && id !== errorId);
    if (shown) ids.push(errorId);
    if (ids.length) el.setAttribute('aria-describedby', ids.join(' '));
    else el.removeAttribute('aria-describedby');
  };

  const announceError = (el) => {
    const error = document.getElementById(el.dataset.error);
    if (!error) return;
    const label = el.labels?.[0] ? `${el.labels[0].textContent.trim()}: ` : '';
    clearTimeout(announceTimer);
    announcer.textContent = '';
    announcedField = el;
    announceTimer = setTimeout(() => {
      announcer.textContent = label + error.textContent.trim();
    }, 450);
  };

  const syncAria = (el, shouldAnnounce = false) => {
    if (!el.matches?.('input, select, textarea')) return;
    if (el.closest('.honeypot-field')) return;
    const isInvalid = supportsUserInvalid
      ? el.matches(':user-invalid')
      : el.classList.contains('user-invalid-fallback');

    if (isInvalid) {
      if (shouldAnnounce && !announced.has(el)) {
        announceError(el);
        announced.add(el);
      }
      el.setAttribute('aria-invalid', 'true');
      linkError(el, true);
      flagged.add(el);
    } else if (flagged.has(el) || el.getAttribute('aria-invalid') !== 'true') {
      el.setAttribute('aria-invalid', 'false');
      linkError(el, false);
      flagged.delete(el);
      announced.delete(el);
      if (announcedField === el) {
        clearTimeout(announceTimer);
        announcer.textContent = '';
      }
    }
  };

  document.querySelectorAll('form input, form select, form textarea').forEach((el) => syncAria(el));

  if (!supportsUserInvalid) {
    const dirtyState = new WeakMap();
    document.addEventListener(
      'blur',
      (e) => {
        const el = e.target;
        if (!el.checkValidity) return;
        const st = dirtyState.get(el) || { touched: false };
        if (st.touched) el.classList.toggle('user-invalid-fallback', !el.validity.valid);
      },
      true,
    );
    document.addEventListener('input', (e) => {
      const el = e.target;
      if (!el.checkValidity) return;
      dirtyState.set(el, { touched: true });
      if (el.classList.contains('user-invalid-fallback')) {
        el.classList.toggle('user-invalid-fallback', !el.validity.valid);
      }
    });
    document.addEventListener(
      'invalid',
      (e) => {
        e.target.classList.add('user-invalid-fallback');
      },
      true,
    );
  }

  document.addEventListener('blur', (e) => syncAria(e.target, true), true);
  document.addEventListener('change', (e) => syncAria(e.target, true), true);
  document.addEventListener('input', (e) => {
    if (e.target.hasAttribute('aria-invalid')) syncAria(e.target);
  });
  document.addEventListener(
    'invalid',
    (e) => {
      announced.add(e.target);
      syncAria(e.target);
    },
    true,
  );

  // -------------------------------------------------------
  // 4. Progressive-Enhancement AJAX Submit for Modal Form
  // -------------------------------------------------------
  const modalForm = document.getElementById('modal-lead-form');
  const modalStatus = document.getElementById('modal-lead-status');
  if (modalForm && modalStatus) {
    modalForm.addEventListener('submit', async (event) => {
      if (!modalForm.checkValidity()) return;
      event.preventDefault();

      const submitBtn = modalForm.querySelector('button[type="submit"]');
      const originalText = submitBtn.textContent;
      submitBtn.disabled = true;
      submitBtn.textContent = 'Отправка…';
      modalStatus.hidden = true;
      modalStatus.className = 'alert';

      try {
        const formData = new FormData(modalForm);
        formData.set('source_page', window.location.pathname);

        const response = await fetch(modalForm.action, {
          method: 'POST',
          headers: { 'X-Requested-With': 'XMLHttpRequest' },
          body: formData,
        });
        const data = await response.json();

        if (response.ok && data.ok) {
          modalStatus.textContent = data.message;
          modalStatus.className = 'alert alert--success';
          modalStatus.hidden = false;
          window.parseTwemoji?.(modalStatus);
          modalForm.reset();
        } else {
          const firstErr = data.errors ? Object.values(data.errors).flat()[0] : null;
          modalStatus.textContent = firstErr || data.message || 'Ошибка при отправке заявки.';
          modalStatus.className = 'alert alert--error';
          modalStatus.hidden = false;
          window.parseTwemoji?.(modalStatus);
        }
      } catch {
        modalForm.submit();
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
      }
    });
  }
})();

// -------------------------------------------------------
// Service page: TOC highlights the section in view; collapsed on small screens
// -------------------------------------------------------
(() => {
  const toc = document.querySelector('[data-svc-toc]');
  if (!toc) return;
  if (window.matchMedia('(max-width: 1023px)').matches) toc.open = false;

  const links = new Map();
  toc.querySelectorAll('a[href^="#"]').forEach((a) => {
    const section = document.getElementById(a.getAttribute('href').slice(1));
    if (section) links.set(section, a);
  });
  if (!links.size) return;

  const sections = [...links.keys()];
  const list = toc.querySelector('.svc-toc__list');
  let ticking = false;
  const update = () => {
    ticking = false;
    const line = window.innerHeight * 0.3;
    let current = sections[0];
    sections.forEach((s) => {
      if (s.getBoundingClientRect().top <= line) current = s;
    });
    links.forEach((a, s) => {
      if (s === current) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
    // Keep the active item visible inside a scrollable TOC list (without moving the page)
    const active = links.get(current);
    const box = list.getBoundingClientRect();
    const r = active.getBoundingClientRect();
    if (list.scrollHeight > list.clientHeight && (r.top < box.top || r.bottom > box.bottom)) {
      list.scrollTop += r.top - box.top - box.height / 2;
    }
  };
  window.addEventListener('scroll', () => {
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  }, { passive: true });
  update();
})();

// -------------------------------------------------------
// Lightbox viewer for certificates and thank-you letter scans
// -------------------------------------------------------
(() => {
  const dialog = document.getElementById('media-lightbox');
  const imgEl = document.getElementById('lightbox-img');
  const titleEl = document.getElementById('lightbox-title');
  const captionEl = document.getElementById('lightbox-caption');
  const prevBtn = document.getElementById('lightbox-prev');
  const nextBtn = document.getElementById('lightbox-next');
  const closeBtn = document.getElementById('lightbox-close');
  if (!dialog || !imgEl) return;

  let activeGroup = [];
  let activeIndex = 0;

  const showItem = (index) => {
    if (!activeGroup.length) return;
    activeIndex = (index + activeGroup.length) % activeGroup.length;
    const btn = activeGroup[activeIndex];
    imgEl.src = btn.dataset.lightboxSrc || '';
    imgEl.alt = btn.dataset.lightboxTitle || 'Просмотр документа';
    if (titleEl) titleEl.textContent = btn.dataset.lightboxTitle || 'Просмотр документа';
    if (captionEl) captionEl.textContent = btn.dataset.lightboxCaption || '';
    const multi = activeGroup.length > 1;
    if (prevBtn) prevBtn.hidden = !multi;
    if (nextBtn) nextBtn.hidden = !multi;
  };

  document.addEventListener('click', (e) => {
    const trigger = e.target.closest('[data-lightbox-src]');
    if (!trigger) return;
    const group = trigger.dataset.lightboxGroup || 'default';
    activeGroup = [...document.querySelectorAll(`[data-lightbox-src][data-lightbox-group="${CSS.escape(group)}"]`)];
    const idx = activeGroup.indexOf(trigger);
    showItem(idx >= 0 ? idx : 0);
    if (typeof dialog.showModal === 'function') dialog.showModal();
    else dialog.setAttribute('open', '');
  });

  if (prevBtn) prevBtn.addEventListener('click', () => showItem(activeIndex - 1));
  if (nextBtn) nextBtn.addEventListener('click', () => showItem(activeIndex + 1));
  if (closeBtn) {
    closeBtn.addEventListener('click', () => {
      if (typeof dialog.close === 'function') dialog.close();
      else dialog.removeAttribute('open');
    });
  }

  if (!('closedBy' in HTMLDialogElement.prototype)) {
    let pressedOutside = false;
    const outside = (e) => {
      const r = dialog.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    dialog.addEventListener('pointerdown', (e) => { pressedOutside = outside(e); });
    dialog.addEventListener('pointerup', (e) => {
      if (pressedOutside && outside(e) && dialog.open) dialog.close();
    });
  }

  dialog.addEventListener('keydown', (e) => {
    if (activeGroup.length <= 1) return;
    if (e.key === 'ArrowLeft') showItem(activeIndex - 1);
    else if (e.key === 'ArrowRight') showItem(activeIndex + 1);
  });
})();

// -------------------------------------------------------
// Lite YouTube facade: mounts privacy-enhanced iframe on click
// -------------------------------------------------------
(() => {
  document.addEventListener('click', (e) => {
    const facade = e.target.closest('.video-facade[data-video-id]');
    if (!facade || facade.dataset.loaded === '1') return;
    const vid = facade.dataset.videoId;
    const title = facade.dataset.videoTitle || 'Видео ООО «АудитЭкоСервис»';
    const iframe = document.createElement('iframe');
    iframe.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(vid)}?autoplay=1&rel=0`;
    iframe.title = title;
    iframe.referrerPolicy = 'strict-origin-when-cross-origin';
    iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
    iframe.allowFullscreen = true;
    iframe.loading = 'eager';
    facade.dataset.loaded = '1';
    facade.replaceChildren(iframe);
  });
})();

// -------------------------------------------------------
// Trends horizontal roulette carousel (CSS scroll-snap + looping parking)
// -------------------------------------------------------
(() => {
  const carousels = document.querySelectorAll('[data-carousel]');
  if (!carousels.length) return;

  const supportsScrollEnd = 'onscrollend' in window;
  const reducedMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');

  carousels.forEach((root) => {
    const track = root.querySelector('[data-carousel-track]');
    const prevBtn = root.querySelector('[data-direction="previous"]');
    const nextBtn = root.querySelector('[data-direction="next"]');
    const markersNav = root.querySelector('[data-carousel-markers]');
    const statusEl = root.querySelector('[data-carousel-status]');
    if (!track) return;

    const slides = [...track.children];
    if (slides.length < 2) {
      if (prevBtn) prevBtn.hidden = true;
      if (nextBtn) nextBtn.hidden = true;
      if (markersNav) markersNav.hidden = true;
      return;
    }

    const canLoop = slides.length >= 3;
    const half = Math.floor(slides.length / 2);

    // Build marker buttons from slide metadata
    const markers = [];
    if (markersNav) {
      const frag = document.createDocumentFragment();
      slides.forEach((slide, idx) => {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'trends-carousel__marker';
        btn.setAttribute('aria-label', slide.dataset.markerName || `Слайд ${idx + 1}`);
        btn.dataset.slideIndex = String(idx);
        markers.push(btn);
        frag.append(btn);
      });
      markersNav.replaceChildren(frag);
    }

    let activeIndex = -1;
    let settledIndex = 0;
    let parkedCenter = null;
    let pendingIndex = null;
    let requestedFromScrollLeft = null;
    let scrollRaf = null;
    let scrollEndTimer = null;

    const slideCenterOffset = (slide) => {
      const trackRect = track.getBoundingClientRect();
      const slideRect = slide.getBoundingClientRect();
      return (slideRect.left + slideRect.width / 2) - (trackRect.left + trackRect.width / 2);
    };

    const nearestSlideIndex = () => {
      let bestIdx = 0;
      let bestDist = Infinity;
      for (let i = 0; i < slides.length; i += 1) {
        const dist = Math.abs(slideCenterOffset(slides[i]));
        if (dist < bestDist) {
          bestDist = dist;
          bestIdx = i;
        }
      }
      return bestIdx;
    };

    const getVisualSlides = () => {
      return slides
        .map((el, domIdx) => ({
          el,
          domIdx,
          order: Number(el.style.order || getComputedStyle(el).order) || 0,
        }))
        .sort((a, b) => (a.order - b.order) || (a.domIdx - b.domIdx));
    };

    const applySymmetricOrder = (centerIdx) => {
      const n = slides.length;
      slides.forEach((slide, i) => {
        const visualSlot = ((i - centerIdx + half + n) % n) - half;
        slide.style.order = String(visualSlot);
      });
      parkedCenter = centerIdx;
    };

    const setActiveMarker = (idx) => {
      if (idx === activeIndex) return;
      activeIndex = idx;
      markers.forEach((btn, i) => {
        if (i === idx) btn.setAttribute('aria-current', 'true');
        else btn.removeAttribute('aria-current');
      });
      slides.forEach((slide, i) => {
        slide.classList.toggle('is-active', i === idx);
      });
    };

    const updateFiniteButtons = (idx) => {
      if (canLoop || !prevBtn || !nextBtn) return;
      const prevDisabled = idx <= 0;
      const nextDisabled = idx >= slides.length - 1;
      if (prevDisabled && document.activeElement === prevBtn) nextBtn.focus();
      if (nextDisabled && document.activeElement === nextBtn) prevBtn.focus();
      prevBtn.disabled = prevDisabled;
      nextBtn.disabled = nextDisabled;
    };

    const compensateLayout = (mutate, anchorSlide, { lockOverflow = true } = {}) => {
      const beforeOffset = slideCenterOffset(anchorSlide);
      const prevSnap = track.style.scrollSnapType;
      const prevBehavior = track.style.scrollBehavior;
      track.style.scrollSnapType = 'none';
      track.style.scrollBehavior = 'auto';
      if (lockOverflow) track.style.overflowX = 'hidden';

      mutate();

      const afterOffset = slideCenterOffset(anchorSlide);
      const diff = afterOffset - beforeOffset;
      if (Math.abs(diff) > 0.5) track.scrollLeft += diff;

      track.style.scrollSnapType = prevSnap;
      track.style.scrollBehavior = prevBehavior;
      if (lockOverflow) {
        requestAnimationFrame(() => {
          requestAnimationFrame(() => {
            track.style.overflowX = '';
          });
        });
      }
    };

    const centerSlideInstantly = (slide) => {
      const prevSnap = track.style.scrollSnapType;
      const prevBehavior = track.style.scrollBehavior;
      track.style.scrollSnapType = 'none';
      track.style.scrollBehavior = 'auto';
      track.scrollLeft += slideCenterOffset(slide);
      track.style.scrollSnapType = prevSnap;
      track.style.scrollBehavior = prevBehavior;
    };

    const handleSettle = () => {
      const currentLeft = Math.round(track.scrollLeft);
      if (pendingIndex !== null && requestedFromScrollLeft !== null && currentLeft === requestedFromScrollLeft) {
        return;
      }

      const maxLeft = Math.max(0, track.scrollWidth - track.clientWidth);
      const atBoundary = currentLeft <= 1 || currentLeft >= maxLeft - 1;
      const nextIndex = (pendingIndex !== null && atBoundary)
        ? pendingIndex
        : nearestSlideIndex();

      pendingIndex = null;
      requestedFromScrollLeft = null;

      setActiveMarker(nextIndex);

      if (canLoop) {
        if (parkedCenter !== nextIndex) {
          compensateLayout(
            () => applySymmetricOrder(nextIndex),
            slides[nextIndex],
            { lockOverflow: true },
          );
        }
        if (atBoundary) centerSlideInstantly(slides[nextIndex]);
      } else {
        updateFiniteButtons(nextIndex);
      }

      if (nextIndex !== settledIndex) {
        settledIndex = nextIndex;
        if (statusEl) statusEl.textContent = `Слайд ${nextIndex + 1} из ${slides.length}`;
      }
    };

    const scrollToSlide = (targetIdx) => {
      const targetSlide = slides[targetIdx];
      if (!targetSlide) return;

      pendingIndex = targetIdx;
      setActiveMarker(targetIdx);

      requestedFromScrollLeft = Math.round(track.scrollLeft);
      const delta = slideCenterOffset(targetSlide);
      const maxLeft = Math.max(0, track.scrollWidth - track.clientWidth);
      const targetScrollLeft = Math.max(0, Math.min(maxLeft, track.scrollLeft + delta));

      if (Math.abs(targetScrollLeft - track.scrollLeft) < 1) {
        requestedFromScrollLeft = null;
        handleSettle();
        return;
      }

      track.scrollBy({
        left: delta,
        behavior: reducedMotionQuery.matches ? 'auto' : 'smooth',
      });

      if (!supportsScrollEnd) {
        clearTimeout(scrollEndTimer);
        scrollEndTimer = setTimeout(handleSettle, 160);
      }
    };

    function stepBy(dir) {
      const baseIndex = pendingIndex !== null ? pendingIndex : nearestSlideIndex();
      const visual = getVisualSlides();
      const vPos = visual.findIndex((item) => item.domIdx === baseIndex);
      if (vPos < 0) return;

      let nextVisualPos = vPos + dir;
      if (canLoop) {
        nextVisualPos = (nextVisualPos + visual.length) % visual.length;
      } else {
        nextVisualPos = Math.max(0, Math.min(visual.length - 1, nextVisualPos));
        if (nextVisualPos === vPos) return;
      }

      scrollToSlide(visual[nextVisualPos].domIdx);
    }

    if (prevBtn) prevBtn.addEventListener('click', () => stepBy(-1));
    if (nextBtn) nextBtn.addEventListener('click', () => stepBy(1));

    if (markersNav) {
      markersNav.addEventListener('click', (e) => {
        const btn = e.target.closest('button[data-slide-index]');
        if (!btn) return;
        const idx = Number(btn.dataset.slideIndex);
        if (!Number.isNaN(idx)) scrollToSlide(idx);
      });
    }

    track.addEventListener('keydown', (e) => {
      if (e.target !== track) return;
      if (e.key === 'ArrowLeft') {
        e.preventDefault();
        stepBy(-1);
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        stepBy(1);
      }
    });

    track.addEventListener('scroll', () => {
      if (pendingIndex === null && scrollRaf === null) {
        scrollRaf = requestAnimationFrame(() => {
          scrollRaf = null;
          setActiveMarker(nearestSlideIndex());
        });
      }
      if (!supportsScrollEnd) {
        clearTimeout(scrollEndTimer);
        scrollEndTimer = setTimeout(handleSettle, 120);
      }
    }, { passive: true });

    if (supportsScrollEnd) {
      track.addEventListener('scrollend', handleSettle);
    }

    // Initial silent setup: place slide 0 at visual center with symmetric neighbors on both sides
    if (canLoop) {
      applySymmetricOrder(0);
    } else {
      updateFiniteButtons(0);
    }
    centerSlideInstantly(slides[0]);
    setActiveMarker(0);
    settledIndex = 0;
  });
})();

// -------------------------------------------------------
// Reviews rubricator: switch category in place without jumping to page top
// -------------------------------------------------------
(() => {
  const rubricator = document.querySelector('.reviews-rubricator');
  const aside = document.querySelector('.reviews-aside');
  const main = document.querySelector('.reviews-main');
  if (!rubricator || !aside || !main) return;

  let activeController = null;
  const statusEl = document.createElement('div');
  statusEl.className = 'visually-hidden';
  statusEl.setAttribute('aria-live', 'polite');
  rubricator.append(statusEl);

  const getCategory = (href) => {
    try {
      return new URL(href, window.location.origin).searchParams.get('category') || '';
    } catch {
      return '';
    }
  };

  const syncActiveLink = (category) => {
    rubricator.querySelectorAll('.reviews-rubricator__link').forEach((link) => {
      if (getCategory(link.href) === category) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    });
  };

  const scrollInstantTo = (top) => {
    const root = document.documentElement;
    const prevBehavior = root.style.scrollBehavior;
    root.style.scrollBehavior = 'auto';
    window.scrollTo(0, top);
    root.style.scrollBehavior = prevBehavior;
  };

  const loadCategory = async (targetUrl, { pushHistory = true, preserveScroll = false } = {}) => {
    const cleanUrl = new URL(targetUrl, window.location.origin);
    cleanUrl.hash = '';
    const requestHref = `${cleanUrl.pathname}${cleanUrl.search}`;
    const category = cleanUrl.searchParams.get('category') || '';

    if (activeController) activeController.abort();
    const controller = new AbortController();
    activeController = controller;
    main.setAttribute('aria-busy', 'true');

    const asideStyle = getComputedStyle(aside);
    const isSticky = asideStyle.position === 'sticky';
    const stickyTop = isSticky ? (parseFloat(asideStyle.top) || 0) : 0;
    const mainDocTop = main.getBoundingClientRect().top + window.scrollY;
    const scrolledPastMainStart = window.scrollY > (mainDocTop - stickyTop + 1);

    try {
      const response = await fetch(requestHref, {
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
        signal: controller.signal,
      });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);

      const html = await response.text();
      if (controller.signal.aborted) return;

      const doc = new DOMParser().parseFromString(html, 'text/html');
      const nextMain = doc.querySelector('.reviews-main');
      if (!nextMain) throw new Error('Missing .reviews-main in response');

      const importedNodes = [...nextMain.children].map((node) => document.importNode(node, true));
      main.replaceChildren(...importedNodes);
      window.parseTwemoji?.(main);
      syncActiveLink(category);

      if (doc.title) document.title = doc.title;
      if (pushHistory) {
        history.pushState({ category }, '', requestHref);
      }

      if (!preserveScroll && isSticky && scrolledPastMainStart) {
        scrollInstantTo(Math.max(0, mainDocTop - stickyTop));
      }

      const activeLabel = rubricator.querySelector('.reviews-rubricator__link[aria-current="page"] .reviews-rubricator__name')?.textContent?.trim();
      if (activeLabel) statusEl.textContent = `Показана категория: ${activeLabel}`;
    } catch (err) {
      if (err?.name === 'AbortError') return;
      window.location.assign(targetUrl);
    } finally {
      if (activeController === controller) {
        activeController = null;
        main.removeAttribute('aria-busy');
      }
    }
  };

  rubricator.addEventListener('click', (e) => {
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const link = e.target.closest('.reviews-rubricator__link');
    if (!link) return;

    e.preventDefault();
    if (link.getAttribute('aria-current') === 'page') return;
    loadCategory(link.href, { pushHistory: true });
  });

  window.addEventListener('popstate', () => {
    if (!document.querySelector('.reviews-rubricator')) return;
    loadCategory(window.location.href, { pushHistory: false, preserveScroll: true });
  });
})();
