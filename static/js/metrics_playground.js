/**
 * Interactive Project Metrics & Live Feature Playground Widget JS Module
 * Handles metrics drawer toggle, AJAX fetching, tab switching, API testing, and form simulation.
 */

document.addEventListener('DOMContentLoaded', () => {
    // CSRF token helper for Django AJAX POST requests
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    const csrftoken = getCookie('csrftoken');

    // 1. Metrics Drawer Controller
    const metricsDrawer = document.getElementById('metrics-drawer');
    const metricsDrawerBackdrop = document.getElementById('metrics-drawer-backdrop');
    const metricsDrawerPanel = document.getElementById('metrics-drawer-panel');
    const metricsDrawerClose = document.getElementById('metrics-drawer-close');
    const metricsLoading = document.getElementById('metrics-loading');
    const metricsContent = document.getElementById('metrics-content');
    const metricsError = document.getElementById('metrics-error');
    const metricsErrorMessage = document.getElementById('metrics-error-message');
    const metricsRetryBtn = document.getElementById('metrics-retry-btn');
    const metricsRefreshBtn = document.getElementById('metrics-refresh-btn');
    const metricsPlaygroundBtn = document.getElementById('metrics-playground-btn');

    // Find trigger buttons (e.g., "View Metrics" buttons on project detail or cards)
    const metricsTriggers = document.querySelectorAll('.metrics-trigger, [data-action="open-metrics"]');

    function openMetricsDrawer() {
        if (!metricsDrawer) return;
        metricsDrawer.classList.remove('hidden');
        document.body.style.overflow = 'hidden';
        setTimeout(() => {
            if (metricsDrawerPanel) {
                metricsDrawerPanel.classList.remove('translate-x-full');
            }
        }, 10);

        // Fetch metrics data
        fetchMetrics();
    }

    function closeMetricsDrawer() {
        if (!metricsDrawer) return;
        if (metricsDrawerPanel) {
            metricsDrawerPanel.classList.add('translate-x-full');
        }
        setTimeout(() => {
            metricsDrawer.classList.add('hidden');
            document.body.style.overflow = '';
        }, 300);
    }

    if (metricsTriggers.length > 0) {
        metricsTriggers.forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                openMetricsDrawer();
            });
        });
    }

    if (metricsDrawerClose) metricsDrawerClose.addEventListener('click', closeMetricsDrawer);
    if (metricsDrawerBackdrop) metricsDrawerBackdrop.addEventListener('click', closeMetricsDrawer);

    // Escape key handler
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            if (metricsDrawer && !metricsDrawer.classList.contains('hidden')) {
                closeMetricsDrawer();
            }
            if (playground && !playground.classList.contains('hidden')) {
                closePlayground();
            }
        }
    });

    // Fetch Project Metrics
    function fetchMetrics() {
        if (!metricsDrawer) return;
        const projectId = metricsDrawer.getAttribute('data-project-id');
        if (!projectId) return;

        if (metricsLoading) metricsLoading.classList.remove('hidden');
        if (metricsContent) metricsContent.classList.add('hidden');
        if (metricsError) metricsError.classList.add('hidden');

        fetch(`/api/projects/${projectId}/metrics/`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => {
            if (!response.ok) throw new Error('Failed to load metrics');
            return response.json();
        })
        .then(data => {
            if (metricsLoading) metricsLoading.classList.add('hidden');
            if (metricsContent) metricsContent.classList.remove('hidden');

            updateMetricsUI(data.metrics, data.last_updated);
        })
        .catch(err => {
            if (metricsLoading) metricsLoading.classList.add('hidden');
            if (metricsError) metricsError.classList.remove('hidden');
            if (metricsErrorMessage) metricsErrorMessage.textContent = err.message || 'Failed to load metrics';
        });
    }

    function updateMetricsUI(metrics, lastUpdated) {
        // Latency
        const lat = metrics.latency;
        const latVal = document.getElementById('metric-latency-value');
        const latStatus = document.getElementById('metric-latency-status');
        const latBar = document.getElementById('metric-latency-bar');
        const latP50 = document.getElementById('metric-latency-p50');
        const latP95 = document.getElementById('metric-latency-p95');

        if (latVal) latVal.textContent = lat.p99;
        if (latP50) latP50.textContent = `${lat.p50} ms`;
        if (latP95) latP95.textContent = `${lat.p95} ms`;
        if (latStatus) {
            latStatus.textContent = `Grade ${lat.grade} (${lat.status.toUpperCase()})`;
            latStatus.className = `px-2 py-0.5 rounded-full text-xs font-medium ${lat.status === 'pass' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`;
        }
        if (latBar) {
            // calculate percentage (e.g. 45ms is 100%, lower is better)
            const pct = Math.min(100, Math.max(10, (45 / Math.max(lat.p99, 1)) * 100));
            latBar.style.width = `${pct}%`;
        }

        // Coverage
        const cov = metrics.coverage;
        const covVal = document.getElementById('metric-coverage-value');
        const covStatus = document.getElementById('metric-coverage-status');
        const covBar = document.getElementById('metric-coverage-bar');

        if (covVal) covVal.textContent = cov.value;
        if (covStatus) {
            covStatus.textContent = `Grade ${cov.grade} (${cov.status.toUpperCase()})`;
            covStatus.className = `px-2 py-0.5 rounded-full text-xs font-medium ${cov.status === 'pass' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`;
        }
        if (covBar) covBar.style.width = `${Math.min(100, Math.max(0, cov.value))}%`;

        // Uptime
        const upt = metrics.uptime;
        const uptVal = document.getElementById('metric-uptime-value');
        const uptStatus = document.getElementById('metric-uptime-status');
        const uptBar = document.getElementById('metric-uptime-bar');

        if (uptVal) uptVal.textContent = upt.value;
        if (uptStatus) {
            uptStatus.textContent = `Grade ${upt.grade} (${upt.status.toUpperCase()})`;
            uptStatus.className = `px-2 py-0.5 rounded-full text-xs font-medium ${upt.status === 'pass' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`;
        }
        if (uptBar) uptBar.style.width = `${upt.value}%`;

        // Throughput
        const thr = metrics.throughput;
        const thrVal = document.getElementById('metric-throughput-value');
        const thrStatus = document.getElementById('metric-throughput-status');
        const thrBar = document.getElementById('metric-throughput-bar');

        if (thrVal) thrVal.textContent = thr.value;
        if (thrStatus) {
            thrStatus.textContent = thr.status.toUpperCase();
            thrStatus.className = `px-2 py-0.5 rounded-full text-xs font-medium ${thr.status === 'pass' ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`;
        }
        if (thrBar) thrBar.style.width = `${Math.min(100, (thr.value / 2000) * 100)}%`;

        // Error Rate & Last Updated
        const errRate = document.getElementById('metric-error-rate');
        const lastUp = document.getElementById('metric-last-updated');
        if (errRate) errRate.textContent = `${metrics.error_rate.value}%`;
        if (lastUp && lastUpdated) {
            const date = new Date(lastUpdated);
            lastUp.textContent = date.toLocaleTimeString();
        }
    }

    if (metricsRetryBtn) metricsRetryBtn.addEventListener('click', fetchMetrics);
    if (metricsRefreshBtn) metricsRefreshBtn.addEventListener('click', fetchMetrics);

    // 2. Feature Playground Controller
    const playground = document.getElementById('feature-playground');
    const playgroundBackdrop = document.getElementById('playground-backdrop');
    const playgroundPanel = document.getElementById('playground-panel');
    const playgroundClose = document.getElementById('playground-close');
    const playgroundTriggers = document.querySelectorAll('.playground-trigger, [data-action="open-playground"]');

    function openPlayground() {
        if (!playground) return;
        // Close metrics drawer if open
        closeMetricsDrawer();

        playground.classList.remove('hidden');
        document.body.style.overflow = 'hidden';
        setTimeout(() => {
            if (playgroundPanel) {
                playgroundPanel.classList.remove('translate-x-full');
            }
        }, 10);
    }

    function closePlayground() {
        if (!playground) return;
        if (playgroundPanel) {
            playgroundPanel.classList.add('translate-x-full');
        }
        setTimeout(() => {
            playground.classList.add('hidden');
            document.body.style.overflow = '';
        }, 300);
    }

    if (playgroundTriggers.length > 0) {
        playgroundTriggers.forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                openPlayground();
            });
        });
    }

    if (metricsPlaygroundBtn) {
        metricsPlaygroundBtn.addEventListener('click', () => {
            closeMetricsDrawer();
            openPlayground();
        });
    }

    if (playgroundClose) playgroundClose.addEventListener('click', closePlayground);
    if (playgroundBackdrop) playgroundBackdrop.addEventListener('click', closePlayground);

    // Tab Switching in Playground
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanels = document.querySelectorAll('.tab-panel');

    if (tabBtns.length > 0) {
        tabBtns.forEach(btn => {
            btn.addEventListener('click', () => {
                const targetTab = btn.getAttribute('data-tab');

                tabBtns.forEach(b => {
                    b.setAttribute('aria-selected', 'false');
                    b.classList.remove('bg-primary-500', 'text-white');
                    b.classList.add('text-gray-400');
                });

                btn.setAttribute('aria-selected', 'true');
                btn.classList.add('bg-primary-500', 'text-white');
                btn.classList.remove('text-gray-400');

                tabPanels.forEach(panel => {
                    panel.classList.add('hidden');
                });

                const activePanel = document.getElementById(`tabpanel-${targetTab}`);
                if (activePanel) {
                    activePanel.classList.remove('hidden');
                }
            });
        });
    }

    // API Tester Logic
    const apiSendBtn = document.getElementById('api-send-btn');
    const apiClearBtn = document.getElementById('api-clear-btn');
    const apiMethodSelect = document.getElementById('api-method');
    const apiEndpointInput = document.getElementById('api-endpoint');
    const apiPayloadTextarea = document.getElementById('api-payload');
    const apiResponsePre = document.getElementById('api-response');
    const apiLatencySpan = document.getElementById('api-latency');
    const apiCopyBtn = document.getElementById('api-copy-btn');

    if (apiClearBtn) {
        apiClearBtn.addEventListener('click', () => {
            if (apiPayloadTextarea) apiPayloadTextarea.value = '';
            if (apiResponsePre) apiResponsePre.innerHTML = '<span class="text-gray-500 dark:text-gray-400">No response yet</span>';
            if (apiLatencySpan) apiLatencySpan.classList.add('hidden');
        });
    }

    if (apiCopyBtn) {
        apiCopyBtn.addEventListener('click', () => {
            if (apiResponsePre) {
                navigator.clipboard.writeText(apiResponsePre.textContent);
                // Trigger toast notification if available
                if (window.showToast) {
                    window.showToast('Response copied to clipboard!', 'success');
                }
            }
        });
    }

    if (apiSendBtn && playground) {
        apiSendBtn.addEventListener('click', () => {
            const projectId = playground.getAttribute('data-project-id');
            const method = apiMethodSelect ? apiMethodSelect.value : 'GET';
            const endpoint = apiEndpointInput ? apiEndpointInput.value : '/simulate/';
            let payload = {};

            try {
                if (apiPayloadTextarea && apiPayloadTextarea.value.trim()) {
                    payload = JSON.parse(apiPayloadTextarea.value);
                }
            } catch (e) {
                if (apiResponsePre) {
                    apiResponsePre.innerHTML = `<span class="text-red-400">Invalid JSON payload: ${e.message}</span>`;
                }
                return;
            }

            if (apiResponsePre) {
                apiResponsePre.innerHTML = '<span class="text-primary-400 flex items-center gap-2"><div class="w-4 h-4 border-2 border-primary-500 border-t-transparent rounded-full animate-spin"></div> Sending request...</span>';
            }

            fetch(`/api/projects/${projectId}/simulate/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken,
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: JSON.stringify({
                    action: 'api_call',
                    payload: {
                        method: method,
                        endpoint: endpoint,
                        ...payload
                    }
                })
            })
            .then(res => res.json().then(data => ({ status: res.status, ok: res.ok, data })))
            .then(({ status, ok, data }) => {
                if (apiResponsePre) {
                    apiResponsePre.textContent = JSON.stringify(data, null, 2);
                    if (!ok) {
                        apiResponsePre.classList.add('text-red-400');
                    } else {
                        apiResponsePre.classList.remove('text-red-400');
                    }
                }
                if (apiLatencySpan && data.latency_ms) {
                    apiLatencySpan.textContent = `${data.latency_ms} ms`;
                    apiLatencySpan.classList.remove('hidden');
                }
                if (window.showToast) {
                    window.showToast(ok ? 'API request completed successfully' : 'API request returned an error', ok ? 'success' : 'error');
                }
            })
            .catch(err => {
                if (apiResponsePre) {
                    apiResponsePre.innerHTML = `<span class="text-red-400">Request failed: ${err.message}</span>`;
                }
                if (window.showToast) {
                    window.showToast('Request failed', 'error');
                }
            });
        });
    }

    // Form Simulator Logic
    const formTypeSelect = document.getElementById('form-type');
    const formTemplates = document.querySelectorAll('.form-template');
    const formSubmitBtn = document.getElementById('form-submit-btn');
    const formResponsePre = document.getElementById('form-response');
    const formLatencySpan = document.getElementById('form-latency');

    if (formTypeSelect) {
        formTypeSelect.addEventListener('change', () => {
            const selectedForm = formTypeSelect.value;
            formTemplates.forEach(t => {
                if (t.getAttribute('data-form') === selectedForm) {
                    t.classList.remove('hidden');
                } else {
                    t.classList.add('hidden');
                }
            });
        });
    }

    // Rating stars interactivity
    const ratingStars = document.querySelectorAll('.rating-star');
    const formRatingInput = document.getElementById('form-rating');

    if (ratingStars.length > 0) {
        ratingStars.forEach(star => {
            star.addEventListener('click', () => {
                const rating = parseInt(star.getAttribute('data-rating'));
                if (formRatingInput) formRatingInput.value = rating;

                ratingStars.forEach((s, idx) => {
                    const icon = s.querySelector('i');
                    if (idx < rating) {
                        s.classList.add('text-yellow-400', 'border-yellow-400');
                        s.classList.remove('text-gray-500');
                    } else {
                        s.classList.remove('text-yellow-400', 'border-yellow-400');
                        s.classList.add('text-gray-500');
                    }
                });
            });
        });
    }

    if (formSubmitBtn && playground) {
        formSubmitBtn.addEventListener('click', () => {
            const projectId = playground.getAttribute('data-project-id');
            const formType = formTypeSelect ? formTypeSelect.value : 'contact';
            let formData = {};

            if (formType === 'contact') {
                formData = {
                    name: document.getElementById('form-name')?.value || '',
                    email: document.getElementById('form-email')?.value || '',
                    message: document.getElementById('form-message')?.value || '',
                };
            } else if (formType === 'signup') {
                formData = {
                    email: document.getElementById('form-signup-email')?.value || '',
                    password: document.getElementById('form-signup-password')?.value || '',
                };
            } else if (formType === 'feedback') {
                formData = {
                    rating: document.getElementById('form-rating')?.value || '0',
                    comment: document.getElementById('form-comment')?.value || '',
                };
            }

            if (formResponsePre) {
                formResponsePre.innerHTML = '<span class="text-primary-400 flex items-center gap-2"><div class="w-4 h-4 border-2 border-primary-500 border-t-transparent rounded-full animate-spin"></div> Submitting form...</span>';
            }

            fetch(`/api/projects/${projectId}/simulate/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken,
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: JSON.stringify({
                    action: 'form_submit',
                    payload: {
                        form_type: formType,
                        data: formData
                    }
                })
            })
            .then(res => res.json().then(data => ({ status: res.status, ok: res.ok, data })))
            .then(({ status, ok, data }) => {
                if (formResponsePre) {
                    formResponsePre.textContent = JSON.stringify(data, null, 2);
                    if (!ok) {
                        formResponsePre.classList.add('text-red-400');
                    } else {
                        formResponsePre.classList.remove('text-red-400');
                    }
                }
                if (formLatencySpan && data.latency_ms) {
                    formLatencySpan.textContent = `${data.latency_ms} ms`;
                    formLatencySpan.classList.remove('hidden');
                }
                if (window.showToast) {
                    window.showToast(ok ? 'Form submitted successfully!' : 'Form validation failed', ok ? 'success' : 'error');
                }
            })
            .catch(err => {
                if (formResponsePre) {
                    formResponsePre.innerHTML = `<span class="text-red-400">Submission failed: ${err.message}</span>`;
                }
                if (window.showToast) {
                    window.showToast('Submission failed', 'error');
                }
            });
        });
    }

    // Load Test Simulator Logic
    const loadRunBtn = document.getElementById('load-run-btn');
    const loadProgress = document.getElementById('load-progress');
    const loadProgressBar = document.getElementById('load-progress-bar');
    const loadProgressText = document.getElementById('load-progress-text');
    const loadResults = document.getElementById('load-results');

    if (loadRunBtn && playground) {
        loadRunBtn.addEventListener('click', () => {
            const projectId = playground.getAttribute('data-project-id');
            const concurrent = parseInt(document.getElementById('load-concurrent')?.value || '10');
            const duration = parseInt(document.getElementById('load-duration')?.value || '1000');

            if (loadProgress) loadProgress.classList.remove('hidden');
            if (loadResults) loadResults.classList.add('hidden');
            if (loadRunBtn) loadRunBtn.disabled = true;

            // Animate progress bar
            let progress = 0;
            const interval = setInterval(() => {
                progress += 10;
                if (loadProgressBar) loadProgressBar.style.width = `${Math.min(100, progress)}%`;
                if (loadProgressText) loadProgressText.textContent = `${Math.min(100, progress)}%`;
                if (progress >= 100) clearInterval(interval);
            }, duration / 10);

            fetch(`/api/projects/${projectId}/simulate/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken,
                    'X-Requested-With': 'XMLHttpRequest'
                },
                body: JSON.stringify({
                    action: 'load_test',
                    payload: {
                        concurrent: concurrent,
                        duration: duration
                    }
                })
            })
            .then(res => res.json())
            .then(data => {
                setTimeout(() => {
                    if (loadProgress) loadProgress.classList.add('hidden');
                    if (loadResults) loadResults.classList.remove('hidden');
                    if (loadRunBtn) loadRunBtn.disabled = false;

                    const resData = data.results;
                    document.getElementById('load-total').textContent = resData.total_requests;
                    document.getElementById('load-avg-latency').textContent = `${resData.avg_latency_ms} ms`;
                    document.getElementById('load-p95-latency').textContent = `${resData.p95_latency_ms} ms`;
                    document.getElementById('load-p99-latency').textContent = `${resData.p99_latency_ms} ms`;
                    document.getElementById('load-error-rate').textContent = `${resData.error_rate_percent}%`;
                    document.getElementById('load-throughput').textContent = `${resData.throughput_rps} req/s`;

                    if (window.showToast) {
                        window.showToast('Load test completed successfully!', 'success');
                    }
                }, 300);
            })
            .catch(err => {
                if (loadProgress) loadProgress.classList.add('hidden');
                if (loadRunBtn) loadRunBtn.disabled = false;
                if (window.showToast) {
                    window.showToast('Load test failed', 'error');
                }
            });
        });
    }
});
