Context: We are Oneway, a company operating at the intersection of Logistics and Technology.

Logistics Core: We specialize in streamlining the complex process of freight movement. We efficiently connect available truck drivers with loads that need transportation from one location to another.

Development Team & Product: Our core strength lies in our in-house development team, which consists of:

    Backend Developer (Self-identified)

    Web Developer

    Mobile Developer

We build custom technological solutions to simplify and optimize our entire logistics workflow.

Our Flagship Solution: A proprietary Mobile Application designed for truck drivers that provides:

    Driver Availability: Drivers use the app to indicate their active status and readiness to accept a load.

    Real-Time Tracking & Location: We now actively track the drivers' real-time location via GPS and their online/offline status, updated directly by the mobile application.

    Dynamic Task Assignment: Once a driver is confirmed as available, a new task/load assignment is instantly delivered and appears on their mobile application.

Goal: To use our combined expertise in logistics and development to create an easy, efficient, and transparent system for connecting available carriers with loads, ultimately simplifying the delivery process for all parties. The backend now fully supports mobile app integration for real-time driver status and location updates.

Authentication & Authorization Strategy:

Web Dashboard (Admin Interface):
- Access is restricted to superusers only. Users must be authenticated and have `is_superuser` status to access any dashboard functionalities (views for listing, adding, editing trucks, blocking/unblocking drivers). This ensures that only authorized administrative personnel can manage the logistics operations.

Mobile Application API (Truck Drivers):
- Drivers do not use traditional username/password authentication to access the API.
- Instead, drivers identify themselves by providing their phone number and full name via a dedicated API endpoint (`get_or_create_driver`).
- Upon successful identification (creation or retrieval of their `DriverProfile`), a unique `DriverToken` is issued.
- This `DriverToken` serves as an identification mechanism, allowing drivers to make subsequent API calls to manage their own truck's status (e.g., update location, change availability).
- API endpoints for truck drivers (e.g., updating location, status) require this `DriverToken` for identification and to ensure actions are performed on the driver's own associated resources. Access is not restricted by traditional roles but by ownership of the resource as identified by the token.
- Admin functionalities (like managing `AdminUser` objects) are explicitly NOT exposed via the mobile API.

