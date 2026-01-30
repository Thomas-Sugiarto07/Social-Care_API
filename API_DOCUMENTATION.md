# Social Care Daily Check-in API - Complete Documentation

## Base URL
```
http://localhost:8000
```

## Authentication
Most endpoints require JWT Bearer token authentication.

```
Authorization: Bearer <access_token>
```

---

## Table of Contents
1. [Authentication Endpoints](#authentication-endpoints)
2. [User Management Endpoints](#user-management-endpoints)
3. [Check-in Endpoints](#check-in-endpoints)
4. [Emergency Contact Endpoints](#emergency-contact-endpoints)
5. [Notification Endpoints](#notification-endpoints)
6. [Admin Endpoints](#admin-endpoints)
7. [System Endpoints](#system-endpoints)
8. [Error Codes Reference](#error-codes-reference)

---

## Authentication Endpoints

### 1. Register User

**Endpoint:** `POST /api/v1/auth/register`

**Description:** Register a new user account

**Authentication:** Not required

**Headers:**
```
Content-Type: application/json
```

**Request Payload:**
```json
{
  "email": "user@example.com",
  "password": "password123",
  "full_name": "John Doe",
  "phone": "+628123456789",
  "is_living_alone": true,
  "timezone": "Asia/Jakarta",
  "preferred_checkin_time": "09:00"
}
```

**Field Descriptions:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| email | string | Yes | Valid email address |
| password | string | Yes | Minimum 8 characters |
| full_name | string | Yes | User's full name |
| phone | string | No | Phone number with country code |
| is_living_alone | boolean | No | Whether user lives alone (default: false) |
| timezone | string | No | IANA timezone (default: "UTC") |
| preferred_checkin_time | string | No | Preferred check-in time in HH:MM format |

**Success Response (201 Created):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "phone": "+628123456789",
  "is_living_alone": true,
  "timezone": "Asia/Jakarta",
  "preferred_checkin_time": "09:00",
  "is_active": true,
  "created_at": "2024-01-30T10:00:00.000Z"
}
```

**Error Responses:**

**400 Bad Request - Email Already Registered:**
```json
{
  "detail": "Email already registered"
}
```

**422 Unprocessable Entity - Validation Error:**
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "email"],
      "msg": "Field required",
      "input": {}
    }
  ]
}
```

**422 Unprocessable Entity - Invalid Email:**
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "input": "invalid-email"
    }
  ]
}
```

---

### 2. Login

**Endpoint:** `POST /api/v1/auth/login`

**Description:** Login with email and password to get access token

**Authentication:** Not required

**Headers:**
```
Content-Type: application/x-www-form-urlencoded
```

**Request Payload (Form Data):**
```
username=user@example.com
password=password123
```

**Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwicm9sZXMiOlsiVVNFUiJdLCJleHAiOjE3MDY2MjgwMDAsInR5cGUiOiJhY2Nlc3MifQ.xxx",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZXhwIjoxNzA3MjMyODAwLCJ0eXBlIjoicmVmcmVzaCJ9.xxx",
  "token_type": "bearer"
}
```

**Error Responses:**

**401 Unauthorized - Invalid Credentials:**
```json
{
  "detail": "Incorrect email or password"
}
```

**403 Forbidden - Inactive User:**
```json
{
  "detail": "Inactive user"
}
```

---

### 3. Refresh Token

**Endpoint:** `POST /api/v1/auth/refresh`

**Description:** Get new access token using refresh token

**Authentication:** Not required

**Headers:**
```
Content-Type: application/json
```

**Request Payload:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

Or as query parameter:
```
POST /api/v1/auth/refresh?refresh_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.new_token",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.new_refresh_token",
  "token_type": "bearer"
}
```

**Error Responses:**

**401 Unauthorized - Invalid Token:**
```json
{
  "detail": "Invalid refresh token"
}
```

**401 Unauthorized - Invalid User:**
```json
{
  "detail": "Invalid user"
}
```

---

## User Management Endpoints

### 4. Get Current User Profile

**Endpoint:** `GET /api/v1/users/me`

**Description:** Get authenticated user's profile

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "phone": "+628123456789",
  "is_living_alone": true,
  "timezone": "Asia/Jakarta",
  "preferred_checkin_time": "09:00",
  "is_active": true,
  "created_at": "2024-01-30T10:00:00.000Z"
}
```

**Error Responses:**

**401 Unauthorized - Missing Token:**
```json
{
  "detail": "Not authenticated"
}
```

**401 Unauthorized - Invalid Token:**
```json
{
  "detail": "Invalid authentication credentials"
}
```

---

### 5. Update Current User Profile

**Endpoint:** `PUT /api/v1/users/me`

**Description:** Update authenticated user's profile

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Payload:**
```json
{
  "full_name": "John Smith",
  "phone": "+628987654321",
  "is_living_alone": false,
  "timezone": "Asia/Jakarta",
  "preferred_checkin_time": "08:00"
}
```

**Field Descriptions:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| full_name | string | No | Updated full name |
| phone | string | No | Updated phone number |
| is_living_alone | boolean | No | Updated living alone status |
| timezone | string | No | Updated timezone |
| preferred_checkin_time | string | No | Updated preferred check-in time |

**Success Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Smith",
  "phone": "+628987654321",
  "is_living_alone": false,
  "timezone": "Asia/Jakarta",
  "preferred_checkin_time": "08:00",
  "is_active": true,
  "created_at": "2024-01-30T10:00:00.000Z"
}
```

**Error Responses:**

**401 Unauthorized:**
```json
{
  "detail": "Invalid authentication credentials"
}
```

---

### 6. Get User by ID

**Endpoint:** `GET /api/v1/users/{user_id}`

**Description:** Get user profile by user ID

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | integer | Yes | User ID |

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "id": 2,
  "email": "other@example.com",
  "full_name": "Jane Doe",
  "phone": "+628111222333",
  "is_living_alone": true,
  "timezone": "Asia/Jakarta",
  "preferred_checkin_time": "10:00",
  "is_active": true,
  "created_at": "2024-01-30T11:00:00.000Z"
}
```

**Error Responses:**

**404 Not Found:**
```json
{
  "detail": "User not found"
}
```

---

## Check-in Endpoints

### 7. Create Daily Check-in

**Endpoint:** `POST /api/v1/checkins/`

**Description:** Create a daily check-in (only once per day)

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Payload:**
```json
{
  "status": "OK",
  "note": "Feeling great today!"
}
```

**Field Descriptions:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| status | string | Yes | "OK" or "NEED_HELP" |
| note | string | No | Optional note about the check-in |

**Success Response (201 Created):**
```json
{
  "id": 1,
  "user_id": 1,
  "status": "OK",
  "note": "Feeling great today!",
  "checkin_date": "2024-01-30T10:30:00.000Z",
  "created_at": "2024-01-30T10:30:00.000Z"
}
```

**Error Responses:**

**400 Bad Request - Already Checked In:**
```json
{
  "detail": "Already checked in today"
}
```

**401 Unauthorized:**
```json
{
  "detail": "Invalid authentication credentials"
}
```

**422 Unprocessable Entity - Invalid Status:**
```json
{
  "detail": [
    {
      "type": "enum",
      "loc": ["body", "status"],
      "msg": "Input should be 'OK' or 'NEED_HELP'",
      "input": "INVALID"
    }
  ]
}
```

---

### 8. Get My Check-ins

**Endpoint:** `GET /api/v1/checkins/`

**Description:** Get authenticated user's check-in history

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| skip | integer | No | 0 | Number of records to skip |
| limit | integer | No | 30 | Maximum number of records to return |

**Request Payload:** None

**Success Response (200 OK):**
```json
[
  {
    "id": 3,
    "user_id": 1,
    "status": "OK",
    "note": "Feeling great!",
    "checkin_date": "2024-01-30T10:00:00.000Z",
    "created_at": "2024-01-30T10:00:00.000Z"
  },
  {
    "id": 2,
    "user_id": 1,
    "status": "OK",
    "note": "All good",
    "checkin_date": "2024-01-29T09:30:00.000Z",
    "created_at": "2024-01-29T09:30:00.000Z"
  },
  {
    "id": 1,
    "user_id": 1,
    "status": "NEED_HELP",
    "note": "Not feeling well",
    "checkin_date": "2024-01-28T10:15:00.000Z",
    "created_at": "2024-01-28T10:15:00.000Z"
  }
]
```

**Error Responses:**

**401 Unauthorized:**
```json
{
  "detail": "Invalid authentication credentials"
}
```

---

### 9. Get Check-in Statistics

**Endpoint:** `GET /api/v1/checkins/stats`

**Description:** Get check-in statistics for authenticated user

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "total_checkins": 25,
  "last_checkin": "2024-01-30T10:00:00.000Z",
  "streak_days": 7,
  "missed_days": 3
}
```

**Field Descriptions:**
| Field | Type | Description |
|-------|------|-------------|
| total_checkins | integer | Total number of check-ins |
| last_checkin | string (datetime) | Last check-in timestamp (null if never checked in) |
| streak_days | integer | Current consecutive check-in streak |
| missed_days | integer | Number of missed days in last 30 days |

**Error Responses:**

**401 Unauthorized:**
```json
{
  "detail": "Invalid authentication credentials"
}
```

---

## Emergency Contact Endpoints

### 10. Create Emergency Contact

**Endpoint:** `POST /api/v1/emergency-contacts/`

**Description:** Add a new emergency contact

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Payload:**
```json
{
  "name": "Jane Doe",
  "relationship_type": "family",
  "phone": "+628111222333",
  "email": "jane@example.com",
  "priority": 1
}
```

**Field Descriptions:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | Yes | Contact's full name |
| relationship_type | string | Yes | Type of relationship (family, friend, neighbor, etc.) |
| phone | string | Yes | Contact's phone number |
| email | string | No | Contact's email address |
| priority | integer | No | Priority order (1 = highest, default: 1) |

**Success Response (201 Created):**
```json
{
  "id": 1,
  "user_id": 1,
  "name": "Jane Doe",
  "relationship_type": "family",
  "phone": "+628111222333",
  "email": "jane@example.com",
  "priority": 1,
  "is_active": true,
  "created_at": "2024-01-30T10:00:00.000Z"
}
```

**Error Responses:**

**401 Unauthorized:**
```json
{
  "detail": "Invalid authentication credentials"
}
```

**422 Unprocessable Entity:**
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "name"],
      "msg": "Field required"
    }
  ]
}
```

---

### 11. Get Emergency Contacts

**Endpoint:** `GET /api/v1/emergency-contacts/`

**Description:** Get all emergency contacts for authenticated user

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Payload:** None

**Success Response (200 OK):**
```json
[
  {
    "id": 1,
    "user_id": 1,
    "name": "Jane Doe",
    "relationship_type": "family",
    "phone": "+628111222333",
    "email": "jane@example.com",
    "priority": 1,
    "is_active": true,
    "created_at": "2024-01-30T10:00:00.000Z"
  },
  {
    "id": 2,
    "user_id": 1,
    "name": "Bob Smith",
    "relationship_type": "friend",
    "phone": "+628444555666",
    "email": "bob@example.com",
    "priority": 2,
    "is_active": true,
    "created_at": "2024-01-30T11:00:00.000Z"
  }
]
```

**Error Responses:**

**401 Unauthorized:**
```json
{
  "detail": "Invalid authentication credentials"
}
```

---

### 12. Get Emergency Contact by ID

**Endpoint:** `GET /api/v1/emergency-contacts/{contact_id}`

**Description:** Get specific emergency contact details

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| contact_id | integer | Yes | Emergency contact ID |

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "id": 1,
  "user_id": 1,
  "name": "Jane Doe",
  "relationship_type": "family",
  "phone": "+628111222333",
  "email": "jane@example.com",
  "priority": 1,
  "is_active": true,
  "created_at": "2024-01-30T10:00:00.000Z"
}
```

