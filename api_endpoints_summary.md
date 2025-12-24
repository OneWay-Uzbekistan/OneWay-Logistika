# API Endpoints Summary

This document provides a simplified overview of the available API endpoints, their methods, and expected request/response bodies. For full, interactive documentation, please refer to the Swagger UI or ReDoc provided by `drf_spectacular`.

**Base URL:** `http://127.0.0.1:8000/` (assuming development server is running on default port)

---

## 1. Authentication

### **`POST /api-token-auth/`**

Used to obtain an authentication token for a Driver.

*   **Request Body:**
    ```json
    {
        "username": "<driver_number>",
        "password": "<driver_password>"
    }
    ```
    *   `username`: (string, required) The registered number of the driver.
    *   `password`: (string, required) The password for the driver.

*   **Response Body (Success - 200 OK):**
    ```json
    {
        "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
    }
    ```

*   **Response Body (Failure - 400 Bad Request):**
    ```json
    {
        "non_field_errors": [
            "Unable to log in with provided credentials."
        ]
    }
    ```

**Authentication for subsequent requests:** Include the obtained token in the `Authorization` header: `Authorization: Token <your_token>`

---

## 2. Driver Endpoints

### **`POST /driver/`**

Create a new Driver.

*   **Request Body:**
    ```json
    {
        "name": "John Doe",
        "number": "+998991234567",
        "password": "strong_password_123",
        "is_blocked": false,
        "block_reason": null,
        "debt_amount": "0.00",
        "status": "OFF_DUTY",
        "truck": null
    }
    ```
    *   `name`: (string, required) The driver's full name.
    *   `number`: (string, required, unique) The driver's phone number, used as username.
    *   `password`: (string, required) The driver's password.
    *   `is_blocked`: (boolean, optional, default: `false`) Indicates if the driver is administratively blocked.
    *   `block_reason`: (string, optional, null) Reason for blocking.
    *   `debt_amount`: (decimal, optional, default: `"0.00"`) Any outstanding debt.
    *   `status`: (string, optional, default: `"OFF_DUTY"`) Driver's availability status (`AVAILABLE`, `ON_LOAD`, `OFF_DUTY`, `BREAK`).
    *   `truck`: (integer, optional, null) ID of the associated truck.

*   **Response Body (Success - 201 Created):** Returns the created Driver object, similar to the request body but with an `id`.

### **`GET /driver/`**

Retrieve the authenticated driver's profile. (Authentication required)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns a list containing the authenticated driver's object.
    ```json
    [
        {
            "id": 1,
            "name": "John Doe",
            "number": "+998991234567",
            "is_blocked": false,
            "block_reason": null,
            "debt_amount": "0.00",
            "status": "OFF_DUTY",
            "truck": null
        }
    ]
    ```

### **`GET /driver/{id}/`**

Retrieve a specific driver's profile by ID. (Authentication required, limited to authenticated driver's own profile)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns the driver object if `id` matches the authenticated user.
    ```json
    {
        "id": 1,
        "name": "John Doe",
        "number": "+998991234567",
        "is_blocked": false,
        "block_reason": null,
        "debt_amount": "0.00",
        "status": "OFF_DUTY",
        "truck": null
    }
    ```

### **`PUT /driver/{id}/`**

Full update of the authenticated driver's profile. (Authentication required, limited to authenticated driver's own profile)

*   **Request Body:** Same as `POST /driver/`, but `id`, `number`, and `password` might not be included for updates, or `password` is used to change it.
*   **Response Body (Success - 200 OK):** Returns the updated Driver object.

### **`PATCH /driver/{id}/`**

Partial update of the authenticated driver's profile. (Authentication required, limited to authenticated driver's own profile)

*   **Request Body:** A subset of fields from `POST /driver/`.
    ```json
    {
        "status": "AVAILABLE"
    }
    ```
*   **Response Body (Success - 200 OK):** Returns the partially updated Driver object.

### **`DELETE /driver/{id}/`**

Delete the authenticated driver's profile. (Authentication required, limited to authenticated driver's own profile)

*   **Request Body:** None
*   **Response Body (Success - 204 No Content):** Empty response.

### **`POST /driver/update-status/`**

Update the authenticated driver's availability status.

*   **Authentication:** Token-based authentication required.
*   **Request Body:**
    ```json
    {
        "status": "AVAILABLE"
    }
    ```
    *   `status`: (string, required) The new availability status of the driver. Must be one of: `AVAILABLE`, `ON_LOAD`, `OFF_DUTY`, `BREAK`.
*   **Response Body (Success - 200 OK):**
    ```json
    {
        "status": "Driver status updated to AVAILABLE."
    }
    ```
*   **Response Body (Failure - 400 Bad Request):**
    ```json
    {
        "error": "Invalid status. Must be one of ['AVAILABLE', 'ON_LOAD', 'OFF_DUTY', 'BREAK']"
    }
    ```

---

## 3. Truck Endpoints

### **`GET /truck/`**

Retrieve the truck associated with the authenticated driver. (Authentication required)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns a list containing the truck object.
    ```json
    [
        {
            "id": 1,
            "vehicle_type": "Heavy Duty",
            "latitude": "34.052235",
            "longitude": "-118.243683",
            "is_active": true
        }
    ]
    ```

