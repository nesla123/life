/* ===== LIFELINE HUB — MAIN JS ===== */

// Dark mode persistence
document.addEventListener('DOMContentLoaded', function () {

  // ===== MAP INITIALIZER =====
  function initMap(elementId, resources) {
    if (!document.getElementById(elementId)) return;
    const map = L.map(elementId, { zoomControl: true }).setView([10.5276, 76.2144], 8);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors'
    }).addTo(map);

    const categoryColors = {
      blood: '#e74c3c', food: '#27ae60', shelter: '#2980b9',
      medical: '#f39c12', ngo: '#8e44ad', volunteer: '#e91e8c'
    };

    const categoryIcons = {
      blood: '🩸', food: '🍱', shelter: '🏠', medical: '🏥', ngo: '🤝', volunteer: '🙋'
    };

    if (resources && resources.length > 0) {
      const bounds = [];
      resources.forEach(function (r) {
        if (!r.latitude || !r.longitude) return;
        const lat = parseFloat(r.latitude);
        const lng = parseFloat(r.longitude);
        const color = categoryColors[r.category] || '#888';
        const icon = categoryIcons[r.category] || '📍';

        const markerIcon = L.divIcon({
          className: 'custom-marker',
          html: `<div style="
            background:${color}; color:white; border-radius:50%; 
            width:36px; height:36px; display:flex; align-items:center; 
            justify-content:center; font-size:16px; border:3px solid white;
            box-shadow:0 2px 8px rgba(0,0,0,0.25);">${icon}</div>`,
          iconSize: [36, 36],
          iconAnchor: [18, 18],
          popupAnchor: [0, -20]
        });

        const marker = L.marker([lat, lng], { icon: markerIcon }).addTo(map);
        marker.bindPopup(`
          <div style="font-family:'DM Sans',sans-serif; min-width:180px;">
            <strong style="font-family:'Syne',sans-serif;">${r.resource_name}</strong>
            <div style="color:#888; font-size:12px; margin:4px 0;">${r.city}</div>
            <span style="background:${color}22; color:${color}; font-size:11px; padding:2px 8px; border-radius:12px; font-weight:600;">${r.category.toUpperCase()}</span>
            <div style="margin-top:8px;">
              <a href="/resources/${r.id}/" style="color:#C0392B; font-size:13px; font-weight:600;">View Details →</a>
            </div>
          </div>
        `);
        bounds.push([lat, lng]);
      });
      if (bounds.length > 0) {
        map.fitBounds(bounds, { padding: [32, 32] });
      }
    }
    return map;
  }

  // Initialize map if window.MAP_RESOURCES is set
  if (window.MAP_RESOURCES !== undefined) {
    initMap('map', window.MAP_RESOURCES);
  }

  // ===== STAR RATING UI =====
  const starInputs = document.querySelectorAll('.star-input');
  const ratingInput = document.getElementById('id_rating');

  if (starInputs.length && ratingInput) {
    function updateStars(val) {
      starInputs.forEach(function (s) {
        const v = parseInt(s.dataset.value);
        s.classList.toggle('active', v <= val);
      });
    }

    updateStars(parseInt(ratingInput.value) || 0);

    starInputs.forEach(function (star) {
      star.addEventListener('click', function () {
        const val = parseInt(this.dataset.value);
        ratingInput.value = val;
        updateStars(val);
      });
      star.addEventListener('mouseenter', function () {
        updateStars(parseInt(this.dataset.value));
      });
      star.addEventListener('mouseleave', function () {
        updateStars(parseInt(ratingInput.value) || 0);
      });
    });
  }

  // ===== BOOKMARK AJAX =====
  const bookmarkBtn = document.getElementById('bookmark-btn');
  if (bookmarkBtn) {
    bookmarkBtn.addEventListener('click', function (e) {
      e.preventDefault();
      const url = this.dataset.url;
      const icon = this.querySelector('i');
      fetch(url, {
        method: 'GET',
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          if (data.bookmarked) {
            icon.className = 'bi bi-bookmark-heart-fill text-danger';
            bookmarkBtn.title = 'Remove bookmark';
          } else {
            icon.className = 'bi bi-bookmark-heart';
            bookmarkBtn.title = 'Bookmark this';
          }
        });
    });
  }

  // ===== FILE UPLOAD ZONE =====
  const uploadZone = document.querySelector('.upload-zone');
  const fileInput = document.getElementById('id_proof_document');

  if (uploadZone && fileInput) {
    uploadZone.addEventListener('click', function () { fileInput.click(); });

    fileInput.addEventListener('change', function () {
      if (this.files.length > 0) {
        const name = this.files[0].name;
        const label = uploadZone.querySelector('.upload-label');
        if (label) label.textContent = '✅ ' + name;
        uploadZone.style.borderColor = '#27ae60';
      }
    });

    uploadZone.addEventListener('dragover', function (e) {
      e.preventDefault();
      this.classList.add('dragover');
    });

    uploadZone.addEventListener('dragleave', function () {
      this.classList.remove('dragover');
    });

    uploadZone.addEventListener('drop', function (e) {
      e.preventDefault();
      this.classList.remove('dragover');
      const files = e.dataTransfer.files;
      if (files.length) {
        fileInput.files = files;
        const label = this.querySelector('.upload-label');
        if (label) label.textContent = '✅ ' + files[0].name;
        this.style.borderColor = '#27ae60';
      }
    });
  }

  // ===== IMAGE UPLOAD ZONE (resource image) =====
  const imgInput = document.getElementById('id_image');
  if (imgInput) {
    imgInput.addEventListener('change', function () {
      if (this.files.length > 0) {
        const reader = new FileReader();
        const preview = document.getElementById('img-preview');
        reader.onload = function (e) {
          if (preview) {
            preview.src = e.target.result;
            preview.style.display = 'block';
          }
        };
        reader.readAsDataURL(this.files[0]);
      }
    });
  }

  // ===== AUTO-DISMISS ALERTS =====
  setTimeout(function () {
    document.querySelectorAll('.alert:not(.alert-permanent)').forEach(function (alert) {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert.close();
    });
  }, 5000);

  // ===== CATEGORY FILTER (resource list) =====
  const catFilterBtns = document.querySelectorAll('.cat-filter-btn');
  catFilterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      const cat = this.dataset.category;
      const url = new URL(window.location.href);
      if (cat === 'all') {
        url.searchParams.delete('category');
      } else {
        url.searchParams.set('category', cat);
      }
      url.searchParams.delete('page');
      window.location.href = url.toString();
    });
  });

  // ===== TOOLTIPS =====
  const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltipEls.forEach(function (el) {
    new bootstrap.Tooltip(el);
  });

});