**Error Responses:**

**404 Not Found:**
```json
{
  "detail": "Emergency contact not found"
}
```

---

### 13. Update Emergency Contact

**Endpoint:** `PUT /api/v1/emergency-contacts/{contact_id}`

**Description:** Update emergency contact details

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| contact_id | integer | Yes | Emergency contact ID |

**Request Payload:**
```json
{
  "name": "Jane Smith",
  "relationship_type": "family",
  "phone": "+628111222444",
  "email": "janesmith@example.com",
  "priority": 1,
  "is_active": true
}
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "user_id": 1,
  "name": "Jane Smith",
  "relationship_type": "family",
  "phone": "+628111222444",
  "email": "janesmith@example.com",
  "priority": 1,
  "is_active": true,
  "created_at": "2024-01-30T10:00:00.000Z"
}
```

**Error Responses:**

**404 Not Found:**
```json
{
  "detail": "Emergency contact not found"
}
```

---

### 14. Delete Emergency Contact

**Endpoint:** `DELETE /api/v1/emergency-contacts/{contact_id}`

**Description:** Delete an emergency contact

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| contact_id | integer | Yes | Emergency contact ID |

**Request Payload:** None

**Success Response (204 No Content):**
```
(Empty response body)
```

**Error Responses:**

**404 Not Found:**
```json
{
  "detail": "Emergency contact not found"
}
```