### **`GET /truck/{id}/`**

Retrieve a specific truck by ID. (Authentication required, limited to the truck associated with the authenticated driver)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns the truck object if `id` matches the authenticated user's truck.

### **`PUT /truck/{id}/`**

Full update of the authenticated driver's associated truck. (Authentication required, limited to authenticated driver's own truck)

*   **Request Body:**
    ```json
    {
        "vehicle_type": "Heavy Duty",
        "latitude": "34.052235",
        "longitude": "-118.243683",
        "is_active": true
    }
    ```
    *   `vehicle_type`: (string, required) Type of the vehicle.
    *   `latitude`: (decimal, optional, null) Current latitude of the truck.
    *   `longitude`: (decimal, optional, null) Current longitude of the truck.
    *   `is_active`: (boolean, optional, default: `false`) Indicates if the truck is active.

*   **Response Body (Success - 200 OK):** Returns the updated Truck object.

### **`PATCH /truck/{id}/`**

Partial update of the authenticated driver's associated truck. (Authentication required, limited to authenticated driver's own truck)

*   **Request Body:** A subset of fields from `PUT /truck/{id}/`.
    ```json
    {
        "latitude": "34.052235",
        "longitude": "-118.243683"
    }
    ```
*   **Response Body (Success - 200 OK):** Returns the partially updated Truck object.

### **`DELETE /truck/{id}/`**

Delete the authenticated driver's associated truck. (Authentication required, limited to authenticated driver's own truck)

*   **Request Body:** None
*   **Response Body (Success - 204 No Content):** Empty response.

### **`POST /truck/update-location/`**

Update the authenticated driver's associated truck's real-time location.

*   **Authentication:** Token-based authentication required.
*   **Request Body:**
    ```json
    {
        "latitude": 34.052235,
        "longitude": -118.243683
    }
    ```
    *   `latitude`: (decimal, required) The current latitude of the truck.
    *   `longitude`: (decimal, required) The current longitude of the truck.
*   **Response Body (Success - 200 OK):**
    ```json
    {
        "status": "Location updated successfully."
    }
    ```
*   **Response Body (Failure - 400 Bad Request):**
    ```json
    {
        "error": "Latitude and longitude are required."
    }
    ```

---

## 4. Load Endpoints

### **`GET /load/`**

Retrieve loads associated with the authenticated driver's assigned tasks. (Authentication required)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns a list of load objects.
    ```json
    [
        {
            "id": 1,
            "name": "Delivery to Warehouse A",
            "client": 1,
            "is_active": true,
            "price": "500.00",
            "adress_from": "123 Main St, City A",
            "adress_to": "456 Oak Ave, City B",
            "weight": "1000.50",
            "required_vehicle": "Heavy Duty"
        }
    ]
    ```

### **`GET /load/{id}/`**

Retrieve a specific load by ID. (Authentication required, limited to loads associated with the authenticated driver's tasks)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns the load object if `id` matches a load associated with the authenticated user.

---

## 5. Task Endpoints

### **`GET /task/`**

Retrieve tasks assigned to the authenticated driver. (Authentication required)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns a list of task objects.
    ```json
    [
        {
            "id": 1,
            "driver": 1,
            "client": 1,
            "load": 1,
            "date": "2025-12-16",
            "status": "PENDING",
            "paid": false
        }
    ]
    ```

### **`GET /task/{id}/`**

Retrieve a specific task by ID. (Authentication required, limited to tasks assigned to the authenticated driver)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns the task object if `id` matches a task assigned to the authenticated user.

### **`PUT /task/{id}/`**

Full update of an assigned task. (Authentication required, limited to tasks assigned to the authenticated driver)

*   **Request Body:**
    ```json
    {
        "date": "2025-12-16",
        "status": "IN_PROGRESS"
    }
    ```
    *   `date`: (string, required, format: "YYYY-MM-DD") Date of the task.
    *   `status`: (string, required) Current status of the task (`PENDING`, `ASSIGNED`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED`).
    *   Note: `driver`, `client` and `load` fields are read-only.

*   **Response Body (Success - 200 OK):** Returns the updated Task object.

### **`PATCH /task/{id}/`**

Partial update of an assigned task. (Authentication required, limited to tasks assigned to the authenticated driver)

*   **Request Body:** A subset of fields from `PUT /task/{id}/`.
    ```json
    {
        "status": "COMPLETED"
    }
    ```
*   **Response Body (Success - 200 OK):** Returns the partially updated Task object.

### **`POST /task/{id}/pay/`**

Mark a task as paid. (Authentication required, limited to tasks assigned to the authenticated driver)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):**
    ```json
    {
        "status": "Payment processed. Remaining payment: 400.00"
    }
    ```

---

## 6. Client Endpoints

### **`GET /client/`**

Retrieve clients associated with the authenticated driver's assigned tasks. (Authentication required)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns a list of client objects.
    ```json
    [
        {
            "id": 1,
            "name": "Acme Logistics",
            "number": "+998997654321"
        }
    ]
    ```

### **`GET /client/{id}/`**

Retrieve a specific client by ID. (Authentication required, limited to clients associated with the authenticated driver's tasks)

*   **Request Body:** None
*   **Response Body (Success - 200 OK):** Returns the client object if `id` matches a client associated with the authenticated user.

---
