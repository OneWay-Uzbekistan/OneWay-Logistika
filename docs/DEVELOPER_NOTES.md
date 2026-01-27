# Backend Development Notes - Automated Logistics Project (Integration with Mobile App)

This document summarizes the changes made to the `automated_logistics` Django backend during the integration process with the Oneway mobile application. The primary goal was to enable the mobile app to communicate driver's real-time location and availability status to the backend.

## 1. Model Changes (`main/models.py`)

*   **`Truck` Model Modification:**
    *   **Added Field:** `last_location_update` (DateTimeField, null=True, blank=True)
        *   **Purpose:** To store the timestamp of the last reported location for a truck. This field complements the existing `latitude` and `longitude` fields in the `Truck` model.
    *   **Reasoning:** The `Truck` model was identified as the most suitable place for location data, as a driver's location is intrinsically linked to the truck they are operating. The existing `Driver.status` field was deemed sufficient for managing driver availability, as it already includes choices like 'AVAILABLE', 'ON_LOAD', 'OFF_DUTY', and 'BREAK'.

## 2. API Endpoint Changes (`api/views.py`, `api/urls.py`)

Two new custom actions were added to existing ViewSets to handle real-time updates from the mobile application. These actions are protected by `IsAuthenticated` permission.

*   **`POST /trucks/update-location/`**
    *   **Description:** Allows an authenticated driver to update the real-time geographic location (latitude and longitude) of their associated truck.
    *   **Implementation:** Added as a `@action(detail=False, methods=['post'], url_path='update-location')` to the `TruckViewSet`.
    *   **Request Body:** Expects `latitude` (decimal) and `longitude` (decimal).
    *   **Functionality:** Upon successful reception, it updates the `latitude`, `longitude`, and `last_location_update` fields of the driver's linked `Truck` instance.

*   **`POST /drivers/update-status/`**
    *   **Description:** Allows an authenticated driver to update their availability status.
    *   **Implementation:** Added as a `@action(detail=False, methods=['post'], url_path='update-status')` to the `DriverViewSet`.
    *   **Request Body:** Expects `status` (string).
    *   **Validation:** The provided `status` must be one of the predefined `DRIVER_STATUS_CHOICES` ('AVAILABLE', 'ON_LOAD', 'OFF_DUTY', 'BREAK').
    *   **Functionality:** Updates the `status` field of the authenticated `Driver` instance.

## 3. Database Migrations

After modifying `main/models.py`, new database migrations were created and applied:
*   `C:\Users\Administrator\Desktop\automated_logistics\env\bin\python C:\Users\Administrator\Desktop\automated_logistics\manage.py makemigrations`
*   `C:\Users\Administrator\Desktop\automated_logistics\env\bin\python C:\Users\Administrator\Desktop\automated_logistics\manage.py migrate`
This ensures the `last_location_update` field is added to the `Truck` table in the database.

## 4. Documentation Updates

*   `purpose.md`: Updated to reflect the implementation of real-time tracking and online status.
*   `api_documentation.md`: Updated the API endpoint table to include the new `/driver/update-status/` and `/truck/update-location/` endpoints.
*   `api_endpoints_summary.md`: Detailed descriptions, request/response formats, and authentication requirements were added for the new `update-status` and `update-location` endpoints.

## Summary of Backend Changes Purpose

The backend is now fully capable of receiving and managing real-time location data and availability status from the integrated mobile application. This lays the groundwork for dispatcher systems to monitor driver locations and assign tasks based on their current status and proximity.

## 5. Production Considerations

*   **Database**: The project is currently configured to use SQLite. While this is convenient for development, it is not recommended for production environments. For production, it is highly recommended to switch to a more robust database like PostgreSQL or MySQL.## 6. Refactoring from Real-time to HTTP Polling (December 2025)

The location tracking mechanism was refactored to simplify the architecture and remove dependencies on real-time services like Firebase or MQTT.

*   **Objective**: Replace the real-time push model with a simpler client-side polling model.

*   **API Changes**:
    *   **New Endpoint**: A new view get_all_locations was created and exposed at /api/all-locations/.
    *   **Functionality**: This endpoint retrieves all DriverProfile objects that have valid location data (latitude and longitude are not null) and returns them as a JSON array.
    *   **Authentication**: The endpoint's permission was initially set to IsAdminUser but later changed to AllowAny to simplify frontend development and bypass authentication issues during testing. For production, this should be revisited and secured.

*   **Template Changes (map_content.html)**:
    *   All Firebase and MQTT client-side libraries and related JavaScript code were removed.
    *   A new JavaScript function, etchLocations, was implemented.
    *   setInterval is now used to call etchLocations every 10 seconds.
    *   The etchLocations function makes a GET request to the /api/all-locations/ endpoint and updates the Leaflet markers on the map with the received data.

*   **Backend Dependencies**:
    *   The channels dependency is no longer required for location tracking but remains in INSTALLED_APPS for now, as it might be used for other features.

This change simplifies the overall system by centralizing the location logic into a standard RESTful pattern, making it easier to manage and debug, at the cost of true real-time updates.