---

## Notification Endpoints

### 15. Get Notifications

**Endpoint:** `GET /api/v1/notifications/`

**Description:** Get notifications for authenticated user

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| skip | integer | No | 0 | Number of records to skip |
| limit | integer | No | 50 | Maximum number of records to return |
| unread_only | boolean | No | false | Filter only unread notifications |

**Request Payload:** None

**Success Response (200 OK):**
```json
[
  {
    "id": 1,
    "user_id": 1,
    "type": "REMINDER",
    "title": "Check-in Reminder",
    "message": "Don't forget to check in today!",
    "is_read": false,
    "created_at": "2024-01-30T09:00:00.000Z"
  },
  {
    "id": 2,
    "user_id": 1,
    "type": "WARNING",
    "title": "Missed Check-in",
    "message": "You missed your check-in yesterday.",
    "is_read": true,
    "created_at": "2024-01-29T10:00:00.000Z"
  }
]
```

**Notification Types:**
- `REMINDER` - Check-in reminder
- `WARNING` - Warning about missed check-in
- `EMERGENCY` - Emergency escalation
- `INFO` - General information

**Error Responses:**

**401 Unauthorized:**
```json
{
  "detail": "Invalid authentication credentials"
}
```

---

### 16. Mark Notification as Read

**Endpoint:** `PUT /api/v1/notifications/{notification_id}/read`

