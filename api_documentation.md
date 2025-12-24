# API Documentation

This document provides a summary of the available API endpoints.

| Endpoint | Allowed Methods | Description |
|---|---|---|
| `/api/schema/` | `GET` | Main schema endpoint for generating OpenAPI document. |
| `/api/schema/swagger-ui/` | `GET` | Swagger UI for interactive API documentation. |
| `/api/schema/redoc/` | `GET` | ReDoc UI for alternative API documentation. |
| `/client/` | `GET`, `POST` | List all clients or create a new client. |
| `/client/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve, update or delete a specific client. |
| `/driver/` | `GET`, `POST` | List all drivers or create a new driver. |
| `/driver/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve, update or delete a specific driver. |
| `/load/` | `GET`, `POST` | List all loads or create a new load. |
| `/load/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve, update or delete a specific load. |
| `/task/` | `GET`, `POST` | List all tasks or create a new task. |
| `/task/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve, update or delete a specific task. |
| `/task/{id}/pay/` | `POST` | Mark a task as paid. |
| `/truck/` | `GET`, `POST` | List all trucks or create a new truck. |
| `/truck/{id}/` | `GET`, `PUT`, `PATCH`, `DELETE` | Retrieve, update or delete a specific truck. |
| `/driver/update-status/` | `POST` | Update the authenticated driver's availability status. |
| `/truck/update-location/` | `POST` | Update the authenticated driver's associated truck's real-time location. |
