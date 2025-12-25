document.addEventListener('DOMContentLoaded', function () {
    // --- Common Elements ---
    const sidebar = document.getElementById('sidebar');
    const openSidebarBtn = document.getElementById('open-sidebar');
    const closeSidebarBtn = document.getElementById('close-sidebar');
    const navLinks = document.querySelectorAll('.nav-link');
    const pageContents = document.querySelectorAll('.page-content');
    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeIconSun = document.getElementById('theme-icon-sun');
    const themeIconMoon = document.getElementById('theme-icon-moon');
    const adminDropdownButton = document.getElementById('admin-dropdown-button');
    const adminDropdownMenu = document.getElementById('admin-dropdown-menu');

    // --- Admin Dropdown Logic ---
    if (adminDropdownButton && adminDropdownMenu) {
        adminDropdownButton.addEventListener('click', (event) => {
            event.stopPropagation(); // Prevent the document click listener from immediately closing it
            adminDropdownMenu.classList.toggle('hidden');
        });

        document.addEventListener('click', (event) => {
            if (!adminDropdownMenu.contains(event.target) && !adminDropdownButton.contains(event.target)) {
                adminDropdownMenu.classList.add('hidden');
            }
        });
    }

    // --- Theme Toggling Logic ---
    function applyTheme(theme) {
        if (theme === 'dark') {
            document.documentElement.classList.add('dark');
            themeIconSun.classList.remove('hidden');
            themeIconMoon.classList.add('hidden');
        } else {
            document.documentElement.classList.remove('dark');
            themeIconSun.classList.add('hidden');
            themeIconMoon.classList.remove('hidden');
        }
    }
    const savedTheme = localStorage.getItem('theme') || 'light';
    applyTheme(savedTheme);
    themeToggleBtn.addEventListener('click', () => {
        const newTheme = document.documentElement.classList.contains('dark') ? 'light' : 'dark';
        applyTheme(newTheme);
        localStorage.setItem('theme', newTheme);
    });
    
    // --- Sidebar toggle for mobile ---
    if (sidebar && openSidebarBtn && closeSidebarBtn) {
        openSidebarBtn.addEventListener('click', () => sidebar.style.transform = 'translateX(0)');
        closeSidebarBtn.addEventListener('click', () => sidebar.style.transform = 'translateX(-100%)');
        document.addEventListener('click', (event) => {
            if (!sidebar.contains(event.target) && !openSidebarBtn.contains(event.target) && window.innerWidth < 640) {
                sidebar.style.transform = 'translateX(-100%)';
            }
        });
    }

    // --- Navigation and State Persistence Logic ---
    function setActivePage(pageId) {
        pageContents.forEach(page => {
            if (page.id === pageId) {
                page.classList.remove('hidden');
            } else {
                page.classList.add('hidden');
            }
        });

        // Update active link styling
        navLinks.forEach(link => {
            const isActive = link.dataset.target === pageId;
            if (isActive) {
                link.classList.add('bg-gray-700', 'dark:bg-gray-700');
                link.classList.remove('hover:bg-gray-700', 'dark:hover:bg-gray-600');
            } else {
                link.classList.remove('bg-gray-700', 'dark:bg-gray-700');
                link.classList.add('hover:bg-gray-700', 'dark:hover:bg-gray-600');
            }
        });

        localStorage.setItem('activePage', pageId);
    }
    navLinks.forEach(link => {
        link.addEventListener('click', function (event) {
            event.preventDefault();
            const targetPageId = this.dataset.target;
            setActivePage(targetPageId);
            if (window.innerWidth < 640) {
                sidebar.style.transform = 'translateX(-100%)';
            }
        });
    });
    const savedPage = localStorage.getItem('activePage') || 'page-dashboard';
    setActivePage(savedPage);

    // --- Leaflet Map Logic ---
    const mapPage = document.getElementById('page-map');
    let leafletMap; // Variable to hold the map instance

    // Get initial trucks data from Django context
    const initialTrucksDataElement = document.getElementById('initial-trucks-data');
    const allTrucksData = JSON.parse(initialTrucksDataElement.textContent);
    const monthlyRevenueDataElement = document.getElementById('monthly-revenue-data');
    const monthlyRevenueData = monthlyRevenueDataElement ? JSON.parse(monthlyRevenueDataElement.textContent) : { labels: [], data: [] };
    const shipmentsChartDataElement = document.getElementById('shipments-chart-data');
    const shipmentsChartData = shipmentsChartDataElement ? JSON.parse(shipmentsChartDataElement.textContent) : { labels: [], data: [] };
    const truckStatusChartDataElement = document.getElementById('truck-status-chart-data');
    const truckStatusChartData = truckStatusChartDataElement ? JSON.parse(truckStatusChartDataElement.textContent) : { labels: [], data: [] };

    function initializeMap() {
        if (leafletMap) { 
             leafletMap.invalidateSize();
             return;
        }
        leafletMap = L.map('leaflet-map').setView([41.5, 63.8], 6);

        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        }).addTo(leafletMap);

                    allTrucksData.forEach(truck => {
                        if (truck.latitude && truck.longitude) {
                            let iconColorClass;
                            let driverStatus = truck.driver_profile__status ? truck.driver_profile__status : 'UNKNOWN'; // Updated
        
                            switch(driverStatus) {
                                case 'ON_LOAD':
                                    iconColorClass = 'truck-marker-icon-yellow';
                                    break;
                                case 'BLOCKED': // Assuming 'BLOCKED' is a status or can be derived
                                    iconColorClass = 'truck-marker-icon-red';
                                    break;
                                case 'AVAILABLE':
                                    iconColorClass = 'truck-marker-icon-green';
                                    break;
                                default: 
                                    iconColorClass = 'truck-marker-icon-gray'; // Add a grey icon for unknown/other statuses
                            }
        
                            const customIcon = L.divIcon({
                                html: `<i class="fas fa-truck text-white text-xs"></i>`,
                                className: `truck-marker-icon ${iconColorClass}`,
                                iconSize: [24, 24],
                                iconAnchor: [12, 12]
                            });
                            
                            const popupContent = `
                                <div class="text-center">
                                    <p class="font-bold">${truck.driver_profile__full_name ? truck.driver_profile__full_name : 'No Driver'}</p> <!-- Updated -->
                                    <p class="text-sm">${truck.license_plate}</p>
                                    <p class="text-sm">Holati: ${driverStatus}</p>
                                    <button class="assign-truck-btn mt-2 bg-blue-500 text-white text-xs py-1 px-2 rounded-md" data-truck-plate="${truck.license_plate}">Yukga biriktirish</button>
                                </div>
                            `;
                            
                            L.marker([truck.latitude, truck.longitude], { icon: customIcon }).addTo(leafletMap)
                                .bindPopup(popupContent);
                        }
                    });    }

    if (mapPage) {
        const mapObserver = new MutationObserver((mutationsList) => {
            for (const mutation of mutationsList) {
                if (mutation.type === 'attributes' && mutation.attributeName === 'class' && !mapPage.classList.contains('hidden')) {
                    setTimeout(initializeMap, 10); 
                }
            }
        });
        mapObserver.observe(mapPage, { attributes: true });
        if(!mapPage.classList.contains('hidden')) {
            initializeMap();
        }
    }

    // --- Shippers Page Logic ---
    const selectShipperBtns = document.querySelectorAll('.select-shipper-btn');
    const selectedShipperElem = document.getElementById('selected-shipper');
    const selectedShipperCompanyElem = document.getElementById('selected-shipper-company');
    const shippersTableRows = document.querySelectorAll('#shippers-table-body tr');
    const truckSelect = document.getElementById('truck-select');
    const shippingCostInput = document.getElementById('shipping-cost');
    const receiptShipperElem = document.getElementById('receipt-shipper');
    const receiptTruckElem = document.getElementById('receipt-truck');
    const receiptCostElem = document.getElementById('receipt-cost');

    function updateReceipt() {
        const shipperName = selectedShipperElem.textContent;
        const truckName = truckSelect.value || '--';
        const cost = shippingCostInput.value;
        const formattedCost = cost ? new Intl.NumberFormat('uz-UZ').format(cost) : '0';

        receiptShipperElem.textContent = shipperName !== 'Hali tanlanmagan' ? shipperName : '--';
        receiptTruckElem.textContent = truckName;
        receiptCostElem.textContent = `${formattedCost} so'm`;
    }
    selectShipperBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            shippersTableRows.forEach(row => row.classList.remove('bg-blue-100', 'dark:bg-blue-900'));
            const selectedRow = this.closest('tr');
            selectedRow.classList.add('bg-blue-100', 'dark:bg-blue-900');
            const shipperName = selectedRow.querySelector('.shipper-name').textContent;
            const shipperCompany = selectedRow.querySelector('.shipper-company').textContent;
            selectedShipperElem.textContent = shipperName;
            selectedShipperCompanyElem.textContent = shipperCompany;
            updateReceipt();
        });
    });
    if (truckSelect) truckSelect.addEventListener('change', updateReceipt);
    if (shippingCostInput) shippingCostInput.addEventListener('input', updateReceipt);

    // --- Chart Rendering Logic ---
    function renderChartsForPage(pageId) {
        if (pageId === 'page-dashboard') {
            renderDashboardCharts();
        } else if (pageId === 'page-reports') {
            renderRevenueChart();
        }
    }
    const chartObserver = new MutationObserver((mutationsList) => {
        for (const mutation of mutationsList) {
            if (mutation.type === 'attributes' && mutation.attributeName === 'class' && !mutation.target.classList.contains('hidden')) {
                renderChartsForPage(mutation.target.id);
            }
        }
    });
    const dashboardPage = document.getElementById('page-dashboard');
    const reportsPage = document.getElementById('page-reports');
    if (dashboardPage) chartObserver.observe(dashboardPage, { attributes: true });
    if (reportsPage) chartObserver.observe(reportsPage, { attributes: true });
    if (dashboardPage && !dashboardPage.classList.contains('hidden')) renderDashboardCharts();
    if (reportsPage && !reportsPage.classList.contains('hidden')) renderRevenueChart();

    function renderDashboardCharts() {
        const shipmentsCtx = document.getElementById('shipmentsChart');
        if (shipmentsCtx && !shipmentsCtx.chart) {
            shipmentsCtx.chart = new Chart(shipmentsCtx.getContext('2d'), {
                type: 'line',
                data: { 
                    labels: shipmentsChartData.labels, 
                    datasets: [{ 
                        label: 'Yuklar soni', 
                        data: shipmentsChartData.data, 
                        borderColor: 'rgba(59, 130, 246, 1)', 
                        backgroundColor: 'rgba(59, 130, 246, 0.1)', 
                        fill: true, 
                        tension: 0.4 
                    }] 
                },
                options: { responsive: true, scales: { y: { beginAtZero: true } } }
            });
        }
        const trucksStatusCtx = document.getElementById('trucksStatusChart');
        if (trucksStatusCtx && !trucksStatusCtx.chart) {
            trucksStatusCtx.chart = new Chart(trucksStatusCtx.getContext('2d'), {
                type: 'doughnut',
                data: { 
                    labels: truckStatusChartData.labels, 
                    datasets: [{ 
                        label: 'Mashinalar holati', 
                        data: truckStatusChartData.data, 
                        backgroundColor: ['rgba(34, 197, 94, 0.8)', 'rgba(234, 179, 8, 0.8)', 'rgba(249, 115, 22, 0.8)', 'rgba(239, 68, 68, 0.8)'], 
                        borderColor: ['#ffffff'], 
                        borderWidth: 2 
                    }] 
                },
                options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
            });
        }
    }
    function renderRevenueChart() {
        const ctx = document.getElementById('revenueChart');
        if (ctx && !ctx.chart) {
            ctx.chart = new Chart(ctx.getContext('2d'), {
                type: 'bar',
                data: { 
                    labels: monthlyRevenueData.labels, 
                    datasets: [{ 
                        label: 'Daromad', 
                        data: monthlyRevenueData.data, 
                        backgroundColor: 'rgba(59, 130, 246, 0.5)', 
                        borderColor: 'rgba(59, 130, 246, 1)', 
                        borderWidth: 1 
                    }] 
                },
                options: { responsive: true, scales: { y: { beginAtZero: true, ticks: { callback: function(value) { return '$' + value / 1000 + 'k'; } } } } }
            });
        }
    }

    // --- Notification Settings Logic ---
    const notificationToggle = document.getElementById('browser-notification-toggle');
    const notificationHelper = document.getElementById('notification-helper-text');
    function updateNotificationToggleState() {
        if (!('Notification' in window)) {
            if (notificationToggle) notificationToggle.disabled = true;
            if (notificationHelper) { notificationHelper.textContent = 'Bu brauzer bildirishnomalarni qo\'llab-quvvatlamaydi.'; notificationHelper.classList.remove('hidden'); }
            return;
        }
        switch (Notification.permission) {
            case 'granted':
                if (notificationToggle) { notificationToggle.checked = true; notificationToggle.disabled = false; }
                if (notificationHelper) notificationHelper.classList.remove('hidden');
                break;
            case 'denied':
                if (notificationToggle) { notificationToggle.checked = false; notificationToggle.disabled = true; }
                if (notificationHelper) { notificationHelper.textContent = 'Bildirishnomalar brauzer sozlamalarida bloklangan.'; notificationHelper.classList.remove('hidden'); }
                break;
            case 'default':
                if (notificationToggle) { notificationToggle.checked = false; notificationToggle.disabled = false; }
                if (notificationHelper) notificationHelper.classList.add('hidden');
                break;
        }
    }
    if (notificationToggle) {
        updateNotificationToggleState();
        notificationToggle.addEventListener('change', function() {
            if (this.checked) {
                Notification.requestPermission().then(permission => {
                    if (permission === 'granted') {
                        new Notification('Bildirishnomalar yoqildi!', { body: 'Siz endi yangi xabarlarni olasiz.', icon: './uzbekistan.svg' });
                    }
                    updateNotificationToggleState();
                });
            } else {
                if (Notification.permission === 'default') {
                    notificationHelper.classList.add('hidden');
                }
                updateNotificationToggleState();
            }
        });
    }

    // --- Trucks Page Modal and Filtering Logic ---
    const truckModal = document.getElementById('truck-modal');
    const addTruckBtn = document.getElementById('add-truck-btn');
    const closeTruckModalBtn = document.getElementById('close-truck-modal');
    const cancelTruckModalBtn = document.getElementById('cancel-truck-modal');
    const truckModalTitle = document.getElementById('truck-modal-title');
    const truckForm = document.getElementById('truck-form');
    const editTruckBtns = document.querySelectorAll('.edit-truck-btn');
    const truckSearchInput = document.getElementById('truck-search-input');
    const truckTypeFilter = document.getElementById('truck-type-filter');
    const truckStatusFilter = document.getElementById('truck-status-filter');
    const trucksTableBody = document.getElementById('trucks-table-body');
    function openTruckModal(isEdit = false, data = {}) {
        truckModalTitle.textContent = isEdit ? "Yuk mashinasini tahrirlash" : "Yangi yuk mashinasi qo'shish";
        if (isEdit) {
            document.getElementById('driver-name').value = data.driver;
            document.getElementById('license-plate').value = data.plate;
            document.getElementById('truck-type').value = data.type;
            document.getElementById('truck-status').value = data.status;
        } else {
            truckForm.reset();
        }
        truckModal.classList.remove('hidden');
    }
    function closeTruckModal() {
        if(truckModal) truckModal.classList.add('hidden');
    }
    if (addTruckBtn) addTruckBtn.addEventListener('click', () => openTruckModal(false));
    if (closeTruckModalBtn) closeTruckModalBtn.addEventListener('click', closeTruckModal);
    if (cancelTruckModalBtn) cancelTruckModalBtn.addEventListener('click', closeTruckModal);
    editTruckBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const row = this.closest('tr');
            const rowData = { driver: row.cells[1].textContent, plate: row.cells[2].textContent, type: row.cells[3].textContent, status: row.cells[4].querySelector('span').textContent.trim() };
            openTruckModal(true, rowData);
        });
    });
    function filterTrucks() {
        const searchText = truckSearchInput.value.toLowerCase();
        const typeFilter = truckTypeFilter.value;
        const statusFilter = truckStatusFilter.value;
        if (!trucksTableBody) return;
        trucksTableBody.querySelectorAll('tr').forEach(row => {
            const driver = row.cells[1].textContent.toLowerCase();
            const plate = row.cells[2].textContent.toLowerCase();
            const type = row.cells[3].textContent;
            const status = row.cells[4].textContent.trim();
            const matchesSearch = driver.includes(searchText) || plate.includes(searchText);
            const matchesType = typeFilter === 'all' || type === typeFilter;
            const matchesStatus = statusFilter === 'all' || status === statusFilter;
            if (matchesSearch && matchesType && matchesStatus) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        });
    }
        if (truckSearchInput) truckSearchInput.addEventListener('input', filterTrucks);
        if (truckTypeFilter) truckTypeFilter.addEventListener('change', filterTrucks);
        if (truckStatusFilter) truckStatusFilter.addEventListener('change', filterTrucks);
    
        // --- Assignment Modal Logic (from map popups) ---
        const assignmentModal = document.getElementById('assignment-modal');
        const closeAssignmentModalBtn = document.getElementById('close-assignment-modal');
        const cancelAssignmentModalBtn = document.getElementById('cancel-assignment-modal');
        const assignmentTruckInfo = document.getElementById('assignment-modal-truck-info');
    
        function openAssignmentModal(truckPlate) {
            if (assignmentModal && assignmentTruckInfo) {
                assignmentTruckInfo.textContent = truckPlate;
                assignmentModal.classList.remove('hidden');
            }
        }
    
        function closeAssignmentModal() {
            if (assignmentModal) {
                assignmentModal.classList.add('hidden');
            }
        }
    
            // Event delegation for dynamically created buttons in popups
            document.addEventListener('click', function(event) {
                // Check if the clicked element is our assignment button
                if (event.target.matches('.assign-truck-btn')) {
                    console.log("Assign button clicked!");
                    const truckPlate = event.target.dataset.truckPlate;
                    console.log("Truck Plate:", truckPlate);
        
                    // Close the currently open Leaflet popup using the public API
                    if (leafletMap) {
                        leafletMap.closePopup();
                    }
                    
                    // Open the assignment modal
                    openAssignmentModal(truckPlate);
                }
            });
        
            if(closeAssignmentModalBtn) closeAssignmentModalBtn.addEventListener('click', closeAssignmentModal);
            if(cancelAssignmentModalBtn) cancelAssignmentModalBtn.addEventListener('click', closeAssignmentModal);    
    });