**Description:** Mark a specific notification as read

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| notification_id | integer | Yes | Notification ID |

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "id": 1,
  "user_id": 1,
  "type": "REMINDER",
  "title": "Check-in Reminder",
  "message": "Don't forget to check in today!",
  "is_read": true,
  "created_at": "2024-01-30T09:00:00.000Z"
}
```

**Error Responses:**

**404 Not Found:**
```json
{
  "detail": "Notification not found"
}
```

---

### 17. Mark All Notifications as Read

**Endpoint:** `PUT /api/v1/notifications/read-all`

**Description:** Mark all notifications as read for authenticated user

**Authentication:** Required (Bearer Token)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "message": "All notifications marked as read"
}
```

**Error Responses:**

**401 Unauthorized:**
```json
{
  "detail": "Invalid authentication credentials"
}
```

---

## Admin Endpoints

### 18. Get All Users (Admin Only)

**Endpoint:** `GET /api/v1/admin/users`

**Description:** Get list of all users (admin only)

**Authentication:** Required (Bearer Token with ADMIN role)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| skip | integer | No | 0 | Number of records to skip |
| limit | integer | No | 100 | Maximum number of records to return |

**Request Payload:** None

**Success Response (200 OK):**
```json
[
  {
    "id": 1,
    "email": "user1@example.com",
    "full_name": "John Doe",
    "phone": "+628123456789",
    "is_living_alone": true,
    "timezone": "Asia/Jakarta",
    "preferred_checkin_time": "09:00",
    "is_active": true,
    "created_at": "2024-01-30T10:00:00.000Z"
  },
  {
    "id": 2,
    "email": "user2@example.com",
    "full_name": "Jane Smith",
    "phone": "+628987654321",
    "is_living_alone": false,
    "timezone": "Asia/Jakarta",
    "preferred_checkin_time": "08:00",
    "is_active": true,
    "created_at": "2024-01-30T11:00:00.000Z"
  }
]
```

