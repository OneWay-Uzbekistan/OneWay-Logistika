# API Documentation

This document provides a summary of the available API endpoints.

| Endpoint | Allowed Methods | Description |
|---|---|---|
| `/api/schema/` | `GET` | Main schema endpoint for generating OpenAPI document. |
| `/api/schema/swagger-ui/` | `GET` | Swagger UI for interactive API documentation. |
| `/api/schema/redoc/` | `GET` | ReDoc UI for alternative API documentation. |
| `/api/get-or-create-driver/` | `POST` | Get or create a driver and return an auth token. |
| `/api/client/` | `GET`, `POST` | List all clients or create a new client. |
| `/api/client/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve, update or delete a specific client. |
| `/api/driver-profiles/` | `GET` | List driver profiles (admin) or get own profile (driver). |
| `/api/driver-profiles/{id}/` | `GET`, `PUT`, `PATCH` | Retrieve, update or delete a specific driver profile. |
| `/api/driver-profiles/update-status/` | `POST` | Update the authenticated driver's availability status. |
| `/api/load/` | `GET`, `POST` | List all loads or create a new load. |
| `/api/load/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve, update or delete a specific load. |
| `/api/task/` | `GET`, `POST` | List all tasks or create a new task. |
| `/api/task/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve, update or delete a specific task. |
| `/api/task/{id}/pay/` | `POST` | Mark a task as paid. |
| `/api/truck/` | `GET`, `POST` | List all trucks or create a new truck. |
| `/api/truck/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve, update or delete a specific truck. |
| `/api/truck/update-location/` | `POST` | Update the authenticated driver's associated truck's real-time location. |