**Error Responses:**

**403 Forbidden - Insufficient Permissions:**
```json
{
  "detail": "Insufficient permissions"
}
```

---

### 19. Get User Activity (Admin Only)

**Endpoint:** `GET /api/v1/admin/users/{user_id}/activity`

**Description:** Get user's check-in activity history

**Authentication:** Required (Bearer Token with ADMIN role)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | integer | Yes | User ID |

**Query Parameters:**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| days | integer | No | 30 | Number of days to retrieve |

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "full_name": "John Doe",
    "is_living_alone": true
  },
  "checkins": [
    {
      "id": 3,
      "user_id": 1,
      "status": "OK",
      "note": "Feeling great!",
      "checkin_date": "2024-01-30T10:00:00.000Z",
      "created_at": "2024-01-30T10:00:00.000Z"
    },
    {
      "id": 2,
      "user_id": 1,
      "status": "OK",
      "note": null,
      "checkin_date": "2024-01-29T09:30:00.000Z",
      "created_at": "2024-01-29T09:30:00.000Z"
    }
  ],
  "total_checkins": 2
}
```

**Error Responses:**

**404 Not Found:**
```json
{
  "detail": "User not found"
}
```

**403 Forbidden:**
```json
{
  "detail": "Insufficient permissions"
}
```

---

### 20. Get Missed Check-ins (Admin Only)

**Endpoint:** `GET /api/v1/admin/missed-checkins`

**Description:** Get list of users who missed check-ins

**Authentication:** Required (Bearer Token with ADMIN role)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "total_missed": 2,
  "users": [
    {
      "user_id": 2,
      "email": "user2@example.com",
      "full_name": "Jane Smith",
      "last_checkin": "2024-01-27T10:00:00.000Z",
      "days_missed": 3
    },
    {
      "user_id": 3,
      "email": "user3@example.com",
      "full_name": "Bob Johnson",
      "last_checkin": "2024-01-28T09:00:00.000Z",
      "days_missed": 2
    }
  ]
}
```

**Error Responses:**

**403 Forbidden:**
```json
{
  "detail": "Insufficient permissions"
}
```

---

### 21. Suspend User (Admin Only)

**Endpoint:** `POST /api/v1/admin/users/{user_id}/suspend`

**Description:** Suspend a user account

**Authentication:** Required (Bearer Token with ADMIN role)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | integer | Yes | User ID to suspend |

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "message": "User 2 suspended successfully"
}
```

**Error Responses:**

**404 Not Found:**
```json
{
  "detail": "User not found"
}
```

**403 Forbidden:**
```json
{
  "detail": "Insufficient permissions"
}
```

---

### 22. Activate User (Admin Only)

**Endpoint:** `POST /api/v1/admin/users/{user_id}/activate`

**Description:** Activate a suspended user account

**Authentication:** Required (Bearer Token with ADMIN role)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | integer | Yes | User ID to activate |

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "message": "User 2 activated successfully"
}
```

**Error Responses:**

**404 Not Found:**
```json
{
  "detail": "User not found"
}
```

**403 Forbidden:**
```json
{
  "detail": "Insufficient permissions"
}
```

---

### 23. Manual Escalation (Admin Only)

**Endpoint:** `POST /api/v1/admin/users/{user_id}/escalate`

**Description:** Manually trigger emergency escalation for a user

**Authentication:** Required (Bearer Token with ADMIN role)

**Headers:**
```
Authorization: Bearer <access_token>
```

**Path Parameters:**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| user_id | integer | Yes | User ID to escalate |

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "message": "Escalation triggered for user 2"
}
```

**Error Responses:**

**404 Not Found:**
```json
{
  "detail": "User not found"
}
```

**403 Forbidden:**
```json
{
  "detail": "Insufficient permissions"
}
```

---

## System Endpoints

### 24. Health Check

**Endpoint:** `GET /health`

**Description:** Check API health status

**Authentication:** Not required

**Request Payload:** None

**Success Response (200 OK):**
```json
{
  "status": "healthy",
  "service": "Social Care Daily Check-in API"
}
```

---

### 25. Metrics

**Endpoint:** `GET /metrics`

**Description:** Get Prometheus metrics

**Authentication:** Not required

**Request Payload:** None

**Success Response (200 OK):**
```
# HELP http_requests_total Total HTTP requests
# TYPE http_requests_total counter
http_requests_total{method="GET",endpoint="/health",status="200"} 15.0
http_requests_total{method="POST",endpoint="/api/v1/auth/login",status="200"} 5.0

# HELP http_request_duration_seconds HTTP request duration
# TYPE http_request_duration_seconds histogram
http_request_duration_seconds_bucket{method="GET",endpoint="/health",le="0.005"} 15.0
...
```

---

## Error Codes Reference

### HTTP Status Codes

| Code | Name | Description |
|------|------|-------------|
| 200 | OK | Request successful |
| 201 | Created | Resource created successfully |
| 204 | No Content | Request successful, no content to return |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | Authentication required or failed |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource not found |
| 422 | Unprocessable Entity | Validation error |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error |

### Common Error Response Format

```json
{
  "detail": "Error message description"
}
```

### Validation Error Response Format

```json
{
  "detail": [
    {
      "type": "error_type",
      "loc": ["body", "field_name"],
      "msg": "Error message",
      "input": "invalid_value"
    }
  ]
}
```

---

## Rate Limiting

The API implements rate limiting to prevent abuse:

- **Limit:** 60 requests per minute per IP address
- **Response when exceeded:**

```json
{
  "detail": "Rate limit exceeded. Please try again later."
}
```

**Status Code:** 429 Too Many Requests

---

## Authentication Flow Example

### 1. Register
```bash
POST /api/v1/auth/register
{
  "email": "user@example.com",
  "password": "password123",
  "full_name": "John Doe"
}
```

### 2. Login
```bash
POST /api/v1/auth/login
Form Data:
  username=user@example.com
  password=password123

Response:
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### 3. Use Access Token
```bash
GET /api/v1/users/me
Headers:
  Authorization: Bearer eyJhbGc...
```

### 4. Refresh Token (when access token expires)
```bash
POST /api/v1/auth/refresh?refresh_token=eyJhbGc...

Response:
{
  "access_token": "new_token...",
  "refresh_token": "new_refresh_token...",
  "token_type": "bearer"
}
```

---

## Testing Tips

1. **Use Swagger UI for interactive testing:**
   - Navigate to `http://localhost:8000/api/v1/docs`
   - Click "Authorize" button to set Bearer token
   - Try endpoints directly in browser

2. **Test authentication flow first:**
   - Register → Login → Get Profile
   - Save access_token for subsequent requests

3. **Check response status codes:**
   - 2xx = Success
   - 4xx = Client error (check your request)
   - 5xx = Server error (check logs)

4. **Validate JSON before sending:**
   - Use https://jsonlint.com
   - Ensure proper Content-Type header

5. **Monitor rate limits:**
   - Stay under 60 requests/minute
   - Implement exponential backoff if needed

---

## Support

For questions or issues:
- Check API documentation: `http://localhost:8000/api/v1/docs`
- Review logs for detailed error messages
- Contact development team

---

**Last Updated:** 2026-01-31
**API Version:** 1.0.0